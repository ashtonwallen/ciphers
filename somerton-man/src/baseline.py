"""Step 4: letter-frequency baselines.

Builds word-initial, ordinary-letter and initial-bigram models from the 1930-31 baseline corpus, then scores
the code under each and compares it with null strings drawn from each model.
Writes results/baseline.json, data/models.npz and results/fig_*.png.
"""
import json
import re

import numpy as np

from common import ALPHA, DATA, RESULTS, enc, load_clean_text, load_initials, load_lattice, primary_string, text_ids
from plotstyle import plt, style, C1, C2, C3, INK2

rng = np.random.default_rng(1948)


def models_from(ids):
    ini = np.full(26, 0.5)
    let = np.full(26, 0.5)
    big = np.full((26, 26), 0.5)
    for tid in ids:
        init, _, _ = load_initials(tid)
        ini += np.bincount(init, minlength=26)
        np.add.at(big, (init[:-1], init[1:]), 1)
        letters = re.sub(r"[^A-Z]", "", load_clean_text(tid).upper())
        let += np.bincount(enc(letters), minlength=26)
    return ini / ini.sum(), let / let.sum(), big / big.sum(1, keepdims=True)


def ll_uni(lines, p):
    return float(sum(np.log10(p[enc(l)]).sum() for l in lines))


def ll_big(lines, p1, P):
    tot = 0.0
    for l in lines:
        x = enc(l)
        tot += np.log10(p1[x[0]]) + np.log10(P[x[:-1], x[1:]]).sum()
    return float(tot)


def sample_big(lengths, p1, P, n):
    out = []
    cum = np.cumsum(P, 1)
    for _ in range(n):
        lines = []
        for L in lengths:
            x = [rng.choice(26, p=p1)]
            for _ in range(L - 1):
                x.append(int(np.searchsorted(cum[x[-1]], rng.random())))
            lines.append("".join(ALPHA[min(c, 25)] for c in x))
        out.append(lines)
    return out


