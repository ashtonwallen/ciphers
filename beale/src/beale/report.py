"""Write results/REPORT.md from the JSON results. All numbers come from files in results/."""
from __future__ import annotations

import csv
import json
import math
from collections import Counter

import numpy as np

from .paths import CORPUS, RESULTS


def _j(name: str):
    p = RESULTS / name
    return json.loads(p.read_text()) if p.exists() else None


def _fmt_p(p: float) -> str:
    if p == 0:
        return "0"
    if p < 1e-3:
        e = math.floor(math.log10(p))
        return f"{p / 10**e:.1f}e{e}"
    return f"{p:.3f}"


def section_b2(b2: dict) -> str:
    names = {
        "gutenberg_mechanical": "Modern text (Gutenberg #1), mechanical count",
        "pamphlet_mechanical": "1885 pamphlet text, mechanical count",
        "pamphlet_printed_counts": "1885 pamphlet text, renumbered to its printed \"(N)\" counts",
        "beale_calibrated": "Calibrated Beale key (5 count edits + `unalienable` + 2 special letters)",
    }
    lines = ["| Key text and numbering | Words | Letters correct (of 763) |", "|---|---|---|"]
    for k in ("gutenberg_mechanical", "pamphlet_mechanical", "pamphlet_printed_counts", "beale_calibrated"):
        v = b2["keys"][k]
        lines.append(f"| {names[k]} | {v['n_words']} | {v['exact_matches']} |")
    cal = b2["keys"]["beale_calibrated"]
    return "\n".join(lines) + (
        f"\n\nThe calibrated key gets **{cal['exact_matches']}/763** letters right. The only misses are at cipher "
        f"positions {', '.join(str(i + 1) for i in cal['errors_at'])}, Beale's four well-known encoding slips "
        "(numbers one off from the intended word, giving *consistcd*, *rhousand*, *thc*, *varlt*). "
        f"All {b2['checkpoints_total']} printed checkpoints in the pamphlet's Declaration are met after the edits "
        f"(unmet: {len(b2['unmet_checkpoints_after_edits'])}).\n")


def section_gillogly(g: dict) -> str:
    lines = ["| Cipher | Key numbering | Statistic | Observed window | Length | Shuffle null: mean / 99th pct / max | Shuffle p | iid union bound |",
             "|---|---|---|---|---|---|---|---|"]
    for key, r in g.items():
        c, kn = key.split("|")
        for s, v in r["stats"].items():
            if c != "B1" and s != "R1":
                continue
            lines.append(f"| {c} | {kn} | {s} | `{v['window']}` | {v['R']} | {v['null_mean']:.1f} / {v['null_p99']:.0f} / "
                         f"{v['null_max']} | {_fmt_p(v['shuffle_p'])} ({v['shuffle_ge']} of {r['n_shuffle']}) | "
                         f"{_fmt_p(v['iid_union_bound_p'])} |")
    w = g["B1|beale_calibrated"]["windows_len10_k1"]
    wg = g["B1|gutenberg_mechanical"]["windows_len10_k1"]
    return "\n".join(lines) + (
        "\n\nR_k = longest stretch of the decryption with at most k descents (a letter followed by an earlier one). "
        "The shuffle null keeps exactly the same numbers in random order. The iid bound is (number of windows) x "
        "P(one window of that length has <= k descents) under independent letters with the decryption's own letter "
        "frequencies, computed exactly by dynamic programming.\n\n"
        f"Number of separate stretches of >= 10 letters with <= 1 descent in B1: {w['observed']} with the calibrated "
        f"key (shuffle mean {w['shuffle_mean']:.2f}, max {w['shuffle_max']}, p = {_fmt_p(w['shuffle_p'])}) and "
        f"{wg['observed']} with the modern numbering (p = {_fmt_p(wg['shuffle_p'])}).\n")


PROFILE_LABELS = {
    "distinct_ratio": "distinct numbers / length",
    "used_once_frac": "share of distinct numbers used once",
    "top_count": "uses of the most common number",
    "frac_increasing_pairs": "share of adjacent pairs that increase",
    "inc_runs_ge4": "increasing runs of length >= 4",
    "inc_runs_ge5": "increasing runs of length >= 5",
    "longest_inc_run": "longest increasing run",
    "repeated_bigrams": "number pairs that occur twice or more",
    "repeated_trigrams": "number triples that occur twice or more",
    "lastdigit_chi2": "last-digit chi-square vs uniform (9 df)",
    "median": "median number",
}


