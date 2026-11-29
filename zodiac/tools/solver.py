"""Simulated-annealing solver for short homophonic (or simple) substitution ciphers.

A cipher is a list of symbol tokens (strings). A key maps each distinct symbol to a letter.
- homophonic mode: any symbols may share a letter (the Z408/Z340 system).
- strict mode: distinct symbols get distinct letters (simple substitution).
- fixed: optional {symbol: letter} that the search may not change (e.g. a key borrowed from Z408).

Score = sum of log10 quadgram probabilities over the plaintext (no word breaks).
Moves change one symbol's letter (homophonic) or swap two symbols' letters (strict), with delta scoring.
"""
import math
import random
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_NG = np.load(ROOT / "data" / "ngrams.npz")
Q4 = _NG["q4"].astype(float).tolist()
P1 = _NG["p1"]
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOG10 = [0.0] + [math.log10(i) for i in range(1, 400)]


def score_text(s):
    x = [ord(c) - 65 for c in s]
    return sum(Q4[((x[i] * 26 + x[i + 1]) * 26 + x[i + 2]) * 26 + x[i + 3]] for i in range(len(x) - 3))


class Problem:
    def __init__(self, tokens, fixed=None, strict=False):
        self.tokens = list(tokens)
        self.syms = sorted(set(tokens), key=tokens.index)
        self.sid = {s: i for i, s in enumerate(self.syms)}
        self.ct = [self.sid[t] for t in tokens]
        self.n = len(tokens)
        self.fixed = {self.sid[s]: ALPHA.index(l) for s, l in (fixed or {}).items() if s in self.sid}
        self.free = [i for i in range(len(self.syms)) if i not in self.fixed]
        self.strict = strict
        # quadgram windows touched by each symbol
        self.touch = [sorted({w for p, c in enumerate(self.ct) if c == s
                              for w in range(max(0, p - 3), min(p, self.n - 4) + 1)})
                      for s in range(len(self.syms))]

    def qwin(self, key, w):
        c = self.ct
        return Q4[((key[c[w]] * 26 + key[c[w + 1]]) * 26 + key[c[w + 2]]) * 26 + key[c[w + 3]]]

    def total(self, key):
        return sum(self.qwin(key, w) for w in range(self.n - 3))

    def counts(self, key):
        c = [0] * 26
        for s in self.ct:
            c[key[s]] += 1
        return c

    def homs(self, key):
        h = [0] * 26
        for l in key:
            h[l] += 1
        return h

    @staticmethod
    def pen(cnt, hom):
        """sum over letters of count * log10(#homophones): -log10 P(cipher | plaintext, key) when each
        letter picks one of its homophones uniformly. Zero for simple substitution."""
        return sum(c * LOG10[h] for c, h in zip(cnt, hom) if c)

    def plain(self, key):
        return "".join(ALPHA[key[c]] for c in self.ct)

    def random_key(self, rng):
        if self.strict:
            letters = rng.sample(range(26), len(self.syms))
        else:
            letters = [rng.choices(range(26), weights=P1)[0] for _ in self.syms]
        key = list(letters)
        for s, l in self.fixed.items():
            key[s] = l
        return key


BETA = 1.0  # weight of the homophone-likelihood term (1.0 = the plain Bayesian likelihood)


def fitness(prob, key, beta=None):
    beta = BETA if beta is None else beta
    return prob.total(key) - beta * prob.pen(prob.counts(key), prob.homs(key))


def anneal(prob, rng, iters=60000, t0=1.0, t1=0.03, beta=None):
    beta = BETA if beta is None else beta
    key = prob.random_key(rng)
    cnt = prob.counts(key)
    hom = prob.homs(key)
    mult = [prob.ct.count(s) for s in range(len(prob.syms))]
    pen = prob.pen(cnt, hom)
    cur = prob.total(key) - beta * pen
    best, bkey = cur, key[:]
    free = prob.free
    if not free:
        return cur, key
    for it in range(iters):
        t = t0 * (t1 / t0) ** (it / iters)
        a = rng.choice(free)
        la = key[a]
        nl = rng.randrange(26)
        if nl == la:
            continue
        b = None
        if prob.strict:
            b = next((s for s in range(len(key)) if key[s] == nl), None)
            if b is not None and b in prob.fixed:
                continue
        wins = set(prob.touch[a]) | (set(prob.touch[b]) if b is not None else set())
        old = sum(prob.qwin(key, w) for w in wins)
        key[a] = nl
        if b is not None:
            key[b] = la
        d = sum(prob.qwin(key, w) for w in wins) - old
        if not prob.strict and beta:
            m = mult[a]
            cnt[la] -= m; cnt[nl] += m; hom[la] -= 1; hom[nl] += 1
            pen2 = prob.pen(cnt, hom)
            d -= beta * (pen2 - pen)
        if d >= 0 or rng.random() < math.exp(d / t):
            cur += d
            if not prob.strict and beta:
                pen = pen2
        else:
            key[a] = la
            if b is not None:
                key[b] = nl
            if not prob.strict and beta:
                cnt[la] += m; cnt[nl] -= m; hom[la] += 1; hom[nl] -= 1
        if cur > best:
            best, bkey = cur, key[:]
    return best, bkey


