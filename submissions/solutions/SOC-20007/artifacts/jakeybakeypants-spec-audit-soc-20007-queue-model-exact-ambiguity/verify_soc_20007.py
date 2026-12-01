from fractions import Fraction


def mean_queue_wait(arrival_rate, mean_service, service_second_moment):
    utilization = arrival_rate * mean_service
    assert 0 < utilization < 1
    return arrival_rate * service_second_moment / (2 * (1 - utilization))


def main():
    arrival_rate = Fraction(3, 4)
    mean_service = Fraction(1)
    service_rate = 1 / mean_service
    utilization = arrival_rate * mean_service
    deterministic_wait = mean_queue_wait(arrival_rate, mean_service, mean_service ** 2)
    exponential_wait = mean_queue_wait(arrival_rate, mean_service, 2 * mean_service ** 2)
    threshold = Fraction(2)

    assert deterministic_wait == Fraction(3, 2)
    assert exponential_wait == Fraction(3)
    assert exponential_wait == 2 * deterministic_wait
    assert deterministic_wait <= threshold < exponential_wait

    print(f'Shared arrival rate={arrival_rate}, service rate={service_rate}, utilization={utilization}')
    print(f'M/D/1 exact mean queue wait={deterministic_wait}')
    print(f'M/M/1 exact mean queue wait={exponential_wait}')
    print(f'Illustrative bound E[Wq] <= {threshold}: M/D/1={deterministic_wait <= threshold}, M/M/1={exponential_wait <= threshold}')
    print('Exact arithmetic gives opposite verdicts under two queue models the catalog does not distinguish.')


if __name__ == '__main__':
    main()
