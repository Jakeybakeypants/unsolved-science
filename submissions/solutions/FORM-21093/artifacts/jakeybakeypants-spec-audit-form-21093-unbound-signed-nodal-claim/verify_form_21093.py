from fractions import Fraction as Q

# Canonical Fučík Dirichlet test on (0, pi).
# Lengths are in units of pi. A lobe of sign s, left endpoint a,
# and frequency w is (s/w)*sin(w*(x-a)).
# Its endpoint values are exactly zero and its endpoint slopes are s and -s.
w = {1: Q(6), -1: Q(3, 2)}
alpha, beta = w[1]**2, w[-1]**2
signs = (1, -1, 1)
ends = [Q(0)]
for s in signs:
    ends.append(ends[-1] + 1/w[s])
phase_checks = [w[s]*(b-a) for s, a, b in zip(signs, ends, ends[1:])]
residuals = [(alpha if s == 1 else beta) - w[s]**2 for s in signs]
slope_jumps = [t+s for s, t in zip(signs, signs[1:])]
assert phase_checks == [1, 1, 1] and ends[-1] == 1
assert residuals == [0, 0, 0] and slope_jumps == [0, 0]
# The second derivatives also agree at every join because both are zero there.
# Uniqueness for the Lipschitz ODE excludes a zero with zero slope in a
# nonzero solution. Each sign therefore fixes the length of the next lobe.
def first_endpoint_at_or_above_boundary(s):
    x = Q(0)
    nodes = []
    while x < 1:
        x += 1/w[s]
        nodes.append(x)
        s = -s
    return nodes

positive = first_endpoint_at_or_above_boundary(1)
negative = first_endpoint_at_or_above_boundary(-1)
assert positive == [Q(1, 6), Q(5, 6), Q(1)]
assert negative == [Q(2, 3), Q(5, 6), Q(3, 2)]
assert negative[-2] < 1 < negative[-1]
print(f'Exact parameters: alpha={alpha}, beta={beta}')
print('Positive-first endpoints divided by pi:', ', '.join(map(str, positive)))
print('Exact ODE residual multipliers:', residuals, 'exact slope jumps:', slope_jumps)
print('Negative-first endpoints divided by pi:', ', '.join(map(str, negative)))
print(f'The right boundary lies strictly inside the third negative-first lobe: {negative[-2]} < 1 < {negative[-1]}')
print('Two-interior-node Dirichlet existence: unrestricted initial slope = TRUE; negative initial slope = FALSE')
