def response(theta, p, c):
    intercept, protein, carbohydrate = theta
    return intercept + protein * p + carbohydrate * c


def signature(world, diets):
    return tuple((p, c, *(response(theta, p, c) for theta in world)) for p, c in diets)


def increments(world, start, end):
    return tuple(response(theta, *end) - response(theta, *start) for theta in world)


def det3(rows):
    (a, b, c), (d, e, f), (g, h, i) = rows
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


diets = [(p, 10 - p) for p in range(1, 10)]
design = [(1, p, c) for p, c in diets]
null_vector = (-10, 1, 1)
assert all(sum(x * z for x, z in zip(row, null_vector)) == 0 for row in design)
minor = design[0][0] * design[1][1] - design[0][1] * design[1][0]
assert minor != 0

world_one = ((30, 3, 1), (30, 2, 1))
world_two = ((30, 3, 1), (10, 4, 3))
assert all(value > 0 for world in (world_one, world_two) for theta in world for value in theta)
observed = signature(world_one, diets)
assert observed == signature(world_two, diets)

baseline = (5, 5)
replacement = (6, 4)
addition = (6, 5)
assert increments(world_one, baseline, replacement) == increments(world_two, baseline, replacement) == (2, 1)
addition_one = increments(world_one, baseline, addition)
addition_two = increments(world_two, baseline, addition)
assert addition_one == (3, 2) and addition_two == (3, 4)
assert (addition_one[0] - addition_one[1]) * (addition_two[0] - addition_two[1]) < 0
new_det = det3((design[0], design[1], (1, *addition)))
assert new_det == 1

print('Exact fixed-total observations (protein, carbohydrate, growth A, growth B):', observed)
print('Both worlds: zero residual on all 18 growth observations; design rank 2 of 3.')
print('Replace one carbohydrate unit with protein: A gains 2 and B gains 1 in both worlds.')
print('Add one protein unit at fixed carbohydrate: world 1 gains', addition_one, '; world 2 gains', addition_two)
print('The species ranking reverses despite identical exact observations.')
print('Include the off-line diet (6, 5): a design minor has determinant', new_det, ', giving rank 3 under the linear model.')