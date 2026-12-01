from math import isclose, log

# Constant heat capacities integrated over a batch, per kg of slag.
# Temperatures are in kelvin; duties are in kJ per kg of slag.
ambient = 293.15
slag_in, slag_out = 873.15, 473.15
slag_capacity = 1.0
return_temp, supply_temp = 423.15, 523.15
required_duty = 400.0
slag_duty = slag_capacity * (slag_in - slag_out)
available_heat = slag_capacity * (slag_in - ambient)


def audit(label, sink_in, sink_out, sink_capacity, serves_process):
    duty = sink_capacity * (sink_out - sink_in)
    hot_approach = slag_in - sink_out
    cold_approach = slag_out - sink_in
    entropy_generated = (
        slag_capacity * log(slag_out / slag_in)
        + sink_capacity * log(sink_out / sink_in)
    )
    assert isclose(duty, slag_duty, abs_tol=1e-10)
    assert min(hot_approach, cold_approach) > 0
    assert entropy_generated > 0
    useful_duty = duty if serves_process else 0.0
    if serves_process:
        assert sink_in == return_temp and sink_out >= supply_temp
    else:
        # Even the warmest point of this coolant is colder than the process return.
        assert sink_out < return_temp
    recovery = duty / available_heat
    service = useful_duty / required_duty
    print(f'{label}: sink heated by {duty:.1f} kJ/kg; gross recovery {recovery:.2%}')
    print(f'  Counterflow end approaches: {hot_approach:.1f}, {cold_approach:.1f} K')
    print(f'  Entropy generated: {entropy_generated:.4f} kJ/(kg K)')
    print(f'  Direct useful duty: {useful_duty:.1f} kJ/kg; required duty met: {service:.0%}')
    return recovery, service


coolant = audit('Ambient coolant loop', ambient, 333.15, 10.0, False)
process = audit('Process heating loop', return_temp, supply_temp, 4.0, True)
assert isclose(coolant[0], process[0], abs_tol=1e-12)
assert coolant[1] == 0.0 and isclose(process[1], 1.0, abs_tol=1e-12)
print('Proof: identical first-law recovery scores, but 0% versus 100% of the specified direct heating duty.')
