from fractions import Fraction as Q

# Two layers in series: an ice-metal interface and the bulk ice.
# Each has the same elastic traction slope in both candidate models.
SLOPE = Q(10**9)
EFFECTIVE_SLOPE = 1 / (1 / SLOPE + 1 / SLOPE)


def response(area, strengths):
    peak_stress = min(strengths)
    rupture_displacement = peak_stress / EFFECTIVE_SLOPE
    peak_force = area * peak_stress
    work_to_rupture = peak_force * rupture_displacement / 2
    plane = 'ice-metal interface' if strengths[0] < strengths[1] else 'bulk ice'
    # These parameters define the entire trace: linear up to the peak,
    # then zero load following brittle rupture.
    trace = (area * EFFECTIVE_SLOPE, rupture_displacement, peak_force)
    return trace, work_to_rupture, plane


def main():
    adhesive = (Q(50000), Q(500000))
    cohesive = (Q(500000), Q(50000))
    for area in (Q(1, 10000), Q(1, 5000), Q(1, 2500)):
        a, work_a, plane_a = response(area, adhesive)
        b, work_b, plane_b = response(area, cohesive)
        assert a == b and work_a == work_b
        assert plane_a != plane_b
        slope, displacement, peak = a
        print(f'Area {area} m^2: identical exact trace; slope={slope} N/m, rupture={displacement} m, peak={peak} N, work={work_a} J')
    ratio = cohesive[0] / adhesive[0]
    assert ratio == 10
    print(f'Interface strengths: {adhesive[0]} vs {cohesive[0]} Pa; ratio={ratio}')
    print(f'Failure planes: {plane_a} vs {plane_b}')
    print('Peak force divided by area reports 50000 Pa in both cases, underestimating interface strength tenfold in the cohesive case.')


if __name__ == '__main__':
    main()