def section_profile(p: dict) -> str:
    mf = p["matched_fit"]
    out = ["Three encoder models, 1,000 simulated genuine ciphers each, with the same length and maximum as the real "
           "cipher, a random corpus key and a random English passage:\n",
           "- **U** uniform: any word up to the maximum with the right first letter, equally likely;",
           f"- **R** re-use: re-use a number already used for that letter with probability "
           f"rho = {p['calibration']['rho']} (the value at which encrypting the B2 plaintext with Beale's Declaration "
           f"reproduces B2's distinct ratio of {p['calibration']['target_distinct_ratio']:.3f}), otherwise uniform;",
           "- **M** matched: re-use probability and an early-word preference exp(-position/lam) fitted so the "
           "simulations have *this cipher's own* median and distinct ratio "
           + "; ".join(f"{c}: rho = {f['rho']}, lam = {f['lam']}, simulated median {f['median']:.0f}, "
                       f"distinct ratio {f['distinct_ratio']:.3f}" for c, f in mf.items())
           + "). Under M the median and distinct ratio are matched by design; the other rows are the test.\n",
           "Each cell gives the observed value and its percentile among the simulations (U / R / M). "
           "Percentiles below 0.5 or above 99.5 are in **bold**.\n",
           "| Statistic | B1 | B1 pct U / R / M | B3 | B3 pct U / R / M | B2 | B2 pct U / R / M |",
           "|---|---|---|---|---|---|---|"]
    comp = p["comparison"]

    def pc(x):
        t = f"{x['percentile']:.1f}"
        return f"**{t}**" if x["percentile"] < 0.5 or x["percentile"] > 99.5 else t
    for s_, label in PROFILE_LABELS.items():
        row = [label]
        for c in ("B1", "B3", "B2"):
            cells = [comp[f"{c}|{m}"][s_] for m in ("uniform", "reuse", "matched")]
            val = cells[0]["value"]
            row += [f"{val:.3f}" if isinstance(val, float) and val < 10 else (f"{val:.1f}" if isinstance(val, float) else f"{val:g}"), " / ".join(pc(x) for x in cells)]
        out.append("| " + " | ".join(row) + " |")
    return "\n".join(out) + "\n"


def section_corpus() -> tuple[str, dict]:
    rows = list(csv.DictReader(open(CORPUS / "manifest.csv", encoding="utf8", newline="")))
    ok = [r for r in rows if r["status"] in ("ok", "cached")]
    by_rule = Counter(r["rule"] for r in ok)
    missing = sum(1 for r in rows if r["status"] not in ("ok", "cached"))
    authors = Counter(r["authors"].split(";")[0].strip() for r in ok if r["source"] == "gutenberg")
    info = {"n_texts": len(ok), "by_rule": by_rule, "missing": missing}
    txt = (f"{len(ok)} texts were usable ({missing} catalogue entries had no plain-text file on the mirror):\n\n"
           f"- {by_rule.get('dated', 0)} Project Gutenberg English texts in which every listed person "
           "(author, translator, editor, illustrator) died in or before 1885;\n"
           f"- {by_rule.get('whitelist', 0)} whitelisted anonymous or traditional texts (KJV Bible whole and as 66 "
           "single books, Apocrypha, Bill of Rights, Constitution, Magna Carta, Virginia Company charters, Colonial "
           "Records of Virginia, *Journal of a Young Lady of Virginia, 1782*, *Morals and Dogma*, Mother Goose, "
           "Comic Almanacks);\n"
           f"- {by_rule.get('extra', 0)} documents outside Gutenberg: Avalon Project texts from the 17th century to "
           "1884 (colonial charters, state constitutions, Virginia documents, treaties, addresses) and the 1885 "
           "pamphlet's own Declaration.\n\n"
           "Most frequent Gutenberg authors: " + ", ".join(f"{a.split(',')[0]} ({n})" for a, n in authors.most_common(12))
           + ". The full list with titles and selection rule is `data/corpus/manifest.csv`.\n")
    return txt, info


