import math

def is_buchi(seq):
    # exact integer check of x_{i+2}^2 - 2 x_{i+1}^2 + x_i^2 = 2
    return all(seq[i+2]**2 - 2*seq[i+1]**2 + seq[i]**2 == 2 for i in range(len(seq)-2))

def is_trivial(seq):
    # trivial means x_i = +/-(x + i) for all i
    for s in (1, -1):
        if all(abs(seq[i]) == abs(seq[0] + s*i) for i in range(len(seq))):
            return True
    return False

# Part 1: a naive exact verifier (recurrence only) accepts trivial sequences of ANY length,
# so a 'verified' length-n Buchi sequence for arbitrarily large n is free and says nothing about Buchi's problem.
for n in (10, 100, 1000, 5000):
    seq = [7 + i for i in range(n)]
    print('n=%d recurrence_ok=%s trivial=%s' % (n, is_buchi(seq), is_trivial(seq)))
    assert is_buchi(seq) and is_trivial(seq)

# Part 2: the spec does not say which n, nor that sequences must be non-trivial; show non-trivial ones exist for n=3.
found = []
for a in range(0, 60):
    for b in range(a, 60):
        t = 2*b*b - a*a + 2
        if t < 0:
            continue
        c = math.isqrt(t)
        if c*c == t:
            seq = [a, b, c]
            if is_buchi(seq) and not is_trivial(seq):
                found.append(seq)
print('non-trivial length-3 examples:', found[:5], 'count', len(found))
print('Spec has no target n, no non-triviality condition, and no checkable statement; exact_numeric_verifier is vacuous or ambiguous.')
