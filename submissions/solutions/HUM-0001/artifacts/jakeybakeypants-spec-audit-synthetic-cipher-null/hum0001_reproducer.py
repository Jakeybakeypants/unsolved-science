#!/usr/bin/env python3
"""HUM-0001 spec-audit reproducer: synthetic-cipher decipherment benchmark with null controls.

Everything is generated in-script from fixed seeds (no downloads):

1. Two unrelated synthetic CV-syllabic "languages" A and B over the same 75-syllable inventory
   (15 consonants x 5 vowels; Linear B has a syllabary of comparable size). Each has its own
   random phonotactics (sparse Dirichlet syllable-to-syllable transitions), a 3000-word lexicon
   and Zipfian word frequencies. Text is a stream of syllable tokens (no word dividers).
2. A "pseudo-script": the plaintext is enciphered by a hidden random one-to-one map
   syllable -> sign. Corpus sizes N = 250 ... 20000 sign tokens.
3. Baseline decoder: frequency-rank initialisation, then simulated annealing over sign->syllable
   permutations maximising the bigram log-likelihood of the decoded text under a smoothed
   bigram model trained on a separate 200k-token sample of the *hypothesised* language.
4. Conditions per corpus size (5 seeds each):
     true_lm      cipher of A decoded with LM(A)            (the real task)
     wrong_lm     cipher of B decoded with LM(A)            (wrong-language hypothesis)
     shuffled     cipher of A with tokens shuffled, LM(A)   (no sequential structure)
     leak10       as true_lm but 10 signs fixed to their true values (known-value leakage)
   Reported: token accuracy (fraction of tokens decoded to the true syllable; undefined for
   wrong_lm), and the fit statistic S = optimised mean log-likelihood per bigram.
5. Permutation null: S for 200 random permutations of each seed-0 cipher, and the z-score of the
   optimised fits relative to it. A fit-only "significance" test against random mappings is
   shown to be passed by the wrong-language and shuffled controls too.

Run:  python3 hum0001_reproducer.py   (about 1-3 minutes on a laptop CPU)
Writes hum0001_results.json next to the script.
"""
import json
import os
import platform
import time

import numpy as np

NC, NV = 15, 5
K = NC * NV  # 75 syllables / signs
SIZES = [250, 500, 1000, 2000, 5000, 20000]
SEEDS = [0, 1, 2, 3, 4]
LM_TOKENS = 200_000
ITERS = 30_000
N_NULL = 200


def make_language(seed):
    r = np.random.default_rng(seed)
    trans = r.dirichlet(np.full(K, 0.08), size=K)  # sparse phonotactics
    start = r.dirichlet(np.full(K, 0.3))
    words = []
    for _ in range(3000):
        L = r.choice([1, 2, 3, 4], p=[0.15, 0.4, 0.3, 0.15])
        s = [r.choice(K, p=start)]
        for _ in range(L - 1):
            s.append(r.choice(K, p=trans[s[-1]]))
        words.append(s)
    zipf = 1.0 / np.arange(1, 3001) ** 1.05
    zipf /= zipf.sum()
    return words, zipf


def sample_text(lang, n_tokens, seed):
    words, zipf = lang
    r = np.random.default_rng(seed)
    out = []
    while len(out) < n_tokens:
        for w in r.choice(len(words), size=2000, p=zipf):
            out.extend(words[w])
    return np.array(out[:n_tokens])


def bigram_counts(seq):
    C = np.zeros((K, K))
    np.add.at(C, (seq[:-1], seq[1:]), 1)
    return C


def bigram_lm(seq, alpha=0.1):
    C = bigram_counts(seq) + alpha
    return np.log(C / C.sum(axis=1, keepdims=True))


def score(C, L, p):
    return float((C * L[np.ix_(p, p)]).sum())


def decode(cipher, L, uni, seed, fixed=None):
    """Return mapping p (sign -> syllable) maximising bigram LL; fixed = {sign: syllable}."""
    r = np.random.default_rng(seed)
    C = bigram_counts(cipher)
    nb = C.sum()
    # frequency-rank initialisation
    sf = np.bincount(cipher, minlength=K)
    p = np.empty(K, dtype=int)
    p[np.argsort(-sf, kind="stable")] = np.argsort(-uni, kind="stable")
    free = np.arange(K)
    if fixed:
        for s, y in fixed.items():
            j = int(np.where(p == y)[0][0])
            p[j], p[s] = p[s], y
        free = np.array([s for s in range(K) if s not in fixed])
    cur = score(C, L, p) / nb
    best, bestp = cur, p.copy()
    for it in range(ITERS):
        T = 0.05 * (1 - it / ITERS) + 1e-4
        a, b = r.choice(free, 2, replace=False)
        p[a], p[b] = p[b], p[a]
        new = score(C, L, p) / nb
        if new >= cur or r.random() < np.exp((new - cur) / T):
            cur = new
            if cur > best:
                best, bestp = cur, p.copy()
        else:
            p[a], p[b] = p[b], p[a]
    return bestp, best