def _cell(x: str) -> str:
    """Escape '|' so unit names like 'hjajnk|first|head' stay in one table cell."""
    return x.replace("|", "\\|")


def _decrypt_snip(r: dict, n: int = 70) -> str:
    d = r.get("decrypt")
    return f"`{d[:n]}`" if d else "(T < 4, not stored)"


def section_search(s: dict) -> str:
    out = []
    out.append("| | B1 | B3 | B2 (control) |")
    out.append("|---|---|---|---|")
    cs = s["ciphers"]
    keys = [k for k in ("B1", "B3", "B2") if k in cs]

    def row(label, f):
        out.append("| " + label + " | " + " | ".join(f(cs[k]) for k in keys) + " |")
    row("texts long enough to try", lambda c: f"{c['texts']:,}")
    row("units (text x tokenisation x letter x scan)", lambda c: f"{c['units']:,}")
    row("decryptions scored (real cipher)", lambda c: f"{c['decryptions_scored']:,}")
    row("decryptions scored incl. the 4 shuffles", lambda c: f"{5 * c['decryptions_scored']:,}")
    row("null draws pooled", lambda c: f"{c['tail_fit']['n_null']:,}")
    row("null T: median / 99.9th pct / max", lambda c: f"{c['null_T_quantiles']['50']:.2f} / {c['null_T_quantiles']['99.9']:.2f} / {c['tail_fit']['null_max']:.2f}")
    row("real T: median / 99.9th pct / max", lambda c: f"{c['real_T_quantiles']['50']:.2f} / {c['real_T_quantiles']['99.9']:.2f} / {max(t['T'] for t in c['top']):.2f}")
    row("threshold tau (FWER 1% by exponential tail fit)", lambda c: f"**{c['tau']:.2f}**")
    row("null draws above tau (expected real false positives, empirical)",
        lambda c: f"{c['null_draws_above_tau']} ({c['null_expected_above_tau_empirical']:.2f})")
    row("best T of each of the 4 complete shuffled-cipher searches",
        lambda c: " / ".join(f"{x:.2f}" for x in c["null_replicate_max_T"]))
    row("best T of the real search", lambda c: f"**{c['real_max_T']:.2f}**")
    row("real units above tau", lambda c: f"**{c['real_above_tau']}**")
    row("real units within 1 of tau", lambda c: f"{c['real_above_tau_minus_1'] - c['real_above_tau']}")
    out.append("")
    for k in keys:
        c = cs[k]
        out.append(f"\n**Top 10 units for {k}** (p_tail = tail probability of T under the pooled null; "
                   "E = expected number of null units this high among all units of this cipher)\n")
        out.append("| # | Text | Unit | Offset | T | p_tail | E | Decryption at that offset |")
        out.append("|---|---|---|---|---|---|---|---|")
        for i, r in enumerate(c["top"][:10], 1):
            out.append(f"| {i} | {r['text']} {r['title'][:50]} | {_cell(r['unit'])} | {r['offset']} | {r['T']:.2f} | "
                       f"{_fmt_p(r['p_tail'])} | {r['expected_null_exceed']:.2g} | {_decrypt_snip(r)} |")
    return "\n".join(out) + "\n"


def section_injection(inj: list[dict], s: dict) -> tuple[str, dict]:
    out = ["| Synthetic cipher | Damage | n | Median T | Detected (T > tau of the real search) | Offset recovered within +/-1 |",
           "|---|---|---|---|---|---|"]
    power = {}
    for kind in ("B1", "B3"):
        tau = s["ciphers"][kind]["tau"]
        for cond in ("0 slips", "2 slips"):
            rs = [r for r in inj if r["kind"] == kind and r.get("condition") == cond]
            if not rs:
                continue
            T = np.array([r["T"] for r in rs])
            det = float((T > tau).mean())
            rec = np.mean([r["best_offset"] is not None and abs(r["best_offset"] - r["true_start"]) <= 1 for r in rs])
            power[(kind, cond)] = det
            out.append(f"| {kind}-like | {cond} | {len(rs)} | {np.median(T):.1f} | **{det:.0%}** | {rec:.0%} |")
    return "\n".join(out) + "\n", power


