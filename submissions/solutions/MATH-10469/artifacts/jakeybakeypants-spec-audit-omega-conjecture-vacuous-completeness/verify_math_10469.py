# MATH-10469 spec audit: the statement never fixes the proof relation, so 'completeness' is vacuous.
# Toy model: propositional logic over 2 variables. A 'logic' is a class K of valuations.
# Validity V_K = formulas true on every valuation in K.
# The spec only asks for 'an analogue of Goedel completeness' (provable <=> valid),
# with no requirement that proofs be finitary/absolute/checkable (Woodin's real requirement:
# Omega-proofs are universally Baire sets with a definite verification condition).
from itertools import product

VALS = list(product([0, 1], repeat=2))          # 4 valuations of (p,q)
FORMULAS = list(range(16))                      # formula = 4-bit truth table

def holds(f, vi):
    return (f >> vi) & 1

def validity(K):
    return {f for f in FORMULAS if all(holds(f, v) for v in K)}

# Degenerate 'proof' relation: a proof of phi is just the assertion that phi is valid.
def trivial_provable(K, f):
    return validity_cache[K](f)

validity_cache = {}

def completeness_predicate(prov, K):
    V = validity(K)
    sound = all((f in V) for f in FORMULAS if prov(K, f))
    complete = all(prov(K, f) for f in V)
    return sound and complete

# Build trivial relation per K
families = []
for mask in range(1, 16):
    K = tuple(i for i in range(4) if (mask >> i) & 1)
    families.append(K)
    V = validity(K)
    validity_cache[K] = (lambda V: (lambda f: f in V))(V)

# Genuinely weak/incomplete relation for contrast: only the tautology (f=15) is provable.
def weak_provable(K, f):
    return f == 15

triv_pass = sum(completeness_predicate(trivial_provable, K) for K in families)
weak_pass = sum(completeness_predicate(weak_provable, K) for K in families)

print("Logics (valuation classes) tested:", len(families))
print("Trivial 'proof=validity' relation passes completeness for", triv_pass, "/", len(families))
print("Genuinely restricted relation passes for", weak_pass, "/", len(families))

# Cost of 'checking' a trivial proof = enumerating all models (no finitary certificate)
K = families[-1]
print("Checking a trivial 'proof' requires scanning", len(K), "models; no model-independent certificate.")

assert triv_pass == len(families)
assert weak_pass < len(families)
print("RESULT: the spec's completeness predicate is satisfied by a vacuous proof relation in 100% of cases.")
print("Hence 'analogue of Goedel completeness' without a fixed Omega-proof definition (universally Baire"
      " witnesses, base theory ZFC + proper class of Woodins as hypothesis) is gameable.")
print("Also: statement is not a numeric/algebraic claim, so 'exact_numeric_verifier' cannot certify it.")
