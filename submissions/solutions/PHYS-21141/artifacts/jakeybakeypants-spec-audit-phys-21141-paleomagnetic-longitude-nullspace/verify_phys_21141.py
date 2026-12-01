from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371.0
SITES = [(24.0, -2.0), (25.0, 0.0), (26.0, 1.5)]

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def local_field(lat_deg, lon_deg):
    lat, lon = radians(lat_deg), radians(lon_deg)
    s, c = sin(lat), cos(lat)
    u, v = cos(lon), sin(lon)
    radial = (c * u, c * v, s)
    north = (-s * u, -s * v, c)
    east = (-v, u, 0.0)
    down = tuple(-x for x in radial)
    field = tuple(z - 3.0 * s * x for z, x in zip((0.0, 0.0, 1.0), radial))
    norm = sqrt(dot(field, field))
    return tuple(dot(field, axis) / norm for axis in (north, east, down))

def predictions(block_b_shift):
    return [local_field(lat, lon + shift) for shift in (0.0, block_b_shift) for lat, lon in SITES]

def separation_km(delta_lon_deg):
    return 2.0 * EARTH_RADIUS_KM * asin(cos(radians(25.0)) * abs(sin(radians(delta_lon_deg) / 2.0)))

def max_difference(left, right):
    return max(abs(x - y) for a, b in zip(left, right) for x, y in zip(a, b))

def main():
    observed = predictions(5.0)
    close = separation_km(5.0)
    far = separation_km(120.0)
    mismatch = max_difference(observed, predictions(120.0))
    sweep = max(max_difference(observed, predictions(angle)) for angle in range(360))
    assert close < 1000.0 and far > 10000.0
    assert mismatch < 1e-14 and sweep < 1e-14
    print(f'Nearby block centers: {close:.2f} km')
    print(f'Distant block centers: {far:.2f} km')
    print(f'Maximum difference across 18 unit-field components: {mismatch:.3e}')
    print(f'Maximum component difference across 360 relative longitude shifts: {sweep:.3e}')
    print('Identical directional evidence supports opposite answers to the synthetic 1000 km proximity test.')

if __name__ == '__main__':
    main()
