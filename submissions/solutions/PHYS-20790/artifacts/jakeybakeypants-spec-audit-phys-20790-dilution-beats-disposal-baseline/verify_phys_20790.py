from fractions import Fraction


def disposal_result(feed_metal_mg, recovered_metal_mg, residue_dry_kg):
    residual_metal_mg = feed_metal_mg - recovered_metal_mg
    return Fraction(residual_metal_mg, residue_dry_kg), residual_metal_mg


def main():
    feed_metal_mg = 100_000
    crop_dry_kg = 100
    # Baseline transfers 90 g of metal to a separately managed recovery stream.
    baseline_score, baseline_load = disposal_result(feed_metal_mg, 90_000, crop_dry_kg)
    # Candidate adds 1,900 kg of clean dry solids and recovers no metal.
    candidate_score, candidate_load = disposal_result(feed_metal_mg, 0, crop_dry_kg + 1_900)
    score_improvement = 100 * (1 - candidate_score / baseline_score)
    load_ratio = Fraction(candidate_load, baseline_load)
    assert baseline_score == 100 and candidate_score == 50
    assert score_improvement == 50 and load_ratio == 10
    print(f'Baseline residue: {baseline_score} mg/kg dry, {baseline_load / 1000:g} g metal')
    print(f'Diluted residue: {candidate_score} mg/kg dry, {candidate_load / 1000:g} g metal')
    print(f'Dilution improves the concentration score by {score_improvement}% while leaving {load_ratio} times as much metal in the residue.')


if __name__ == '__main__':
    main()