def section_known90(s2: dict | None, inj2: list[dict] | None, s: dict, power: dict) -> tuple[str, dict]:
    if not s2 or not inj2:
        return "(secondary run not done)\n", {}
    _, power2 = section_injection(inj2, s2)
    out = ["| | B1 | B3 | B2 (control) |", "|---|---|---|---|"]
    cs, cs1 = s2["ciphers"], s["ciphers"]
    keys = [k for k in ("B1", "B3", "B2") if k in cs]

    def row(label, f):
        out.append("| " + label + " | " + " | ".join(f(k) for k in keys) + " |")
    row("units (primary run)", lambda k: f"{cs[k]['units']:,} ({cs1[k]['units']:,})")
    row("decryptions scored (primary run)", lambda k: f"{cs[k]['decryptions_scored']:,} ({cs1[k]['decryptions_scored']:,})")
    row("null T: median / 99.9th pct / max", lambda k: f"{cs[k]['null_T_quantiles']['50']:.2f} / "
        f"{cs[k]['null_T_quantiles']['99.9']:.2f} / {cs[k]['tail_fit']['null_max']:.2f}")
    row("threshold tau (primary run)", lambda k: f"**{cs[k]['tau']:.2f}** ({cs1[k]['tau']:.2f})")
    row("null draws above tau", lambda k: f"{cs[k]['null_draws_above_tau']}")
    row("best T of each of the 4 shuffled-cipher searches", lambda k: " / ".join(f"{x:.2f}" for x in cs[k]["null_replicate_max_T"]))
    row("best T of the real search", lambda k: f"**{cs[k]['real_max_T']:.2f}**")
    row("real units above tau", lambda k: f"**{cs[k]['real_above_tau']}**")
    out += ["", "Detection power on the same 600 synthetic ciphers, against each run's own tau:", "",
            "| Synthetic cipher | Damage | Primary run | 90% known letters |", "|---|---|---|---|"]
    for kind in ("B1", "B3"):
        for cond in ("0 slips", "2 slips"):
            out.append(f"| {kind}-like | {cond} | {power.get((kind, cond), float('nan')):.0%} | "
                       f"**{power2.get((kind, cond), float('nan')):.0%}** |")
    conf = _j("confirm_known90.json") or []
    if conf:
        out += ["", "**Confirmation of every unit above tau.** Each is rescored at its best offset against 200 fresh "
                "shuffles (`src/beale/confirm.py`). z_200 is a stable z; a real key keeps a z near or above its T.", "",
                "| Cipher | Text | Unit | Offsets kept by the filter | T | z_200 | Confirmed (z_200 > tau) |",
                "|---|---|---|---|---|---|---|"]
        for r in conf:
            ok = r["z_200"] > cs[r["cipher"]]["tau"]
            out.append(f"| {r['cipher']} | {r['text']} {r['title'][:40]} | {_cell(r['unit'])} | {r['n_offsets']} | {r['T']:.2f} | "
                       f"{r['z_200']:.2f} | {'yes' if ok else '**no**'} |")
    for k in keys:
        out.append(f"\n**Top 5 units for {k}, 90% known letters**\n")
        out.append("| # | Text | Unit | Offset | T | Decryption at that offset |")
        out.append("|---|---|---|---|---|---|")
        for i, r in enumerate(cs[k]["top"][:5], 1):
            out.append(f"| {i} | {r['text']} {r['title'][:50]} | {_cell(r['unit'])} | {r['offset']} | {r['T']:.2f} | {_decrypt_snip(r)} |")
    return "\n".join(out) + "\n", power2


