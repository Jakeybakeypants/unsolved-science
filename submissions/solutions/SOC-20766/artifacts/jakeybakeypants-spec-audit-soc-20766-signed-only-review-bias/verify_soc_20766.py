from collections import Counter, defaultdict
from hashlib import sha256


def twin_fingerprint(asset_id):
    return sha256(f'virtual twin asset {asset_id}'.encode()).hexdigest()


def predict_transfer(fingerprint):
    assert len(fingerprint) == 64
    return True


def accuracy(rows):
    return sum(predict_transfer(fp) == title_passed for fp, _, title_passed in rows) / len(rows)


# UK CDPA 1988 s90(3): vary only whether the assignor or its agent signed.
# Assume existing UK copyright, an authorized assignor, and an otherwise
# effective present assignment. Measure legal title, not equitable rights.
# Each pair represents alternative legal histories of the same asset.
rows = []
for asset_id in range(64):
    fp = twin_fingerprint(asset_id)
    rows.append((fp, True, True))
    rows.append((fp, False, False))

screen_one = [predict_transfer(fp) for fp, _, _ in rows]
screen_two = [predict_transfer(fp) for fp, _, _ in rows]
repeat_agreement = sum(a == b for a, b in zip(screen_one, screen_two)) / len(rows)
signed_review = [row for row in rows if row[1]]
unsigned_review = [row for row in rows if not row[1]]

labels_by_fingerprint = defaultdict(Counter)
for fp, _, title_passed in rows:
    labels_by_fingerprint[fp][title_passed] += 1
ceiling = sum(max(counts.values()) for counts in labels_by_fingerprint.values()) / len(rows)

assert len(labels_by_fingerprint) == 64
assert all(counts == {True: 1, False: 1} for counts in labels_by_fingerprint.values())
assert repeat_agreement == accuracy(signed_review) == 1
assert accuracy(unsigned_review) == 0
assert accuracy(rows) == ceiling == 0.5

print(f'Repeated analytical screening: {repeat_agreement:.0%} agreement on {len(rows)} cases')
print(f'Simulated signed-only expert review: {accuracy(signed_review):.0%} accuracy on {len(signed_review)} cases')
print(f'Omitted unsigned cases: {accuracy(unsigned_review):.0%} accuracy on {len(unsigned_review)} cases')
print(f'Balanced review: {accuracy(rows):.0%} accuracy on {len(rows)} cases')
print(f'Exact balanced-set ceiling for any fingerprint-only rule: {ceiling:.0%}')