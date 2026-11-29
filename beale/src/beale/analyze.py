"""Aggregate search results: thresholds from the pooled null, ranked tables, coverage."""
from __future__ import annotations

import json
import math
from collections import defaultdict

import numpy as np

from .paths import RESULTS

ALPHA = 0.01
TAIL_Q = 99.0


def load_rows(search_dir: str = "search") -> list[dict]:
    rows = []
    for p in sorted((RESULTS / search_dir).glob("*.jsonl")):
        rows.extend(json.loads(l) for l in p.read_text().splitlines() if l)
    return rows


def tail_fit(null: np.ndarray) -> dict:
    u = float(np.percentile(null, TAIL_Q))
    exc = null[null > u] - u
    beta = float(exc.mean())
    return {"u": u, "beta": beta, "p0": float((null > u).mean()), "n_null": int(len(null)),
            "null_max": float(null.max())}


def tail_p(t: float, fit: dict, null_sorted: np.ndarray) -> float:
    if t <= fit["u"]:
        return float(1 - np.searchsorted(null_sorted, t, side="left") / len(null_sorted))
    return fit["p0"] * math.exp(-(t - fit["u"]) / fit["beta"])


def main(search_dir: str = "search", out_name: str = "summary.json") -> dict:
    rows = load_rows(search_dir)
    if not rows:
        return {}
    by = defaultdict(list)
    for r in rows:
        by[r["cipher"]].append(r)
    summary = {"n_rows": len(rows), "ciphers": {}}
    for c, rs in by.items():
        T = np.array([r["T"] for r in rs])
        null = np.sort(np.array([x for r in rs for x in r["null_T"]]))
        fit = tail_fit(null)
        n = len(rs)
        tau = fit["u"] + fit["beta"] * math.log(fit["p0"] * n / ALPHA)
        for r in rs:
            r["p_tail"] = tail_p(r["T"], fit, null)
            r["expected_null_exceed"] = r["p_tail"] * n
        top = sorted(rs, key=lambda r: -r["T"])[:50]
        # Each shuffle index j is a complete null search over the same units: its best T is
        # directly comparable with the real search's best T.
        rep_max = np.array([r["null_T"] for r in rs]).max(0).tolist()
        texts = {r["text"] for r in rs}
        # empirical check of the fit: how many null draws exceed tau (expected ~ ALPHA * K)
        summary["ciphers"][c] = {
            "units": n, "texts": len(texts),
            "decryptions_scored": int(sum(r["n_offsets"] for r in rs)),
            "tail_fit": fit, "tau": tau,
            "null_draws_above_tau": int((null > tau).sum()),
            "real_above_tau": int((T > tau).sum()),
            "real_max_T": float(T.max()), "null_replicate_max_T": rep_max,
            "null_expected_above_tau_empirical": float((null > tau).sum() * n / len(null)),
            "real_above_tau_minus_1": int((T > tau - 1).sum()),
            "real_T_mean": float(T.mean()), "real_T_sd": float(T.std()),
            "null_T_mean": float(null.mean()), "null_T_sd": float(null.std()),
            "real_T_quantiles": {q: float(np.percentile(T, q)) for q in (50, 90, 99, 99.9)},
            "null_T_quantiles": {q: float(np.percentile(null, q)) for q in (50, 90, 99, 99.9)},
            "by_mode": {m: {"units": int(sum(1 for r in rs if f"|{m}|" in r["unit"])),
                            "max_T": float(max((r["T"] for r in rs if f"|{m}|" in r["unit"]), default=float("nan")))}
                        for m in ("first", "last")},
            "by_scan": {s: int(sum(1 for r in rs if r["unit"].split("|")[2].startswith(s)))
                        for s in ("head", "chapter", "reversed")},
            "top": top,
        }
        print(c, "units", n, "texts", len(texts), "tau", round(tau, 2), "max T", round(float(T.max()), 2),
              "above", summary["ciphers"][c]["real_above_tau"], "null above", summary["ciphers"][c]["null_draws_above_tau"])
    (RESULTS / out_name).write_text(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    main()
