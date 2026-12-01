import math
from fractions import Fraction

# SOC-20118 is a survey-style entry ('Paradigms, Opportunities, and Open Problems').
# Its statement contains NO formal claim, and verification is tier1_formal /
# exact_numeric_verifier with criteria 'Formal proof (Lean 4 / Coq) or exact
# algebraic/numeric verification with zero approximation'. verifier_repo is
# 'pending', so nothing fixes a theorem, model, parameters, or reference answer.
# Below: the weakest literal reading of the criteria as a checker.

def literal_exact_verifier(payload):
    """Accepts if the submitter's own exact claim equals the exact value of the
    submitter's own model. This is all the catalog entry determines."""
    model = payload['model']
    claim = Fraction(payload['claim'])
    value = model()
    return value is not None and claim == value

# 1. Vacuous / tautological submission passes.
trivial = {'claim': Fraction(0), 'model': lambda: Fraction(0)}
print('trivial tautology accepted        :', literal_exact_verifier(trivial))

# 2. Model is unidentified: three reverse-logistics lot-size models, same
#    topic, same demand data, different exact answers.
D, K, h = 1800, 100, 1

def exact_sqrt(n):
    r = math.isqrt(n)
    return Fraction(r) if r * r == n else None  # None -> no exact rational

def model_forward_only():            # classic EOQ, no returns
    return exact_sqrt(2 * D * K // h)

def model_returns_550():             # returns offset 550 units of demand
    return exact_sqrt(2 * (D - 550) * K // h)

def model_returns_800():             # returns offset 800 units of demand
    return exact_sqrt(2 * (D - 800) * K // h)

vals = {
    'forward_only': model_forward_only(),
    'returns_550': model_returns_550(),
    'returns_800': model_returns_800(),
}
print('exact answers per plausible model :', vals)

# Same claim (Q* = 600) is 'verified' or 'refuted' purely by which model the
# submitter picks; the catalog entry does not choose.
claim600 = Fraction(600)
res = {k: (v == claim600) for k, v in vals.items()}
print('claim Q*=600 accepted per model   :', res)

# 3. 'Zero approximation' on a correct irrational optimum is unsatisfiable
#    with exact rationals, so the true optimum of model returns_800 is
#    rejected; submitters are pushed to choose parameters whose optimum is a
#    perfect square (cherry-picked instance).
print('true optimum sqrt(200000)=%.6f has exact rational form: %s'
      % (math.sqrt(200000), vals['returns_800'] is not None))

# 4. A Lean-style 'proof' of an arbitrary true statement (1+1=2) satisfies the
#    'formal proof' branch; nothing ties it to reverse logistics.
print('arbitrary true arithmetic fact 1+1==2 :', 1 + 1 == 2)

assert literal_exact_verifier(trivial)
assert vals['forward_only'] == 600 and vals['returns_550'] == 500
assert vals['returns_800'] is None
assert res['forward_only'] and not res['returns_550']
print('PROOF: criteria admit vacuous passes and are model-ambiguous.')
