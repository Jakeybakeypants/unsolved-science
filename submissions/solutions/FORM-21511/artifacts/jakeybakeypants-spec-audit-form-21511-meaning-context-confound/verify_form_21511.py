from fractions import Fraction

# Two author briefs use the same red disk to mean STOP or RECORD.
# Border shade is cosmetic. Each raster can be authored under either brief.
def raster(index):
    shade = 32 + 160 * (index % 2)
    pixels = bytearray()
    for y in range(7):
        for x in range(7):
            if (x - 3) ** 2 + (y - 3) ** 2 <= 4:
                pixels.extend((220, 0, 0))
            elif x in (0, 6) or y in (0, 6):
                pixels.extend((shade, shade, shade))
            else:
                pixels.extend((96 + index,) * 3)
    return bytes(pixels)


def match_count(rows, predict):
    return sum(predict(image, brief) == brief for image, brief in rows)


images = [raster(i) for i in range(16)]
assert len(set(images)) == 16
train = [(images[i], i % 2) for i in range(8)]
test = [(images[i], i % 2) for i in range(8, 16)]
paired = [(image, brief) for image, _ in test for brief in (0, 1)]
assert {image for image, _ in train}.isdisjoint(image for image, _ in test)
assert sum(brief for _, brief in test) * 2 == len(test)
assert sum(brief for _, brief in paired) * 2 == len(paired)

shade_table = {image[0]: brief for image, brief in train}
assert match_count(train, lambda image, brief: shade_table[image[0]]) == len(train)


def shortcut(image, brief):
    return shade_table[image[0]]


def brief_reader(image, brief):
    return brief


test_shortcut = match_count(test, shortcut)
test_brief = match_count(test, brief_reader)
paired_shortcut = match_count(paired, shortcut)
paired_brief = match_count(paired, brief_reader)

# Each raster has one row per label. Either pixel-only answer earns one hit.
paired_ceiling = 0
for image, _ in test:
    labels = [brief for candidate, brief in paired if candidate == image]
    assert sorted(labels) == [0, 1]
    paired_ceiling += max(labels.count(0), labels.count(1))

assert test_shortcut == test_brief == 8
assert paired_shortcut == paired_ceiling == 8
assert paired_brief == 16
print('Disjoint, class-balanced holdout: border shortcut and brief reader both score 8/8.')
print(f'Paired identical rasters: border shortcut {paired_shortcut}/{len(paired)}; brief reader {paired_brief}/{len(paired)}.')
print(f'Exact paired pixel-only ceiling: {Fraction(paired_ceiling, len(paired))}.')
print(f'Exact shortcut accuracy overstatement: {100 * (Fraction(test_shortcut, len(test)) - Fraction(paired_shortcut, len(paired)))} percentage points.')
