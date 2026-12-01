from math import exp, sqrt

WIDTH = 32
DEPTH = 64
STEP_CM = 0.25
MU_WATER_PER_CM = 0.05


def measure(case):
    absolute_error = 0
    squared_error = 0
    beam_transmission = []
    for y in range(WIDTH):
        for x in range(WIDTH):
            in_field = 14 <= x < 18 and 14 <= y < 18
            water_equivalent_cm = 0.0
            for z in range(DEPTH):
                hu = 0
                if case == 'baseline' and not in_field:
                    hu = 100
                if case == 'candidate' and in_field and 16 <= z < 48:
                    hu = -500
                absolute_error += abs(hu)
                squared_error += hu * hu
                if in_field:
                    water_equivalent_cm += STEP_CM * (1.0 + hu / 1000.0)
            if in_field:
                beam_transmission.append(exp(-MU_WATER_PER_CM * water_equivalent_cm))
    n = WIDTH * WIDTH * DEPTH
    reference = exp(-MU_WATER_PER_CM * DEPTH * STEP_CM)
    relative_error_pct = 100.0 * max(abs(t / reference - 1.0) for t in beam_transmission)
    return absolute_error / n, sqrt(squared_error / n), relative_error_pct


baseline = measure('baseline')
candidate = measure('candidate')
print('Synthetic water phantom; primary-beam attenuation proxy, not clinical dose')
print('Case         MAE (HU)    RMSE (HU)    Max in-field transmission error')
for label, result in [('Baseline', baseline), ('Candidate', candidate)]:
    mae, rmse, transmission_error = result
    print(f'{label:10s} {mae:10.5f} {rmse:12.5f} {transmission_error:25.5f}%')
assert candidate[0] < baseline[0] and candidate[1] < baseline[1]
assert baseline[2] < 1e-9 and candidate[2] > 22.0
print('Ranking reversal: candidate wins both image metrics but loses on the beam-path observable.')
