def add_u8(a, b):
    return (a + b) & 255


def main():
    cases = 0
    modular_passes = 0
    integer_passes = 0
    guarded_cases = 0
    guarded_passes = 0
    first_failure = None
    for a in range(256):
        for b in range(256):
            cases += 1
            total = a + b
            result = add_u8(a, b)
            modular_passes += (result - total) % 256 == 0
            integer_passes += result == total
            if total < 256:
                guarded_cases += 1
                guarded_passes += result == total
            elif first_failure is None:
                first_failure = (a, b, result, total)
    integer_failures = cases - integer_passes
    assert cases == modular_passes == 65536
    assert guarded_passes == guarded_cases == integer_passes == 32896
    assert integer_failures == 32640
    assert first_failure == (1, 255, 0, 256)
    print(f'Exact modular contract: {modular_passes}/{cases} pass')
    print(f'Exact integer contract: {integer_passes}/{cases} pass; {integer_failures} fail')
    print(f'Integer contract with a no-overflow precondition: {guarded_passes}/{guarded_cases} pass; {cases - guarded_cases} input pairs excluded')
    a, b, result, expected = first_failure
    print(f'Counterexample: inputs ({a}, {b}), program returns {result}, integer contract requires {expected}')


if __name__ == '__main__':
    main()