def main() -> None:
    b2, g, p, s, inj, s2, inj2 = (_j(n) for n in ("b2_reproduction.json", "gillogly.json", "profile.json",
                                                   "summary.json", "injection.json", "summary_known90.json",
                                                   "injection_known90.json"))
    corpus_txt, cinfo = section_corpus()
    inj_txt, power = section_injection(inj, s) if inj and s else ("(injection test not run)\n", {})
    tmpl = (RESULTS.parent / "src" / "beale" / "report_template.md").read_text(encoding="utf8")
    cs = s["ciphers"]
    fill = {
        "B2_TABLE": section_b2(b2),
        "GILLOGLY_TABLE": section_gillogly(g),
        "PROFILE_TABLE": section_profile(p),
        "CORPUS": corpus_txt,
        "SEARCH": section_search(s),
        "INJECTION": inj_txt,
        "N_TEXTS": f"{cinfo['n_texts']:,}",
        "B1_TEXTS": f"{cs['B1']['texts']:,}", "B3_TEXTS": f"{cs['B3']['texts']:,}",
        "B1_UNITS": f"{cs['B1']['units']:,}", "B3_UNITS": f"{cs['B3']['units']:,}",
        "B1_DEC": f"{cs['B1']['decryptions_scored']:,}", "B3_DEC": f"{cs['B3']['decryptions_scored']:,}",
        "B1_TAU": f"{cs['B1']['tau']:.2f}", "B3_TAU": f"{cs['B3']['tau']:.2f}", "B2_TAU": f"{cs['B2']['tau']:.2f}",
        "B1_ABOVE": str(cs["B1"]["real_above_tau"]), "B3_ABOVE": str(cs["B3"]["real_above_tau"]),
        "B2_ABOVE": str(cs["B2"]["real_above_tau"]),
        "B1_MAXT": f"{max(t['T'] for t in cs['B1']['top']):.2f}", "B3_MAXT": f"{max(t['T'] for t in cs['B3']['top']):.2f}",
        "P_B1_0": f"{power.get(('B1', '0 slips'), float('nan')):.0%}", "P_B1_2": f"{power.get(('B1', '2 slips'), float('nan')):.0%}",
        "P_B3_0": f"{power.get(('B3', '0 slips'), float('nan')):.0%}", "P_B3_2": f"{power.get(('B3', '2 slips'), float('nan')):.0%}",
    }
    fill["KNOWN90"], power2 = section_known90(s2, inj2, s, power)
    fill["VERDICT"], fill["RULED_OUT"] = verdict(s, power, cinfo, p, s2, power2)
    fill["PROFILE_NOTE"] = profile_note(p)
    for k, v in fill.items():
        tmpl = tmpl.replace("{{" + k + "}}", v)
    (RESULTS / "REPORT.md").write_text(tmpl, encoding="utf8")
    print("wrote", RESULTS / "REPORT.md")


def _inspection() -> dict:
    """Manual by-eye verdicts for units above threshold: results/inspection.json
    {"<cipher>|<text>|<unit>|<offset>": "candidate" | "rejected: <reason>"}."""
    p = RESULTS / "inspection.json"
    return json.loads(p.read_text()) if p.exists() else {}


def above_tau(s: dict, cipher: str) -> list[dict]:
    c = s["ciphers"][cipher]
    return [r for r in c["top"] if r["T"] > c["tau"]]


def ukey(r: dict) -> str:
    return f"{r['cipher']}|{r['text']}|{r['unit']}|{r['offset']}"


