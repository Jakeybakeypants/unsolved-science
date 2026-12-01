from math import comb

# Synthetic transmission model for the successive-day speech claim.
# Twelve downstream attestations can share one ancestral report.
n = 12
p_root_yes = 0.9
p_root_no = 0.1
copy_error = 0.05
threshold = 0.99


def binomial_mass(k, p):
    return comb(n, k) * p**k * (1 - p)**(n - k)


def shared_mass(k, p_root):
    return p_root * binomial_mass(k, 1 - copy_error) + (1 - p_root) * binomial_mass(k, copy_error)


def marginal(p_root):
    return p_root * (1 - copy_error) + (1 - p_root) * copy_error


def posterior(yes, no):
    return yes / (yes + no)


p_yes, p_no = map(marginal, (p_root_yes, p_root_no))
independent = [posterior(binomial_mass(k, p_yes), binomial_mass(k, p_no)) for k in range(n + 1)]
shared = [posterior(shared_mass(k, p_root_yes), shared_mass(k, p_root_no)) for k in range(n + 1)]
approved = [k for k, score in enumerate(independent) if score >= threshold]
false_positive = sum(shared_mass(k, p_root_no) for k in approved)
nominal_false_positive = sum(binomial_mass(k, p_no) for k in approved)

assert approved == list(range(8, 13))
assert independent[n] > 0.999999999
assert abs(shared[n] - 0.9) < 1e-12
assert max(shared) < threshold
assert 0.099 < false_positive < 0.101
assert false_positive > 1000 * nominal_false_positive
print(f'Unanimous {n}/{n}: independent posterior={independent[n]:.12f}; shared-source posterior={shared[n]:.12f}')
print(f'Illustrative {threshold:.0%} cutoff: independence screen accepts {min(approved)} or more positive attestations; shared-source screen accepts none')
print(f'False acceptance when the historical claim is false: {false_positive:.8f} under shared transmission vs {nominal_false_positive:.8f} under assumed independence')
print(f'False-acceptance inflation: {false_positive / nominal_false_positive:.0f}x')
