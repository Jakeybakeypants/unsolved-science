from math import exp, isclose, log, sqrt


def main():
    bulk_diffusivity = 1e-17  # m^2/s
    anneal_time = 1e6  # s
    boundary_width = 5e-10  # m
    bulk_diffusion_length = sqrt(bulk_diffusivity * anneal_time)
    tail_factor = 1.322 * sqrt(bulk_diffusivity / anneal_time)
    parameter_pairs = [(1.0, 1e-9), (100.0, 1e-11)]
    reference_product = parameter_pairs[0][0] * boundary_width * parameter_pairs[0][1]
    reference_slope = (tail_factor / reference_product) ** (3.0 / 5.0)
    depths = [(exponent / reference_slope) ** (5.0 / 6.0) for exponent in range(3, 13)]
    transformed_depths = [depth ** (6.0 / 5.0) for depth in depths]
    profiles = []

    for segregation_factor, boundary_diffusivity in parameter_pairs:
        product = segregation_factor * boundary_width * boundary_diffusivity
        alpha = segregation_factor * boundary_width / (2.0 * bulk_diffusion_length)
        beta = product / (2.0 * bulk_diffusivity * bulk_diffusion_length)
        assert alpha < 0.01 and beta > 1000.0
        slope = (tail_factor / product) ** (3.0 / 5.0)
        profile = [exp(-slope * x) for x in transformed_depths]
        profiles.append(profile)
        fitted_slope = (log(profile[0]) - log(profile[-1])) / (transformed_depths[-1] - transformed_depths[0])
        fitted_product = tail_factor * fitted_slope ** (-5.0 / 3.0)
        assert isclose(fitted_product, reference_product, rel_tol=1e-12)
        print(f's={segregation_factor:g}, D_gb={boundary_diffusivity:.3e} m^2/s, alpha={alpha:.3e}, beta={beta:.3e}, fitted P={fitted_product:.3e} m^3/s')

    max_relative_difference = max(abs(a - b) / a for a, b in zip(*profiles))
    diffusivity_ratio = parameter_pairs[0][1] / parameter_pairs[1][1]
    assert max_relative_difference < 1e-12
    assert isclose(diffusivity_ratio, 100.0)
    print(f'Maximum pointwise relative tail difference: {max_relative_difference:.3e}')
    print(f'Ratio of candidate grain-boundary diffusivities: {diffusivity_ratio:.0f}')


if __name__ == '__main__':
    main()
