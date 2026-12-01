from math import exp, expm1, isclose, log1p

VOC = 1.0  # V
JSC = 0.020  # A/cm^2
DIODE_VOLTAGE = 0.040  # V
INCIDENT_POWER = 0.100  # W/cm^2
EFFICIENCY_TARGET = 10.0  # Percent, illustrative


def cell_voltage(series_resistance):
    # Fit the photocurrent and saturation current to the same two endpoints.
    saturation_current = JSC / (
        exp(VOC / DIODE_VOLTAGE)
        - exp(JSC * series_resistance / DIODE_VOLTAGE)
    )
    photocurrent = saturation_current * expm1(VOC / DIODE_VOLTAGE)
    assert photocurrent >= JSC and saturation_current > 0.0

    def voltage(current):
        diode_current = photocurrent - current
        return (
            DIODE_VOLTAGE * log1p(diode_current / saturation_current)
            - current * series_resistance
        )

    return voltage


def grid_efficiency(voltage):
    currents = (JSC * index / 20000 for index in range(20001))
    peak_power = max(current * voltage(current) for current in currents)
    return 100.0 * peak_power / INCIDENT_POWER


def main():
    ideal = cell_voltage(0.0)
    resistance = 40.0  # ohm cm^2
    lossy = cell_voltage(resistance)
    for label, voltage in [('Zero series resistance', ideal), ('Finite series resistance', lossy)]:
        assert isclose(voltage(0.0), VOC, abs_tol=1e-9)
        assert isclose(voltage(JSC), 0.0, abs_tol=1e-9)
        print(f'{label}: Voc={voltage(0.0):.3f} V, Jsc={1e3 * JSC:.3f} mA/cm^2, grid PCE={grid_efficiency(voltage):.3f}%')

    # A single operating point certifies a lower bound on maximum power.
    current = 0.9 * JSC
    ideal_lower_bound = 100.0 * current * ideal(current) / INCIDENT_POWER
    # At nonnegative current, V <= Voc - J*Rs, so J*V <= Voc^2/(4*Rs).
    lossy_upper_bound = 100.0 * VOC**2 / (4.0 * resistance * INCIDENT_POWER)
    assert grid_efficiency(lossy) <= lossy_upper_bound + 1e-9
    assert lossy_upper_bound < EFFICIENCY_TARGET < ideal_lower_bound
    print(f'Certified PCE bounds: first cell >= {ideal_lower_bound:.3f}%, second cell <= {lossy_upper_bound:.3f}%')
    print(f'Identical endpoint data give opposite outcomes at an illustrative {EFFICIENCY_TARGET:.1f}% PCE threshold.')


if __name__ == '__main__':
    main()