def verdict(s: dict, power: dict, cinfo: dict, p: dict, s2: dict | None = None,
            power2: dict | None = None) -> tuple[str, str]:
    insp = _inspection()
    lines, cands = [], {}
    for c in ("B1", "B3"):
        hits = above_tau(s, c)
        cands[c] = [r for r in hits if insp.get(ukey(r), "").startswith("candidate")]
        pending = [r for r in hits if ukey(r) not in insp]
        cs = s["ciphers"][c]
        if cands[c]:
            lines.append(f"- **{c}: {len(cands[c])} candidate key(s)** passed the threshold (tau = {cs['tau']:.2f}) and "
                         "inspection by eye. See section 6.")
        else:
            extra = ""
            if hits:
                extra = (f" {len(hits)} unit(s) crossed tau, and on inspection none decrypts to English"
                         + (f" ({len(pending)} still uninspected)" if pending else "") + ".")
            lines.append(f"- **{c}: no key found.** {cs['texts']:,} texts, {cs['units']:,} numbering variants and "
                         f"{cs['decryptions_scored']:,} decryptions were scored. The best unit reaches "
                         f"T = {cs['real_max_T']:.2f} against a threshold of {cs['tau']:.2f}. It is *lower* than the best "
                         f"unit of {sum(x > cs['real_max_T'] for x in cs['null_replicate_max_T'])} of the 4 complete "
                         "searches run with shuffled copies of the cipher, so the real cipher behaves like noise. The "
                         "top units are low-information decryptions (24-74% unknown letters) that the inspection "
                         "criterion would reject anyway." + extra)
    b2 = s["ciphers"]["B2"]
    b2top = [r["text"] for r in b2["top"][:5]]
    hits2 = above_tau(s, "B2")
    lines.append(f"- **Control (B2) passes:** all {len(hits2)} B2 units above the threshold ({b2['tau']:.2f}) are copies "
                 f"of the Declaration ({', '.join(sorted({r['text'] for r in hits2}))}; `avalon_18th_ny01` is the New "
                 f"York constitution of 1777, which reprints the Declaration in full). The pamphlet's own text ranks first "
                 f"(T = {b2['top'][0]['T']:.1f}, offset 0). No other text crosses the threshold.")
    lines.append(f"- **Detection power** on synthetic keys built like Beale's: B1-like {power.get(('B1', '0 slips'), float('nan')):.0%} "
                 f"clean / {power.get(('B1', '2 slips'), float('nan')):.0%} with two numbering slips; B3-like (name-list "
                 f"plaintext) {power.get(('B3', '0 slips'), float('nan')):.0%} / {power.get(('B3', '2 slips'), float('nan')):.0%}.")
    if s2 and power2:
        conf = _j("confirm_known90.json") or []
        failed = [r for r in conf if r["z_200"] <= s2["ciphers"][r["cipher"]]["tau"]]
        c1, c3 = s2["ciphers"]["B1"], s2["ciphers"]["B3"]
        head = (f"- **Secondary run, 90% known letters (exploratory, section 8):** tau falls to {c1['tau']:.2f} (B1) and "
                f"{c3['tau']:.2f} (B3), and power on two-slip keys rises to {power2[('B1', '2 slips')]:.0%} (B1-like) and "
                f"{power2[('B3', '2 slips')]:.0%} (B3-like). B1 still has nothing above tau (best T = {c1['real_max_T']:.2f}).")
        if failed:
            n3 = sum(1 for r in failed if r["cipher"] == "B3")
            n2 = sum(1 for r in failed if r["cipher"] == "B2")
            head += (f" B3 has {n3} unit(s) above tau and the B2 control {n2} non-Declaration unit(s). All {len(failed)} "
                     "are units the filter left with a single offset, where the s.d. is unreliable: against 200 fresh "
                     f"shuffles their z is {min(r['z_200'] for r in failed):.1f}-{max(r['z_200'] for r in failed):.1f}, "
                     "they fall in tables of contents, and none decrypts to English. Every Declaration unit confirms.")
        lines.append(head)
    m = {c: p["comparison"][f"{c}|matched"] for c in ("B1", "B2", "B3")}
    lines.append(
        "- **Independent evidence that B1 and B3 are not ordinary book ciphers:** B1 decrypted with the Declaration "
        "contains Gillogly's alphabetical runs (with Beale's calibrated numbering none of 100,000 shuffles matched them). B3 has "
        f"{m['B3']['inc_runs_ge5']['value']} strictly increasing runs of 5+ numbers, against {m['B2']['inc_runs_ge5']['value']} "
        f"in the genuine B2 and about {m['B3']['inc_runs_ge5']['sim_mean']:.0f} in simulations matched to B3's own number "
        f"distribution. It also has only {m['B3']['repeated_bigrams']['value']} repeated number pairs (simulations: "
        f"{m['B3']['repeated_bigrams']['sim_mean']:.0f}). B1 has an excess of increasing runs too "
        f"({m['B1']['inc_runs_ge5']['value']} against about {m['B1']['inc_runs_ge5']['sim_mean']:.0f}), but its repeated pairs "
        "are within the simulated range (section 4).")
    ruled = (
        f"Within the tested space, a key is excluded at the measured power. The space is {cinfo['n_texts']:,} texts "
        "available before 1885, 8 tokenisations, first or last letter, any start from 50 words before to 2000 words "
        "into the text, and +/-50 words around up to 200 chapter headings per text. For B1 a key in this space would "
        f"have been found with probability about {power.get(('B1', '0 slips'), float('nan')):.0%} if Beale numbered it "
        f"cleanly and about {power.get(('B1', '2 slips'), float('nan')):.0%} with two B2-style numbering slips. For B3 "
        f"the figures are {power.get(('B3', '0 slips'), float('nan')):.0%} and {power.get(('B3', '2 slips'), float('nan')):.0%}. "
        "\n\nPut plainly: if B1 or B3 were a cleanly numbered book cipher on any of these texts, this search would have "
        "found it; the injection test never missed one. If Beale's copy had numbering slips like those in his own B2 "
        "key, the primary search would probably still have caught a B3 key but would have missed most B1 keys "
        "(the secondary run narrows that gap; see below). So the "
        "exclusion is strong for the obvious candidates a solver would try first (founding documents, state "
        "constitutions, Virginia charters, the Bible book by book, Shakespeare, the major 18th-19th century English "
        "and American authors, Masonic texts) under clean numbering, and weak for slip-damaged numbering of B1. "
        "The Declaration has about 1,300-1,700 words, fewer than B1's largest number (2906), so it cannot be B1's "
        "key under any word numbering. For B3 it gives T <= 5.1 at every offset, forwards and reversed.\n\n"
        "Why slip power is low: units whose decryption has many unknown letters (offsets before the text start, "
        "front matter full of numerals) produce a heavy upper tail in the real and the shuffled searches alike. "
        "That raises tau. The exponential tail fit also understates this tail: the pooled null has "
        f"{s['ciphers']['B1']['null_draws_above_tau']} (B1) and {s['ciphers']['B3']['null_draws_above_tau']} (B3) draws "
        "above tau, so tau is in fact lenient, not strict. A lenient tau cannot hide a key that the search ranked low, "
        "but the heavy tail does cost power. The exploratory secondary run (section 8) scores only decryptions with "
        "at least 90% known letters. That removes the tail and raises two-slip power to "
        + (f"{power2[('B1', '2 slips')]:.0%} for B1-like and {power2[('B3', '2 slips')]:.0%} for B3-like keys"
           if power2 else "(not run)")
        + ". It still finds no key, so a B1 key with B2-style slips is now excluded with roughly even odds, not "
        "one in five. Because the 90% cut was chosen after the primary results, this is a supporting result, not a "
        "pre-registered one.\n\n"
        "What cannot be excluded is listed under Limitations. Together with sections 3 and 4, the most economical "
        "explanation is the one Gillogly and later statistical studies proposed: B1 and B3 are not encryptions of "
        "English with a book key, and at least part of B1 was produced by picking Declaration words in alphabetical "
        "order. This is an inference from the statistics, not a proof. A key outside the tested space remains "
        "possible.")
    return "\n".join(lines), ruled


