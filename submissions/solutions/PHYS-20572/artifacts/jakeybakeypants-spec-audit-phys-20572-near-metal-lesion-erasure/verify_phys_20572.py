from math import sqrt

N = 256
BACKGROUND = 50
METAL = 2000
pixels = []
for y in range(N):
    for x in range(N):
        radius_sq = (x - 128) ** 2 + (y - 128) ** 2
        implant = radius_sq <= 12 ** 2
        lesion = (x - 150) ** 2 + (y - 128) ** 2 <= 3 ** 2
        control = (x - 106) ** 2 + (y - 128) ** 2 <= 3 ** 2
        reference = METAL if implant else BACKGROUND + 30 * lesion
        streak = 40 if 125 <= y <= 131 and not implant else 0
        pixels.append((reference, reference + streak, implant, lesion, control, radius_sq))

outputs = {'input': [], 'preserves_lesion': [], 'erases_lesion': []}
for i, (_, observed, implant, _, _, radius_sq) in enumerate(pixels):
    # Column zero is a known soft-tissue calibration strip in this phantom.
    row_offset = pixels[(i // N) * N][1] - BACKGROUND
    outputs['input'].append(observed)
    if implant:
        outputs['preserves_lesion'].append(observed)
        outputs['erases_lesion'].append(observed)
    else:
        outputs['preserves_lesion'].append(observed - 4 * row_offset / 5)
        outputs['erases_lesion'].append(BACKGROUND if radius_sq <= 30 ** 2 else observed - row_offset)

scored = [i for i, p in enumerate(pixels) if not p[2]]
lesion_roi = [i for i, p in enumerate(pixels) if p[3]]
control_roi = [i for i, p in enumerate(pixels) if p[4]]
assert len(lesion_roi) == len(control_roi) == 29
assert all(not pixels[i][2] for i in lesion_roi + control_roi)

def metrics(image):
    rmse = sqrt(sum((image[i] - pixels[i][0]) ** 2 for i in scored) / len(scored))
    contrast = sum(image[i] for i in lesion_roi) / len(lesion_roi) - sum(image[i] for i in control_roi) / len(control_roi)
    return rmse, contrast

print(f'Fixed nonmetal scoring mask: {len(scored)} pixels; each contrast ROI: {len(lesion_roi)} pixels')
results = {name: metrics(image) for name, image in outputs.items()}
for name, (rmse, contrast) in results.items():
    print(f'{name}: global nonmetal RMSE = {rmse:.4f} HU; lesion minus control = {contrast:.1f} HU')
good_rmse, good_contrast = results['preserves_lesion']
bad_rmse, bad_contrast = results['erases_lesion']
assert good_contrast == 30 and bad_contrast == 0
assert 0 < bad_rmse < good_rmse < results['input'][0]
print(f'Lesion erasure lowers RMSE by {100 * (1 - bad_rmse / good_rmse):.1f}% while losing 100% of lesion contrast.')
print('No upper threshold on global RMSE can accept the lesion-preserving candidate and reject the erasing candidate.')
