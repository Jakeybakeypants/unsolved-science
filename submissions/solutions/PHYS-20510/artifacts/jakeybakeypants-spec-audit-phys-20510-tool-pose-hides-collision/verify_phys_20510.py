from math import cos, hypot, pi, sin, sqrt

LENGTHS = (1.0, 1.0) + (0.2,) * 6
CENTER = (sqrt(2) / 4, sqrt(2) / 4)
DISK_RADIUS = 0.05
LINK_RADIUS = 0.01
HALF_WIDTH = 0.75


def joints(u, sign):
    bend = sign * (pi / 4) * sin(pi * u) ** 2
    headings = (bend, -bend) + (0.2 * u,) * 6
    return tuple(a - b for a, b in zip(headings, (0.0,) + headings[:-1]))


def forward(q):
    points = [(0.0, 0.0)]
    heading = 0.0
    for length, angle in zip(LENGTHS, q):
        heading += angle
        x, y = points[-1]
        points.append((x + length * cos(heading), y + length * sin(heading)))
    return points, (*points[-1], heading)


def segment_distance(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    cx, cy = CENTER[0] - a[0], CENTER[1] - a[1]
    t = max(0.0, min(1.0, (cx * dx + cy * dy) / (dx * dx + dy * dy)))
    return hypot(cx - t * dx, cy - t * dy)


def clearance(points):
    disk = min(segment_distance(a, b) for a, b in zip(points, points[1:]))
    wall = HALF_WIDTH - max(abs(y) for x, y in points)
    return min(disk - DISK_RADIUS, wall) - LINK_RADIUS


def main():
    worst_pose_delta = 0.0
    minima = {1: float('inf'), -1: float('inf')}
    for i in range(1001):
        u = i / 1000
        upper, upper_pose = forward(joints(u, 1))
        lower, lower_pose = forward(joints(u, -1))
        worst_pose_delta = max(worst_pose_delta, *(abs(a - b) for a, b in zip(upper_pose, lower_pose)))
        minima[1] = min(minima[1], clearance(upper))
        minima[-1] = min(minima[-1], clearance(lower))
    boundary_delta = max(abs(a - b) for u in (0.0, 1.0) for a, b in zip(joints(u, 1), joints(u, -1)))
    # Lower branch: links 1 and 2 stay below y=0. The rest stay right of x=sqrt(2).
    # For either branch, all centerlines have absolute y at most sqrt(2)/2.
    lower_bound = min(CENTER[1] - DISK_RADIUS, sqrt(2) - CENTER[0] - DISK_RADIUS, HALF_WIDTH - sqrt(2) / 2) - LINK_RADIUS
    midpoint_margin = clearance(forward(joints(0.5, 1))[0])
    print(f'Maximum tool pose difference across 1001 samples: {worst_pose_delta:.3e} (m or rad per component)')
    print(f'Maximum start or goal joint difference: {boundary_delta:.3e} rad')
    print(f'Collision-free branch continuous clearance lower bound: {lower_bound:+.6f} m')
    print(f'Colliding branch midpoint clearance: {midpoint_margin:+.6f} m')
    print(f'Sampled minimum clearances: lower={minima[-1]:+.6f} m, upper={minima[1]:+.6f} m')
    assert worst_pose_delta < 1e-12 and boundary_delta < 1e-12
    assert lower_bound > 0.03 and minima[-1] >= lower_bound - 1e-12
    assert abs(midpoint_margin + DISK_RADIUS + LINK_RADIUS) < 1e-12


if __name__ == '__main__':
    main()
