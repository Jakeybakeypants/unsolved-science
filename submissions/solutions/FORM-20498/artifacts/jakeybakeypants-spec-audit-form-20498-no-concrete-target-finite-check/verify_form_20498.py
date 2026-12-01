# Demonstrates that an 'exact numeric' finite check cannot certify a universal claim about semilinear sets,
# and that FORM-20498 states no concrete target, so any such finite check could be submitted as a 'verification'.

BOUND = 10**5
OFFSET = 10**6 + 1

def in_A(n):
    # linear set {3k : k >= 0}
    return n >= 0 and n % 3 == 0

def in_B(n):
    # semilinear set: A union {OFFSET + 3k : k >= 0}, a finite union of linear sets
    return in_A(n) or (n >= OFFSET and (n - OFFSET) % 3 == 0)

# Exact integer arithmetic, zero approximation, over every n up to BOUND
mismatch_small = [n for n in range(BOUND + 1) if in_A(n) != in_B(n)]
print('exact finite check up to', BOUND, '-> mismatches:', len(mismatch_small))
print('finite exact verifier verdict: A == B ->', len(mismatch_small) == 0)

# The sets are in fact different, witnessed just beyond the checked range
w = OFFSET
print('witness n =', w, 'in A:', in_A(w), 'in B:', in_B(w))
assert len(mismatch_small) == 0 and in_A(w) != in_B(w)
print('PROOF: a zero-approximation finite check accepts the false claim A == B; exact_numeric_verifier')
print('cannot certify universal semilinear-set statements, and no concrete target is stated to restrict submissions.')
