import cmath
import math


def measure(pupil):
    sample_count = len(pupil)
    focal_power = []
    for spatial_frequency in range(sample_count):
        field = sum(
            amplitude * cmath.exp(-2j * math.pi * spatial_frequency * position / sample_count)
            for position, amplitude in enumerate(pupil)
        ) / sample_count
        focal_power.append(abs(field) ** 2)
    return math.fsum(focal_power), focal_power[0]


def main():
    wavelength_nm = 550.0
    refractive_index = 1.5
    thickness_step_nm = wavelength_nm / (2 * (refractive_index - 1))
    phase_step = 2 * math.pi * (refractive_index - 1) * thickness_step_nm / wavelength_nm
    amplitude = math.sqrt(0.95)
    sample_count = 128
    flat_window = [amplitude] * sample_count
    stepped_window = [amplitude] * (sample_count // 2) + [amplitude * cmath.exp(1j * phase_step)] * (sample_count // 2)
    flat_total, flat_center = measure(flat_window)
    step_total, step_center = measure(stepped_window)
    throughput_threshold = 0.90
    assert flat_total >= throughput_threshold and step_total >= throughput_threshold
    assert math.isclose(flat_total, step_total, rel_tol=0.0, abs_tol=1e-12)
    assert math.isclose(flat_total, 0.95, rel_tol=0.0, abs_tol=1e-12)
    assert step_center / flat_center < 1e-28
    print(f'Monochromatic scalar diffraction model at {wavelength_nm:g} nm')
    print(f'Half-pupil thickness step: {thickness_step_nm:g} nm')
    print(f'Integrated transmitted power / incident power: flat={flat_total:.6f}, stepped={step_total:.6f}')
    print(f'On-axis focal intensity relative to the flat window: flat=1, stepped={step_center / flat_center:.3e}')
    print(f'Illustrative {throughput_threshold:.0%} throughput screen: both pass')


if __name__ == '__main__':
    main()
