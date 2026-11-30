from itertools import product


def main():
    # Encode two findings reported by Yahalomi et al. (2020),
    # doi:10.1073/pnas.1909907117: no mitochondrial genome was
    # detected, but mitochondrion-related organelles were observed.
    genome_detected, related_organelle_detected = 0, 1
    proxy_organelle_detected = genome_detected
    disagreement = abs(proxy_organelle_detected - related_organelle_detected)
    print(f'Genome-only proxy for organelle presence: {proxy_organelle_detected}')
    print(f'Reported organelle presence: {related_organelle_detected}')
    print(f'Binary disagreement: {disagreement} (1 = opposite calls)')
    assert disagreement == 1

    # Logical completions of these two observations only, not
    # biological models or an analysis of the full study evidence.
    compatible = [state for state in product((0, 1), repeat=3)
                  if state[:2] == (genome_detected, related_organelle_detected)]
    functional_values = sorted({state[2] for state in compatible})
    print(f'Oxygen-coupled ATP production values not decided by these two observations alone: {functional_values}')
    assert functional_values == [0, 1]


if __name__ == '__main__':
    main()
