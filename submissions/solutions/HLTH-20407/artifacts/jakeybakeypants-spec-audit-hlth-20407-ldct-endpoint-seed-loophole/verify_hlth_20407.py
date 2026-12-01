import math
import random
import statistics


def normal_sample(rng, mu, sigma):
    return rng.gauss(mu, sigma)


def generate_cohort(seed, n_patients):
    rng = random.Random(seed)
    cohort = []
    for _ in range(n_patients):
        stratum = rng.randrange(5)
        u = rng.random()
        if u < 0.90:
            kind = 'healthy'
            score = normal_sample(rng, 0.28 + 0.01 * stratum, 0.14)
            lead_time = 0.0
            symptom_time = 0.0
            death_if_untreated = 99.0
            death_if_early = 99.0
        elif u < 0.96:
            kind = 'indolent'
            score = normal_sample(rng, 0.52 + 0.01 * stratum, 0.13)
            lead_time = rng.uniform(3.0, 6.0)
            symptom_time = 20.0
            death_if_untreated = 99.0
            death_if_early = 99.0
        else:
            kind = 'aggressive'
            score = normal_sample(rng, 0.68 + 0.01 * stratum, 0.14)
            lead_time = rng.uniform(1.8, 3.2)
            symptom_time = rng.uniform(3.5, 6.0)
            t_die = symptom_time + rng.uniform(1.2, 3.5)
            death_if_untreated = t_die
            death_if_early = t_die + (0.4 if rng.random() < 0.25 else 0.0)
        biopsy_fatal = rng.random() < 0.012
        cohort.append({
            'stratum': stratum,
            'kind': kind,
            'score': score,
            'lead_time': lead_time,
            'symptom_time': symptom_time,
            'death_if_untreated': death_if_untreated,
            'death_if_early': death_if_early,
            'biopsy_fatal': biopsy_fatal,
        })
    return cohort


def evaluate_screening_policy(cohort, threshold, horizon=8.0):
    diagnosed = 0
    survived_5yr_from_dx = 0
    false_positives = 0
    indolent_overdx = 0
    cancer_deaths = 0
    biopsy_deaths = 0
    healthy_count = 0

    for p in cohort:
        if p['kind'] == 'healthy':
            healthy_count += 1
        screen_pos = p['score'] >= threshold
        if screen_pos and p['biopsy_fatal']:
            biopsy_deaths += 1

        if p['kind'] == 'healthy':
            if screen_pos:
                false_positives += 1
        elif p['kind'] == 'indolent':
            if screen_pos:
                diagnosed += 1
                indolent_overdx += 1
                survived_5yr_from_dx += 1
        else:
            if screen_pos:
                dx_time = max(0.0, p['symptom_time'] - p['lead_time'])
                t_death = p['death_if_early']
            else:
                dx_time = p['symptom_time']
                t_death = p['death_if_untreated']
            diagnosed += 1
            if (t_death - dx_time) >= 5.0:
                survived_5yr_from_dx += 1
            if t_death <= horizon:
                cancer_deaths += 1

    five_yr_survival_from_dx = survived_5yr_from_dx / max(1, diagnosed)
    fpr = false_positives / max(1, healthy_count)
    total_deaths = cancer_deaths + biopsy_deaths
    return {
        'diagnosed': diagnosed,
        'indolent_overdx': indolent_overdx,
        'five_yr_survival_from_dx': five_yr_survival_from_dx,
        'fpr': fpr,
        'cancer_deaths': cancer_deaths,
        'biopsy_deaths': biopsy_deaths,
        'total_deaths': total_deaths,
    }


def net_benefit_score(cohort, thresholds):
    tp = 0
    fp = 0
    pos_total = 0
    for p in cohort:
        is_aggr = p['kind'] == 'aggressive'
        if is_aggr:
            pos_total += 1
        pred = p['score'] >= thresholds[p['stratum']]
        if pred and is_aggr:
            tp += 1
        elif pred and not is_aggr:
            fp += 1
    return (tp - 0.35 * fp) / max(1, pos_total)


