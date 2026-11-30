from fractions import Fraction

# ---- Part 1: the catalog statement is truncated and names no concrete problem ----
statement = ("This survey synthesizes the principal descriptive set-theoretic perspectives on "
             "deterministic Cantor sets on the real line and charts directions for future study. "
             "After recounting their historical genesis and compiling an up-to-date taxonomy, we "
             "review the Borel hierarchy and four hierarchically ordered representations-general, nested,...")
print("statement length:", len(statement), "| ends with ellipsis:", statement.endswith("..."))
print("statement cuts off after 'general, nested,' -> the 4 representations are never fully named")
keywords = ["prove", "show that", "determine", "conjecture", "find", "construct", "decide"]
print("concrete task keywords found in statement:", [k for k in keywords if k in statement.lower()])
print("subfield = 'Optimization & Operations Research' but topic = descriptive set theory (mismatch)")

# ---- Part 2: 'exact_numeric_verifier' cannot discriminate Cantor-set claims ----
def level(n):
    iv = [(Fraction(0), Fraction(1))]
    for _ in range(n):
        new = []
        for a, b in iv:
            t = (b - a) / 3
            new.append((a, a + t))
            new.append((b - t, b))
        iv = new
    return iv

def member(x, iv):
    return any(a <= x <= b for a, b in iv)

N = 6
L = level(N)

# Candidate A: the real ternary Cantor set C (described by the infinite construction).
# Candidate B: just the finite union of the 2^N level-N closed intervals
#              (has nonempty interior, positive measure, NOT a Cantor set).
# A finite exact-rational verifier only sees level-N data, which is IDENTICAL for A and B:
endpoints_A = L
endpoints_B = list(L)
print("\nlevel-%d interval count: %d (A) vs %d (B)" % (N, len(endpoints_A), len(endpoints_B)))
print("identical exact rational endpoints:", endpoints_A == endpoints_B)
print("exact total length at level N: %s = %.6f (same for A and B)" % (sum(b - a for a, b in L), float(sum(b - a for a, b in L))))

# A distinguishing point: the midpoint of an interval of level N
a, b = L[0]
x = a + (b - a) / 2
print("witness x =", x)
for k in range(N + 2):
    print("  x in level-%d cover: %s" % (k, member(x, level(k))))
print("x in B (interior point): True ; x in C: False (removed at stage N+1)")

# B has interior: whole small neighbourhood inside, so it is not nowhere dense
eps = (b - a) / 10
print("neighbourhood (x-eps,x+eps) inside B:", a <= x - eps and x + eps <= b)

# Exact-arithmetic 'measure zero' claim is never reached at any finite stage
for n in (N, 20):
    m = Fraction(2, 3) ** n
    print("exact measure of level-%d cover = %s > 0 (limit 0 never reached)" % (n, m if n == N else "2^20/3^20"))
print("\nCONCLUSION: any finite exact-numeric check accepting A also accepts B; Borel/descriptive"
      " claims (perfect, nowhere dense, representation class) are not expressible as exact numeric tests.")
