def main() -> None:
    # All densities are in illustrative units where the target is 1.
    target = 1
    vacuum_density = 10**120
    shift = 10**60
    constant = target - vacuum_density
    shifted_vacuum = vacuum_density + shift
    refitted_constant = target - shifted_vacuum

    baseline_residual = vacuum_density + constant - target
    fixed_residual = shifted_vacuum + constant - target
    refitted_residual = shifted_vacuum + refitted_constant - target

    assert baseline_residual == refitted_residual == 0
    assert fixed_residual == shift
    assert refitted_constant - constant == -shift

    print(f'Baseline residual: {baseline_residual}')
    print(f'Residual after adding 10^60 target units with the constant held fixed: {fixed_residual}')
    print(f'Residual after refitting the constant: {refitted_residual}')
    print(f'Constant-term change required by the refit: {refitted_constant - constant}')


if __name__ == '__main__':
    main()