def main():
    t0 = time.time()
    langA, langB = make_language(101), make_language(202)
    lmtext = sample_text(langA, LM_TOKENS, 9001)
    L = bigram_lm(lmtext)
    uni = np.bincount(lmtext, minlength=K).astype(float)
    rows = []
    null = {}
    for N in SIZES:
        for sd in SEEDS:
            r = np.random.default_rng(1000 * N + sd)
            key = r.permutation(K)  # syllable -> sign
            inv = np.argsort(key)  # sign -> syllable (truth)
            plainA = sample_text(langA, N, 5000 + 31 * sd + N)
            plainB = sample_text(langB, N, 7000 + 31 * sd + N)
            cA, cB = key[plainA], key[plainB]
            cS = r.permutation(cA)
            fixed = {int(key[y]): int(y) for y in np.argsort(-uni)[20:30]}  # 10 mid-frequency signs
            for cond, ciph, fx in [("true_lm", cA, None), ("wrong_lm", cB, None),
                                   ("shuffled", cS, None), ("leak10", cA, fixed)]:
                p, S = decode(ciph, L, uni, sd, fx)
                acc = None
                if cond != "wrong_lm":
                    acc = float(np.mean(p[ciph] == inv[ciph]))
                    if fx:  # accuracy on non-leaked tokens only
                        m = ~np.isin(ciph, list(fx))
                        acc = float(np.mean(p[ciph[m]] == inv[ciph[m]]))
                rows.append({"N": N, "seed": sd, "condition": cond, "token_accuracy": acc, "S": S})
                if sd == 0:  # random-permutation null for this very cipher
                    C = bigram_counts(ciph)
                    rn = np.random.default_rng(42 + N)
                    ns = [score(C, L, rn.permutation(K)) / C.sum() for _ in range(N_NULL)]
                    null[(N, cond)] = {"mean": float(np.mean(ns)), "sd": float(np.std(ns)),
                                       "max": float(np.max(ns))}
                    if cond == "true_lm":
                        null[(N, cond)]["S_oracle_true_mapping"] = score(C, L, inv) / C.sum()
        print(f"N={N} done, {time.time() - t0:.0f}s", flush=True)

    summary = []
    for N in SIZES:
        ent = {"N": N}
        for cond in ["true_lm", "wrong_lm", "shuffled", "leak10"]:
            rs = [x for x in rows if x["N"] == N and x["condition"] == cond]
            S = np.array([x["S"] for x in rs])
            d = {"S_mean": float(S.mean()), "S_min": float(S.min()), "S_max": float(S.max())}
            if rs[0]["token_accuracy"] is not None:
                a = np.array([x["token_accuracy"] for x in rs])
                d.update(acc_mean=float(a.mean()), acc_min=float(a.min()), acc_max=float(a.max()))
            nl = null[(N, cond)]
            d["random_perm_null_seed0"] = nl
            d["z_vs_random_perm_null_seed0"] = float((rs[0]["S"] - nl["mean"]) / nl["sd"])
            ent[cond] = d
        ent["wrong_lm_S_overlaps_true_lm_S"] = bool(ent["wrong_lm"]["S_max"] >= ent["true_lm"]["S_min"])
        summary.append(ent)

    out = {
        "script": "hum0001_reproducer.py",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "config": {"syllables": K, "sizes": SIZES, "seeds": SEEDS, "lm_tokens": LM_TOKENS,
                   "anneal_iters": ITERS, "null_perms": N_NULL, "lexicon_words": 3000,
                   "language_seeds": {"A": 101, "B": 202}, "chance_type_accuracy": 1 / K},
        "summary": summary,
        "runs": rows,
        "seconds": round(time.time() - t0, 1),
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hum0001_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    for e in summary:
        print(e["N"], {c: {k: round(v, 3) for k, v in e[c].items() if k != "random_perm_null_seed0"} for c in
                       ["true_lm", "wrong_lm", "shuffled", "leak10"]}, "overlap:", e["wrong_lm_S_overlaps_true_lm_S"])


if __name__ == "__main__":
    main()
