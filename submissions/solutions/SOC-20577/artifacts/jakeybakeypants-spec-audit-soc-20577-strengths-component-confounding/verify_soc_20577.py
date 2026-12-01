from statistics import mean


def outcome(baseline, strengths, attention, strengths_effect, attention_effect):
    return baseline + strengths * strengths_effect + attention * attention_effect


def main():
    baselines = [48, 49, 50, 51, 52] * 40
    worlds = [(5, 0), (-5, 10)]
    observed = []
    component_effects = []
    for strengths_effect, attention_effect in worlds:
        waitlist = [outcome(b, 0, 0, strengths_effect, attention_effect) for b in baselines]
        intervention = [outcome(b, 1, 1, strengths_effect, attention_effect) for b in baselines]
        active_control = [outcome(b, 0, 1, strengths_effect, attention_effect) for b in baselines]
        observed.append((waitlist, intervention))
        package_effect = mean(intervention) - mean(waitlist)
        component_effect = mean(intervention) - mean(active_control)
        component_effects.append(component_effect)
        print(f'World {len(observed)}: n={len(baselines)} per arm, waitlist mean={mean(waitlist):.1f}, intervention mean={mean(intervention):.1f}, package effect={package_effect:+.1f}, attention-matched component effect={component_effect:+.1f}')

    assert observed[0] == observed[1]
    assert component_effects == [5, -5]
    print('All 400 observed outcomes across the two study arms are identical between worlds.')
    print(f'The strengths-specific effects differ by {abs(component_effects[0] - component_effects[1]):.1f} points and have opposite signs.')


if __name__ == '__main__':
    main()
