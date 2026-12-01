from math import comb, expm1, log


TOTAL_UNITS = 100
RATE = log(2)


def mean_mass(time):
    return TOTAL_UNITS * -expm1(-RATE * time)


def mass_distribution(packet_size, time):
    packet_count = TOTAL_UNITS // packet_size
    arrival_probability = -expm1(-RATE * time)
    return {
        packet_size * arrivals: comb(packet_count, arrivals)
        * arrival_probability ** arrivals
        * (1 - arrival_probability) ** (packet_count - arrivals)
        for arrivals in range(packet_count + 1)
    }


def summarize(distribution):
    mean = sum(mass * probability for mass, probability in distribution.items())
    variance = sum((mass - mean) ** 2 * probability for mass, probability in distribution.items())
    odd_probability = sum(probability for mass, probability in distribution.items() if mass % 2)
    return mean, variance, odd_probability


def main():
    packet_sizes = (1, 2)
    maximum_mean_error = max(
        abs(summarize(mass_distribution(size, i / 10))[0] - mean_mass(i / 10))
        for size in packet_sizes
        for i in range(101)
    )
    print(f'Maximum absolute deviation from the shared mean across 101 times: {maximum_mean_error:.3e}')
    results = [summarize(mass_distribution(size, 1)) for size in packet_sizes]
    for size, (mean, variance, odd_probability) in zip(packet_sizes, results):
        print(f'Packet size {size}: mean={mean:.6f}, variance={variance:.6f}, P(odd uptake)={odd_probability:.6f}')
    total_variation_lower_bound = abs(results[0][2] - results[1][2])
    print(f'Total variation lower bound from odd uptake: {total_variation_lower_bound:.6f}')
    assert maximum_mean_error < 1e-10
    assert abs(results[0][1] - 25) < 1e-10
    assert abs(results[1][1] - 50) < 1e-10
    assert abs(total_variation_lower_bound - 0.5) < 1e-10


if __name__ == '__main__':
    main()
