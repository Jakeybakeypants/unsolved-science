import json, math, hashlib

spec = {
    'title': 'A 343 Italian cohort of patients analysed with array-comparative genomic hybridization: unsolved problems and genetic counselling difficulties',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20207',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2021, 1 citations) in Biomedical Sciences > Genetics & Genomic Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

print('=== Check 1: statement contains no quantitative target ===')
tokens = [t.strip('(),.') for t in spec['statement'].split()]
nums = [t for t in tokens if any(c.isdigit() for c in t)]
print('numeric tokens in statement:', nums, '(only publication year and citation count)')
assert nums == ['2021', '1']
required = ['metric', 'threshold', 'dataset', 'classification_standard', 'null_model']
present = [k for k in required if k in spec]
print('required formal fields present in spec:', present)
assert present == []
print('PASS: no metric, threshold, dataset, variant-classification standard or null model is specified')

print()
print('=== Check 2: tier/adapter/criteria mismatch ===')
print('verifier_repo =', spec['verifier_repo'])
assert 'pending' in spec['verifier_repo']
assert ' or expert review' in spec['criteria']
print('PASS: verifier is a pending stub; stage 2 is a disjunction (lab confirmation OR expert review), so the')
print('       lab arm of tier3_hybrid_lab is optional, and no wet-lab observable exists for a retrospective aCGH cohort report')

print()
print('=== Check 3: stage 1 (reproducibility) cannot discriminate contradictory claims ===')

def stage1(claim):
    # a degenerate analysis that ignores the claim and any data
    return hashlib.sha256(b'analysis-v1').hexdigest()

claim_a = 'diagnostic yield of aCGH in the cohort is >= 15 percent'
claim_not_a = 'diagnostic yield of aCGH in the cohort is < 15 percent'
res = {}
for name, c in (('A', claim_a), ('notA', claim_not_a)):
    r1, r2 = stage1(c), stage1(c)
    res[name] = (r1 == r2)
    print(name, 'reproducible =', r1 == r2, 'hash =', r1[:16])
assert res['A'] and res['notA']
assert stage1(claim_a) == stage1(claim_not_a)
print('PASS: a constant script passes the reproducibility stage for a claim AND its exact negation;')
print('      the only remaining gate is an unspecified expert review with no rubric')

print()
print('=== Check 4: n=343 gives wide Wilson intervals, and no tolerance is stated ===')

def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

n = 343
for p in (0.10, 0.15, 0.20, 0.25):
    k = round(p * n)
    lo, hi = wilson(k, n)
    print(f'k={k:3d} yield={k/n:.3f} 95% CI=({lo:.3f},{hi:.3f}) halfwidth={(hi-lo)/2*100:.1f} pp')
lo15, hi15 = wilson(round(0.15 * n), n)
assert (hi15 - lo15) / 2 > 0.035
print('PASS: halfwidth > 3.5 pp, so claims within several pp are statistically indistinguishable on n=343')

print()
print('=== Check 5: undefined yield definition (VUS handling) ===')
# Illustrative counts (hypothetical, to show definitional spread; not the paper data)
k_path, k_lp, k_vus = 40, 15, 35
yields = {
    'pathogenic only': k_path / n,
    'P + likely pathogenic': (k_path + k_lp) / n,
    'P + LP + VUS (any abnormal CNV)': (k_path + k_lp + k_vus) / n,
}
for k, v in yields.items():
    print(f'{k:35s} {v:.3f}')
spread = max(yields.values()) - min(yields.values())
print(f'spread from definition alone = {spread*100:.1f} pp')
assert spread > 0.10
print('PASS: the definitional spread exceeds the sampling CI half-width, so without a fixed')
print('      ACMG/ClinGen standard and classification date, two contradictory yields are both defensible')
print()
print('RESULT: LIFE-20207 has no falsifiable, machine-checkable target; its verification can be gamed or is unidentifiable.')
