from collections import defaultdict


def make_case(marker_count, same_cell):
    if same_cell:
        return [(1, 1)] * marker_count + [(0, 0)] * (100 - marker_count)
    return ([(1, 0)] * marker_count + [(0, 1)] * marker_count
            + [(0, 0)] * (100 - 2 * marker_count))


rows = []
for marker_count in (20, 40):
    for same_cell in (False, True):
        cells = make_case(marker_count, same_cell)
        bulk = tuple(map(sum, zip(*cells)))
        overlap = sum(a * b for a, b in cells)
        assert len(cells) == 100
        assert bulk == (marker_count, marker_count)
        assert overlap == (marker_count if same_cell else 0)
        proxy_truth = int(marker_count == 40)
        bulk_prediction = int(bulk[1] >= 30)
        rows.append((bulk, proxy_truth, bulk_prediction, int(same_cell), overlap))

n = len(rows)
proxy_baseline = sum(proxy == 0 for _, proxy, _, _, _ in rows) / n
proxy_score = sum(pred == proxy for _, proxy, pred, _, _ in rows) / n
architecture_score = sum(pred == truth for _, _, pred, truth, _ in rows) / n
labels_by_bulk = defaultdict(list)
for bulk, _, _, truth, _ in rows:
    labels_by_bulk[bulk].append(truth)
bulk_ceiling = sum(max(labels.count(0), labels.count(1))
                   for labels in labels_by_bulk.values()) / n
cell_score = sum(int(overlap > 0) == truth for _, _, _, truth, overlap in rows) / n

assert (proxy_baseline, proxy_score, architecture_score, bulk_ceiling, cell_score) == (0.5, 1.0, 0.5, 0.5, 1.0)
for bulk, _, _, truth, overlap in rows:
    print(f'Bulk counts {bulk}, same-cell signal {truth}, double-positive cells {overlap}')
print(f'Illustrative proxy baseline: {proxy_baseline:.0%}')
print(f'Bulk predictor on abundance proxy: {proxy_score:.0%}')
print(f'Same predictor on same-cell versus separate-cell signal: {architecture_score:.0%}')
print(f'Best possible architecture accuracy from bulk-count pairs on this panel: {bulk_ceiling:.0%}')
print(f'Cell-resolved architecture accuracy on the same panel: {cell_score:.0%}')
