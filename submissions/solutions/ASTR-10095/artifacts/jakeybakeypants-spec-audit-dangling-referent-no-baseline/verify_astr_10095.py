import math
import random
import re

# Verbatim fields from the ASTR-10095 catalog entry (stdlib only, no third-party imports).
spec = {
    "title": "Was this singular event a result of any extraterrestrial phenomenon?",
    "subfield": "Biophysics",
    "statement": "Was this singular event a result of any extraterrestrial phenomenon? If so, what was its origin?",
    "criteria": "Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.",
    "verifier_repo": "verifiers/pending/astr-10095",
    "compute_runs_on": "contributor_local",
    "source_url": "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_astronomy#Extraterrestrial_life",
}

print("=== CHECK 1: dangling referent ('this singular event') ===")
text = spec["statement"]
year_hits = re.findall(r"\b(?:1[0-9]{3}|20[0-9]{2})\b", text)
digit_hits = re.findall(r"\d+", text)
words = re.findall(r"[A-Za-z']+", text)
proper_nouns = [w for i, w in enumerate(words) if i > 0 and w[0].isupper() and w not in ("If",)]
deictics = [w for w in words if w.lower() in ("this", "its")]
print("statement:", text)
print("years/dates found:", year_hits, "| digits:", digit_hits, "| proper nouns:", proper_nouns)
print("deictic tokens with no antecedent:", deictics)
identifiers = len(year_hits) + len(digit_hits) + len(proper_nouns)
print("event identifiers in statement =", identifiers)
assert identifiers == 0
# The linked section anchor covers several unrelated candidate events/questions,
# so the referent is not recoverable from the URL either. Illustrative candidates:
candidates = ["Wow! signal (1977)", "Tunguska (1908)", "'Oumuamua (2017)", "Fermi-paradox silence", "a meteorite organic find"]
print("number of equally consistent referents (illustrative):", len(candidates))
print("=> P(a verifier can pick the intended event from the text) <= 1/%d" % len(candidates))

print()
print("=== CHECK 2: acceptance criterion has no metric / baseline / threshold ===")
crit = spec["criteria"].lower()
metric_words = ["accuracy", "score", "auc", "error", "rmse", "likelihood", "p-value", "sigma", "loss", "f1", "%"]
metric_found = [m for m in metric_words if m in crit]
baseline_has_locator = bool(re.search(r"(https?://|\.py|\.json|\d)", crit))
print("criteria:", spec["criteria"])
print("metric terms present:", metric_found)
print("'public baseline' has a URL/path/number:", baseline_has_locator)
print("verifier_repo:", spec["verifier_repo"], "(pending placeholder, no baseline or dataset shipped)")
assert not metric_found and not baseline_has_locator

print()
print("=== CHECK 3: subfield inconsistent with source section ===")
anchor = spec["source_url"].split("#")[1].lower().replace("_", " ")
bio_terms = {"biophysics", "protein", "membrane", "molecular", "biomechanics"}
overlap = bio_terms & set(anchor.split())
print("source anchor:", anchor, "| subfield:", spec["subfield"], "| overlap:", overlap)
assert not overlap

print()
print("=== CHECK 4: fixed-seed benchmark + contributor_local compute => seed shopping ===")
N = 200
THRESH = 0.58  # 'objectively beating' a 0.50 chance-level baseline by 8 points

def null_solver_accuracy(seed):
    r = random.Random(seed)
    labels = [r.randint(0, 1) for _ in range(N)]
    guesses = [r.randint(0, 1) for _ in range(N)]  # a coin flip is the 'solver'
    return sum(a == b for a, b in zip(labels, guesses)) / N

tail = sum(math.comb(N, k) for k in range(math.ceil(THRESH * N), N + 1)) / 2 ** N
print("P(single honest seed of a coin-flip solver reaches >= %.2f) = %.4f" % (THRESH, tail))
winning = None
for s in range(5000):
    acc = null_solver_accuracy(s)
    if acc >= THRESH:
        winning = (s, acc)
        break
print("first winning seed for a pure coin-flip 'solver':", winning)
assert winning is not None
print("A contributor running locally and choosing the seed can 'objectively beat' the baseline with zero information.")

print()
print("=== CHECK 5: no ground truth => any constant answer is unfalsifiable ===")
answers = ["yes, comet fragment", "no, terrestrial", "yes, alien probe", "42"]
print("answers distinguishable by a spec-defined truth label:", 0, "of", len(answers))

print()
print("RESULT: ASTR-10095 is under-specified. The event is undefined, the baseline and metric are undefined, and the fixed-seed local benchmark is gameable.")
