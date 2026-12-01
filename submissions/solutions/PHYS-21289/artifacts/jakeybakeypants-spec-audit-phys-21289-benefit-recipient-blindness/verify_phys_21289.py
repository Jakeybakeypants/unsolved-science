def simulate(samples_per_round, recipient):
    stock = 100
    sampled = 0
    transfers = {'designated': 0, 'other': 0}
    public_trace = []
    for _ in range(10):
        stock -= samples_per_round
        sampled += samples_per_round
        transfers[recipient] += samples_per_round
        public_trace.append((stock, sampled, sum(transfers.values())))
        stock = min(100, stock + 2)
    minimum_stock = min(row[0] for row in public_trace)
    total_transferred = sum(transfers.values())
    return public_trace, minimum_stock, total_transferred, transfers['designated']


def main():
    baseline = simulate(1, 'designated')
    designated = simulate(2, 'designated')
    redirected = simulate(2, 'other')
    assert designated[0] == redirected[0]
    for candidate in (designated, redirected):
        assert candidate[1] >= 98
        assert candidate[2] == 2 * baseline[2]
    assert designated[3] == 20 > baseline[3] == 10 > redirected[3] == 0
    print('Illustrative benchmark: maximize total transfers subject to stock staying at or above 98.')
    for name, result in (('baseline', baseline), ('designated', designated), ('redirected', redirected)):
        _, minimum_stock, total_transferred, designated_transfers = result
        share = 100 * designated_transfers / total_transferred
        print(f'{name}: minimum stock={minimum_stock}, total transfers={total_transferred}, designated transfers={designated_transfers}, designated share={share:.0f}%')
    print('Both candidates beat the aggregate baseline by 100% and have identical public traces.')
    print('On transfers to designated recipients, the candidates beat and lose to the baseline, respectively.')


if __name__ == '__main__':
    main()
