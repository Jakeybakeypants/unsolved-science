def multiply(left, right):
    out = {}
    for (i, j), a in left.items():
        for (k, m), b in right.items():
            key = (i + k, j + m)
            out[key] = out.get(key, 0) + a * b
    return {key: value for key, value in out.items() if value != 0}


difference = {(1, 0): 1, (0, 1): -1}
square_difference = {(2, 0): 1, (0, 2): -1}
sum_xy = {(1, 0): 1, (0, 1): 1}
left = multiply(square_difference, difference)
right = multiply(multiply(difference, difference), sum_xy)
keys = left.keys() | right.keys()
residual = max(abs(left.get(key, 0) - right.get(key, 0)) for key in keys)
assert residual == 0
print(f'Exact coefficient residual: {residual}')
print('This factorization proves monotonicity of F(x) = x^2 on the nonnegative real half-line: both factors are nonnegative there.')
x, y = -2, -1
pairing = (x*x - y*y) * (x-y)
assert pairing == (x-y)**2 * (x+y) == -3
print(f'On the full real line, x={x}, y={y} gives monotonicity pairing {pairing} < 0.')
print('Zero approximation error certifies the restricted claim, not the claim on the larger domain.')