def gibbs(prob, rng, sweeps=300, t0=15.0, t1=0.3, beta=None):
    """Heat-bath annealing: visit each free symbol, score all 26 letters for it, sample one with
    probability ~ exp(delta / T). Much stronger than single random moves for homophonic keys.
    In strict mode a letter already used by another free symbol is swapped with it."""
    beta = BETA if beta is None else beta
    key = prob.random_key(rng)
    cnt = prob.counts(key)
    hom = prob.homs(key)
    mult = [prob.ct.count(s) for s in range(len(prob.syms))]
    free = prob.free
    best, bkey = fitness(prob, key, beta), key[:]
    if not free:
        return best, key
    for sw in range(sweeps):
        t = t0 * (t1 / t0) ** (sw / max(1, sweeps - 1))
        order = free[:]
        rng.shuffle(order)
        for a in order:
            la = key[a]
            m = mult[a]
            wins = prob.touch[a]
            ds = []
            for nl in range(26):
                b = None
                if prob.strict and nl != la:
                    b = next((s for s in range(len(key)) if key[s] == nl), None)
                    if b is not None and b in prob.fixed:
                        ds.append(-1e9)
                        continue
                ws = set(wins) | (set(prob.touch[b]) if b is not None else set())
                key[a] = nl
                if b is not None:
                    key[b] = la
                q = sum(prob.qwin(key, w) for w in ws)
                key[a] = la
                if b is not None:
                    key[b] = nl
                q0 = sum(prob.qwin(key, w) for w in ws)
                d = q - q0
                if not prob.strict and beta and nl != la:
                    old = (cnt[la] * LOG10[hom[la]] + (cnt[nl] * LOG10[hom[nl]] if cnt[nl] else 0))
                    c1, h1 = cnt[la] - m, hom[la] - 1
                    c2, h2 = cnt[nl] + m, hom[nl] + 1
                    new = (c1 * LOG10[h1] if c1 else 0) + c2 * LOG10[h2]
                    d -= beta * (new - old)
                ds.append(d)
            mx = max(ds)
            ws_ = [math.exp((d - mx) / t) for d in ds]
            nl = rng.choices(range(26), weights=ws_)[0]
            if nl != la:
                if prob.strict:
                    b = next((s for s in range(len(key)) if key[s] == nl), None)
                    if b is not None:
                        key[b] = la
                key[a] = nl
                cnt[la] -= m; cnt[nl] += m; hom[la] -= 1; hom[nl] += 1
        f = fitness(prob, key, beta)
        if f > best:
            best, bkey = f, key[:]
    return best, bkey


def solve(tokens, restarts=10, iters=300, seed=0, fixed=None, strict=False, keep=10, beta=None):
    """Return (best_score, best_plain, top list of distinct (score, plain))."""
    prob = Problem(tokens, fixed=fixed, strict=strict)
    rng = random.Random(seed)
    seen = {}
    for _ in range(restarts):
        s, k = gibbs(prob, rng, sweeps=iters, beta=beta)
        p = prob.plain(k)
        seen[p] = max(seen.get(p, -1e9), s)
    top = sorted(((s, p) for p, s in seen.items()), reverse=True)[:keep]
    return top[0][0], top[0][1], top


if __name__ == "__main__":
    # smoke test: encrypt a Z408 sentence with a random homophonic key and solve it
    pt = "ILIKEKILLINGPEOPLEBECAUSEITISSOMUCHFUNITISMOREFUNTHANKILLINGWILDGAME"
    rng = random.Random(1)
    homs = {c: [f"{c}{i}" for i in range(rng.randint(1, 3))] for c in ALPHA}
    ct = [rng.choice(homs[c]) for c in pt]
    import sys
    for beta in [0.0, 1.0, 2.0, 3.0]:
        b, p, top = solve(ct, restarts=6, iters=80000, beta=beta)
        tp = Problem(ct)
        tk = [ALPHA.index(pt[tp.tokens.index(s)]) for s in tp.syms]
        print(beta, len(set(ct)), "symbols", round(b, 1), p, "| true fitness", round(fitness(tp, tk, beta), 1))
