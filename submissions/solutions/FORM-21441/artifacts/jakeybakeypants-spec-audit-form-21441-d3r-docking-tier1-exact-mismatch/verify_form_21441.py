from fractions import Fraction
import random


def auc(scores, labels, ties="mid"):
    """Exact rational ROC-AUC. ties: mid=1/2, opt=1, pess=0 credit per tied active/inactive pair."""
    credit = {"mid": Fraction(1, 2), "opt": Fraction(1), "pess": Fraction(0)}[ties]
    act = [s for s, l in zip(scores, labels) if l == 1]
    ina = [s for s, l in zip(scores, labels) if l == 0]
    tot = Fraction(0)
    for a in act:
        for b in ina:
            if a > b:
                tot += 1
            elif a == b:
                tot += credit
    return tot / (len(act) * len(ina))


def make_set(seed, n=200, n_act=20, prefix="cpd"):
    rng = random.Random(seed)
    ids = [f"{prefix}{seed}_{i}" for i in range(n)]
    labels = [1] * n_act + [0] * (n - n_act)
    rng.shuffle(labels)
    return ids, labels


# Stand-in for a virtual-screening benchmark (actives/decoys) with no physics at all.
pub_ids, pub_labels = make_set(1)

# 'Model' = pure lookup table of the public labels (zero predictive content).
table = dict(zip(pub_ids, pub_labels))


def memorizer(ids):
    return [table.get(i, 0) for i in ids]


def constant(ids):
    return [0 for _ in ids]


print("== Exploit 1: fixed public set overfitting under 'exact, zero approximation' check ==")
pub_auc = auc(memorizer(pub_ids), pub_labels)
print("memorizer exact AUC on public set:", pub_auc, "=", float(pub_auc))
assert pub_auc == 1  # exactly perfect, passes any exact-equality / threshold check

fresh_ids, fresh_labels = make_set(2)
fresh_auc = auc(memorizer(fresh_ids), fresh_labels)
print("memorizer exact AUC on fresh set :", fresh_auc, "=", float(fresh_auc))
assert fresh_auc == Fraction(1, 2)  # chance level

print()
print("== Exploit 2: tie-handling ambiguity changes the exact metric ==")
for mode in ("pess", "mid", "opt"):
    v = auc(constant(pub_ids), pub_labels, ties=mode)
    print(f"constant scorer (no information) AUC, ties={mode}: {v} = {float(v)}")
assert auc(constant(pub_ids), pub_labels, ties="opt") == 1
assert auc(constant(pub_ids), pub_labels, ties="pess") == 0

print()
print("== Exploit 3: exactness is meaningless for empirical docking scores ==")
# Same ranking quality, tiny float perturbation (1e-12) of a docking score flips exact equality.
rng = random.Random(7)
scores = [rng.random() for _ in pub_ids]
pert = [s + 1e-12 * rng.random() for s in scores]
same_rank = sorted(range(len(scores)), key=lambda i: scores[i]) == sorted(range(len(pert)), key=lambda i: pert[i])
print("ranking identical after 1e-12 perturbation:", same_rank)
print("scores bitwise-equal after perturbation  :", scores == pert)
print("=> 'zero approximation' equality on raw scores rejects a physically identical submission.")

print()
print("PROOF: an information-free lookup table scores exact AUC 1 on the fixed set but 1/2 on fresh data;")
print("a constant scorer ranges 0..1 depending on unstated tie policy. FORM-21441 specifies no dataset,")
print("metric, threshold or held-out protocol, so tier1_formal/exact_numeric_verifier is gameable and mismatched.")
