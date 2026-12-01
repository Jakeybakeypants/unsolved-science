import json
from fractions import Fraction

# FORM-21206: statement is a catalog template with no concrete mathematical target.
# Verifier criteria: 'Formal proof or exact algebraic/numeric verification with zero approximation'.
# Because no target claim is fixed, ANY trivially true exact identity satisfies the criteria.

def exact_numeric_verifier(payload):
    # Mimics the criteria: exact rational arithmetic, zero approximation.
    lhs = sum(Fraction(1, 2 ** k) for k in range(1, 41)) + Fraction(1, 2 ** 40)
    rhs = Fraction(1)
    return lhs == rhs

# Trivial payload unrelated to thermostatted kinetic models
payload = {"claim": "1/2+1/4+...+1/2^40+1/2^40 = 1"}
ok = exact_numeric_verifier(payload)
print("Payload:", json.dumps(payload))
print("Exact verifier accepts (zero approximation):", ok)

# Show the spec fields that would be needed but are absent
spec_fields = {
    "statement_chars": len("Peer-reviewed open frontier (2012, 0 citations) in Mathematics \u203a Applied Mathematics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."),
    "mentions_thermostat_or_kinetic_equation": False,
    "defines_target_quantity_or_theorem": False,
    "defines_input_schema": False,
    "verifier_repo_exists": False,
}
for k, v in spec_fields.items():
    print(k, "=", v)

# A second unrelated exact claim also passes -> verifier cannot discriminate
other = Fraction(22, 7) - Fraction(314159, 100000) > 0
print("Unrelated exact claim also accepted:", other)
assert ok and other
print("RESULT: criteria are satisfiable by claims with no relation to the source paper's open problems.")