def main():
    lat = load_lattice()
    base_ids = [t for _, t, _ in text_ids(["baseline"], include_baseline=True)]
    p_ini, p_let, P_big = models_from(base_ids)
    p_uni = np.full(26, 1 / 26)
    np.savez(DATA / "models.npz", ini=p_ini, let=p_let, big=P_big)

    # alternative-era initial models, for robustness of the frequency result
    alt = {"KJV Bible": ["10"],
           "Poetry anthologies": ["19221", "66619", "2619", "2620", "2621", "2622"],
           "Shakespeare": ["100"]}
    alt_ini = {k: models_from(v)[0] for k, v in alt.items()}

    def lines_of(keys, swap=None):
        out = []
        for k in keys:
            s = "".join(sl[0] for sl in lat["lines"][k]["slots"])
            if swap and k in swap:
                s = swap[k] + s[1:]
            out.append(s)
        return out

    readings = {
        "main (W,W primary)": lines_of(lat["main"]),
        "main (M,M variant)": lines_of(lat["main"], {"L1": "M", "L3": "M"}),
        "full incl. struck line": lines_of(lat["full"]),
    }
    res = {"baseline_corpus_words": int(sum(len(load_initials(t)[0]) for t in base_ids)),
           "readings": {}}
    for name, lines in readings.items():
        n = sum(map(len, lines))
        r = {"n_letters": n, "lines": lines,
             "log10L": {"uniform": ll_uni(lines, p_uni), "letters": ll_uni(lines, p_let),
                        "initials": ll_uni(lines, p_ini), "initial_bigram": ll_big(lines, p_ini, P_big)}}
        for k, p in alt_ini.items():
            r["log10L"][f"initials[{k}]"] = ll_uni(lines, p)
        L = r["log10L"]
        r["log10_LR"] = {"initials_vs_letters": L["initials"] - L["letters"],
                         "initials_vs_uniform": L["initials"] - L["uniform"],
                         "letters_vs_uniform": L["letters"] - L["uniform"],
                         "bigram_vs_unigram_initials": L["initial_bigram"] - L["initials"]}
        res["readings"][name] = r

    # null distributions for log10 LR(initials:letters), main primary reading
    main = readings["main (W,W primary)"]
    n = sum(map(len, main))
    lr = lambda x: np.log10(p_ini[x]).sum(-1) - np.log10(p_let[x]).sum(-1)
    from_let = lr(rng.choice(26, size=(10000, n), p=p_let))
    from_ini = lr(rng.choice(26, size=(10000, n), p=p_ini))
    code_lr = res["readings"]["main (W,W primary)"]["log10_LR"]["initials_vs_letters"]
    res["null_LR_initials_vs_letters"] = {
        "code": code_lr,
        "letters_generated": {"mean": float(from_let.mean()), "p95": float(np.percentile(from_let, 95)),
                              "pct_below_code": float((from_let < code_lr).mean() * 100)},
        "initials_generated": {"mean": float(from_ini.mean()), "p2_5": float(np.percentile(from_ini, 2.5)),
                               "p97_5": float(np.percentile(from_ini, 97.5)),
                               "pct_below_code": float((from_ini < code_lr).mean() * 100)},
    }
    res["reproduced_initials_better"] = bool(
        code_lr > 0 and code_lr > np.percentile(from_let, 95)
        and np.percentile(from_ini, 2.5) <= code_lr <= np.percentile(from_ini, 97.5))

    # bigram (sequential) null: does within-line order look like initial-letter sequences?
    lengths = [len(l) for l in main]
    big_null = sample_big(lengths, p_ini, P_big, 2000)
    uni_null = [["".join(ALPHA[c] for c in rng.choice(26, size=L, p=p_ini)) for L in lengths] for _ in range(2000)]
    d_big = np.array([ll_big(s, p_ini, P_big) - ll_uni(s, p_ini) for s in big_null])
    d_uni = np.array([ll_big(s, p_ini, P_big) - ll_uni(s, p_ini) for s in uni_null])
    code_d = res["readings"]["main (W,W primary)"]["log10_LR"]["bigram_vs_unigram_initials"]
    res["null_LR_bigram_vs_unigram"] = {
        "code": code_d,
        "pct_of_bigram_generated_below_code": float((d_big < code_d).mean() * 100),
        "pct_of_shuffled_unigram_below_code": float((d_uni < code_d).mean() * 100),
        "bigram_generated_mean": float(d_big.mean()), "unigram_generated_mean": float(d_uni.mean())}

    # code letter counts vs expectations
    s = "".join(main)
    cnt = np.bincount(enc(s), minlength=26)
    res["code_counts"] = {ALPHA[i]: int(c) for i, c in enumerate(cnt)}
    res["expected_counts_initials"] = {ALPHA[i]: round(float(p_ini[i] * n), 2) for i in range(26)}
    res["expected_counts_letters"] = {ALPHA[i]: round(float(p_let[i] * n), 2) for i in range(26)}
    (RESULTS / "baseline.json").write_text(json.dumps(res, indent=2))

    # ---- figures
    style()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    x = np.arange(26)
    w = 0.28
    ax.bar(x - w, cnt / n, w * 0.92, color=C1, label="Code (44 letters, primary reading)")
    ax.bar(x, p_ini, w * 0.92, color=C2, label="English word initials, 1930–31")
    ax.bar(x + w, p_let, w * 0.92, color=C3, label="English letters, 1930–31")
    ax.set_xticks(x, list(ALPHA))
    ax.set_ylabel("Share of letters")
    ax.set_title("Code letter shares vs word-initial and ordinary English letter frequencies", loc="left")
    ax.legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, -0.12))
    fig.tight_layout()
    fig.savefig(RESULTS / "fig_letter_freq.png", dpi=150)

    fig, ax = plt.subplots(figsize=(8, 3.4))
    bins = np.linspace(min(from_let.min(), from_ini.min()), max(from_let.max(), from_ini.max()), 70)
    ax.hist(from_let, bins, color=C3, alpha=0.75, label="Strings drawn from letter frequencies")
    ax.hist(from_ini, bins, color=C2, alpha=0.75, label="Strings drawn from initial-letter frequencies")
    ax.axvline(code_lr, color=INK2, lw=2)
    ax.annotate(f"Code: {code_lr:+.1f}", (code_lr, ax.get_ylim()[1] * 0.9), xytext=(6, 0),
                textcoords="offset points", color=INK2)
    ax.set_xlabel("log10 likelihood ratio, initials model vs letters model (44-letter strings)")
    ax.set_ylabel("Strings (of 10,000)")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(RESULTS / "fig_lr_null.png", dpi=150)
    print(json.dumps({k: v["log10_LR"] for k, v in res["readings"].items()}, indent=1))
    print(json.dumps(res["null_LR_initials_vs_letters"], indent=1))
    print(json.dumps(res["null_LR_bigram_vs_unigram"], indent=1))


if __name__ == "__main__":
    main()
