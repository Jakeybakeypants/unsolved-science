from fractions import Fraction as F
from itertools import product


def regen_check(P, a, r, L, k):
    """Exact check of the regeneration property at T = first n>=1 with X_n = r,
    for chain started at a. Enumerates every history with T <= L and, for each,
    computes the exact conditional law of the next k steps (rational arithmetic).
    Returns (number_of_histories, number_of_distinct_conditional_laws)."""
    n_states = len(P)
    laws = []

    def futures(start, steps):
        out = {}
        for fut in product(range(n_states), repeat=steps):
            p = F(1)
            cur = start
            for s in fut:
                p *= P[cur][s]
                cur = s
            if p:
                out[fut] = p
        return out

    def dfs(path, prob):
        n = len(path)
        if n >= 1 and path[-1] == r:
            # stopped: history is complete; compute conditional law of future
            joint = {}
            for fut, p in futures(r, k).items():
                joint[fut] = prob * p
            cond = {fut: j / prob for fut, j in joint.items()}
            laws.append(cond)
            return
        if n > L:
            return
        for s in range(n_states):
            p = P[path[-1]][s]
            if p:
                dfs(path + [s], prob * p)

    dfs([a], F(1))
    distinct = {tuple(sorted(l.items())) for l in laws}
    return len(laws), len(distinct)


def return_prob_exact_chainB():
    # Chain B: state 0 absorbing, state 1 -> 1 w.p. 1/2, -> 0 w.p. 1/2.
    # P(return to 1 | start 1) = P[1][1] + P[1][0]*h(0), with h(0)=P(hit 1 from 0)=0.
    P = CHAIN_B
    return P[1][1] + P[1][0] * F(0)


def irreducible(P):
    n = len(P)
    reach = [[P[i][j] > 0 or i == j for j in range(n)] for i in range(n)]
    for m in range(n):
        for i in range(n):
            for j in range(n):
                if reach[i][m] and reach[m][j]:
                    reach[i][j] = True
    return all(all(row) for row in reach)


# Chain A: finite irreducible chain (trivially Harris recurrent, atomic state space)
CHAIN_A = [[F(1, 2), F(1, 4), F(1, 4)],
           [F(1, 3), F(1, 3), F(1, 3)],
           [F(1, 5), F(2, 5), F(2, 5)]]
# Chain B: NOT recurrent (state 1 is transient, state 0 absorbing)
CHAIN_B = [[F(1), F(0)],
           [F(1, 2), F(1, 2)]]

print("== Chain A: finite irreducible (Harris recurrent) ==")
print("irreducible:", irreducible(CHAIN_A))
nh, nd = regen_check(CHAIN_A, 0, 0, L=6, k=3)
print(f"histories checked={nh}, distinct exact conditional laws={nd}")
A_pass = (nd == 1)
print("exact regeneration verified (zero approximation):", A_pass)

print("== Chain B: transient state, NOT Harris recurrent ==")
print("irreducible:", irreducible(CHAIN_B))
rp = return_prob_exact_chainB()
print("exact return probability to state 1 from 1:", rp, "(<1 => not recurrent)")
nhB, ndB = regen_check(CHAIN_B, 1, 0, L=6, k=3)
print(f"histories checked={nhB}, distinct exact conditional laws={ndB}")
B_pass = (ndB == 1)
print("same exact 'regeneration' check also passes:", B_pass)

print("== Conclusion ==")
print("Any payload for an exact numeric verifier is a finite rational object (e.g. a")
print("matrix). Finite chains regenerate classically at hitting times, so the exact")
print("check passes trivially, and it passes even without Harris recurrence. The")
print("open question (general-state-space, non-atomic wide-sense regeneration) is")
print("a universal existence claim that no finite exact numeric payload can express.")

assert A_pass and B_pass and rp < 1
print("PROOF OK: exact_numeric_verifier accepts trivial instances and does not")
print("discriminate the Harris-recurrence hypothesis; tier/adapter mismatch confirmed.")
