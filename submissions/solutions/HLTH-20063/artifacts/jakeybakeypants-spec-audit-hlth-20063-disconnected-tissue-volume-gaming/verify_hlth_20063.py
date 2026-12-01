from collections import deque


def slab(start, stop):
    return {(x, y, z) for x in range(start, stop) for y in range(5) for z in range(5)}


def spans_defect(tissue):
    reached = {voxel for voxel in tissue if voxel[0] == 0}
    queue = deque(reached)
    offsets = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    while queue:
        x, y, z = queue.popleft()
        if x == 19:
            return True
        for dx, dy, dz in offsets:
            neighbor = (x + dx, y + dy, z + dz)
            if neighbor in tissue and neighbor not in reached:
                reached.add(neighbor)
                queue.append(neighbor)
    return False


def main():
    defect = slab(0, 20)
    baseline = slab(0, 9)
    disconnected = slab(0, 5) | slab(15, 20)
    connected = {(x, y, z) for x in range(20) for y in range(5) for z in range(2)}
    connected |= {(x, y, 2) for x in range(10) for y in range(5)}
    for name, tissue in (("baseline", baseline), ("disconnected candidate", disconnected), ("connected control", connected)):
        assert tissue <= defect
        print(f"{name}: {len(tissue)} voxels, fill={len(tissue) / len(defect):.1%}, spans={spans_defect(tissue)}")
    assert len(disconnected) == len(connected) == 250
    assert len(baseline) == 225
    assert not spans_defect(baseline)
    assert not spans_defect(disconnected)
    assert spans_defect(connected)
    gain = 100 * (len(disconnected) - len(baseline)) / len(defect)
    print(f"Volume-only benchmark: disconnected candidate beats baseline by {gain:.1f} percentage points and ties the connected control.")
    print("This is a counterexample under a scoring rule permitted by the written criteria.")


if __name__ == "__main__":
    main()
