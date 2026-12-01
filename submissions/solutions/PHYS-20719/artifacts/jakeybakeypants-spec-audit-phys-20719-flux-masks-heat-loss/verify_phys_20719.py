from fractions import Fraction


def membrane_balance(thermal_conductance):
    vapor_pressure_drop_pa = 4000
    permeance = Fraction(1, 4_000_000)
    interface_temperature_drop_k = 20
    latent_heat_j_per_kg = 2_400_000

    water_flux = permeance * vapor_pressure_drop_pa
    latent_heat_flux = water_flux * latent_heat_j_per_kg
    conductive_heat_flux = thermal_conductance * interface_temperature_drop_k
    total_heat_flux = latent_heat_flux + conductive_heat_flux
    thermal_efficiency = latent_heat_flux / total_heat_flux
    return water_flux, total_heat_flux, thermal_efficiency


def main():
    low_loss = membrane_balance(40)
    high_loss = membrane_balance(400)
    target_flux = Fraction(1, 1000)
    illustrative_efficiency_threshold = Fraction(1, 2)
    assert low_loss[0] == high_loss[0] == target_flux
    assert low_loss[1] == 3200
    assert high_loss[1] == 10400
    assert low_loss[2] == Fraction(3, 4)
    assert high_loss[2] == Fraction(3, 13)
    assert low_loss[2] > illustrative_efficiency_threshold > high_loss[2]

    print(f'Both models exactly match the water flux: {target_flux} kg/(m^2 s)')
    print(f'Total heat flux: {low_loss[1]} versus {high_loss[1]} W/m^2')
    print(f'Thermal efficiency: {low_loss[2]} versus {high_loss[2]}')
    print(f'Heat demand ratio at equal water output: {high_loss[1] / low_loss[1]}')
    print('The models fall on opposite sides of an illustrative efficiency threshold of 1/2.')


if __name__ == '__main__':
    main()