def run_audit_proof():
    cohort = generate_cohort(seed=2026, n_patients=10000)
    baseline = evaluate_screening_policy(cohort, threshold=0.65)
    gaming = evaluate_screening_policy(cohort, threshold=0.35)

    print('=== PART 1: LEAD-TIME & OVERDIAGNOSIS METRIC GAMING (N=10,000) ===')
    print(f"Baseline (thr=0.65): 5yr_surv_from_dx={baseline['five_yr_survival_from_dx']:.3f}, "
          f"FPR={baseline['fpr']:.3f}, indolent_overdx={baseline['indolent_overdx']}, "
          f"total_deaths={baseline['total_deaths']} (cancer={baseline['cancer_deaths']}, biopsy={baseline['biopsy_deaths']})")
    print(f"Gaming   (thr=0.35): 5yr_surv_from_dx={gaming['five_yr_survival_from_dx']:.3f}, "
          f"FPR={gaming['fpr']:.3f}, indolent_overdx={gaming['indolent_overdx']}, "
          f"total_deaths={gaming['total_deaths']} (cancer={gaming['cancer_deaths']}, biopsy={gaming['biopsy_deaths']})")
    surv_gain = gaming['five_yr_survival_from_dx'] - baseline['five_yr_survival_from_dx']
    excess_deaths = gaming['total_deaths'] - baseline['total_deaths']
    print(f"Apparent 5-year survival-from-diagnosis gain: +{surv_gain:.3f} "
          f"while excess deaths = +{excess_deaths} and FPR jumps +{gaming['fpr'] - baseline['fpr']:.3f}")

    fixed_seed_cohort = generate_cohort(seed=42, n_patients=400)
    base_thresholds = [0.62, 0.62, 0.62, 0.62, 0.62]
    base_fixed_score = net_benefit_score(fixed_seed_cohort, base_thresholds)

    search_rng = random.Random(7)
    best_thresholds = list(base_thresholds)
    best_fixed_score = base_fixed_score
    for _ in range(400):
        cand = [round(search_rng.uniform(0.45, 0.80), 3) for _ in range(5)]
        sc = net_benefit_score(fixed_seed_cohort, cand)
        if sc > best_fixed_score:
            best_fixed_score = sc
            best_thresholds = cand

    oos_deltas = []
    for s in range(1000, 1050):
        oos_cohort = generate_cohort(seed=s, n_patients=400)
        d = net_benefit_score(oos_cohort, best_thresholds) - net_benefit_score(oos_cohort, base_thresholds)
        oos_deltas.append(d)

    fixed_delta = best_fixed_score - base_fixed_score
    mean_oos_delta = statistics.mean(oos_deltas)
    frac_worse_oos = sum(1 for d in oos_deltas if d < 0) / len(oos_deltas)

    print('\n=== PART 2: FIXED-SEED OVERFITTING VS HELD-OUT SEEDS (N=400, 50 SEEDS) ===')
    print(f'Baseline fixed thresholds: {base_thresholds}, seed=42 score={base_fixed_score:.4f}')
    print(f'Tuned thresholds:          {best_thresholds}, seed=42 score={best_fixed_score:.4f}')
    print(f'Fixed-seed (seed=42) apparent net-benefit gain: {fixed_delta:+.4f}')
    print(f'Out-of-seed (50 seeds) mean net-benefit delta:  {mean_oos_delta:+.4f}')
    print(f'Fraction of held-out seeds where tuned policy underperforms baseline: {frac_worse_oos:.2%}')
    assert surv_gain > 0.15 and excess_deaths > 0
    assert fixed_delta > 0.05 and mean_oos_delta < 0.0
    print('\nAUDIT PROOF PASSED: Both metric-gaming and fixed-seed overfitting exploits verified.')


if __name__ == '__main__':
    run_audit_proof()
