from fractions import Fraction as F

# Diagonal covariances in units where the vacuum covariance is identity.
# Squeezing maps V to S V S^T for S = diag(2, 1/2).
# Quantum-limited loss with transmissivity 1/2 maps V to (V + I) / 2.
def output_covariance(variance_x, variance_p):
    return ((4 * variance_x + 1) / 2, (variance_p / 4 + 1) / 2)


def purity_squared(covariance):
    variance_x, variance_p = covariance
    return 1 / (variance_x * variance_p)


# Displacement changes first moments only. Every coherent probe has this covariance.
coherent_input = (F(1), F(1))
inverse_squeezed_input = (F(1, 4), F(4))
assert inverse_squeezed_input[0] * inverse_squeezed_input[1] == 1
coherent_output = output_covariance(*coherent_input)
squeezed_output = output_covariance(*inverse_squeezed_input)
coherent_score = purity_squared(coherent_output)
squeezed_score = purity_squared(squeezed_output)
assert coherent_output == (F(5, 2), F(5, 8))
assert squeezed_output == (F(1), F(1))
assert 0 < coherent_score == F(16, 25) < squeezed_score == 1
print(f'Every coherent input gives output purity squared {coherent_score}.')
print(f'An inverse-squeezed vacuum gives output purity squared {squeezed_score}.')
print(f'Exact purity-squared gap: {squeezed_score - coherent_score}.')
print('The coherent outputs are mixed and have positive von Neumann entropy.')
print('The inverse-squeezed input gives a pure output and attains the global minimum entropy of zero.')