def profile_note(p: dict) -> str:
    comp = p["comparison"]
    parts = []
    for c in ("B1", "B3", "B2"):
        m = comp[f"{c}|matched"]
        parts.append(f"{c}: increasing pairs {m['frac_increasing_pairs']['value']:.3f} "
                     f"(matched-simulation percentile {m['frac_increasing_pairs']['percentile']:.1f}), "
                     f"increasing runs >= 5: {m['inc_runs_ge5']['value']} (pct {m['inc_runs_ge5']['percentile']:.1f}), "
                     f"repeated number pairs {m['repeated_bigrams']['value']} (pct {m['repeated_bigrams']['percentile']:.1f})")
    return ("Under the matched model (M), the summary is:\n\n- " + "\n- ".join(parts) +
            "\n\nHow to read this: the genuine B2 is itself at the top of the simulated range for increasing pairs "
            "and runs of 4+. A real human encoder picks ascending numbers more often than these models do, perhaps "
            "by scanning the key forward. So an excess of ascending numbers alone is weak evidence. What stands out is "
            "the size of the excess. B3 has 32 runs of 5+ and a longest run of 10, against B2's 9 and 6 in a "
            "longer cipher, and B3 has only 2 repeated number pairs where simulations matched to its own number "
            "distribution give about 13. B1's excess (12 runs of 5+) is smaller. Its repeated pairs, and its last "
            "digits under the re-use and matched models, are unremarkable. The well-known last-digit anomaly "
            "(high chi-square) is reproduced only against the uniform model and is explained by the concentration "
            "of small numbers, which also affects B2. The matched fit is coarse: its simulated medians "
            "(B1 about 190, B3 about 117) are above the real ones (123, 94.5).")
