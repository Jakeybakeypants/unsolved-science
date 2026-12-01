from fractions import Fraction


def main():
    total_land = 100
    food_demand = 850
    habitat_floor = 25
    scenarios = (
        ('baseline', 70, 10),
        ('conversion', 91, 10),
        ('yield gain', 70, 13),
    )
    results = {}
    for name, cropland, yield_per_hectare in scenarios:
        habitat = total_land - cropland
        food = cropland * yield_per_hectare
        demand_met = Fraction(min(food, food_demand), food_demand)
        results[name] = food, habitat, demand_met
        print(f'{name}: food={food}, habitat={habitat} ha, demand covered={float(demand_met):.2%}, habitat floor passed={habitat >= habitat_floor}')

    base_food, base_habitat, base_coverage = results['baseline']
    converted_food, converted_habitat, converted_coverage = results['conversion']
    improved_food, improved_habitat, improved_coverage = results['yield gain']
    assert converted_food == improved_food > base_food
    assert converted_coverage == improved_coverage == 1 > base_coverage
    assert converted_habitat < habitat_floor <= base_habitat == improved_habitat
    food_gain = Fraction(converted_food - base_food, base_food)
    habitat_loss = Fraction(base_habitat - converted_habitat, base_habitat)
    print(f'Conversion gains {float(food_gain):.0%} in food output and loses {float(habitat_loss):.0%} of baseline habitat.')
    print('Both alternatives beat the illustrative baseline and tie on both food metrics. Only the yield gain meets the illustrative habitat floor.')


if __name__ == '__main__':
    main()
