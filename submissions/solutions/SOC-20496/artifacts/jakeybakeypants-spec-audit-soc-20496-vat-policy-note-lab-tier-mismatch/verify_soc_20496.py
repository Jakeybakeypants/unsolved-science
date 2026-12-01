import math

SPEC = {
    'id': 'SOC-20496',
    'title': 'Policy note: A New Legal Framework Towards a Definitive EU VAT System: Online Hosting Platforms and E-Books Reveal Unsolved Problems on the Horizon',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Finance & Accounting',
    'statement': 'Peer-reviewed open frontier (2018, 6 citations) in Business & Management > Finance & Accounting. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20496',
}

STOP = set('a an the of and or to in for on at by with towards new note policy reveal'.split())


def toks(s):
    out = []
    for w in s.lower().replace('>', ' ').replace(':', ' ').replace(',', ' ').replace('(', ' ').replace(')', ' ').replace('.', ' ').split():
        w = w.strip()
        if w and w not in STOP:
            out.append(w)
    return set(out)


# ---- Check 1: statement is not identifiable w.r.t. the title (no concrete problem) ----
title_topic = toks('EU VAT definitive legal framework online hosting platforms e-books unsolved problems horizon')
stmt = toks(SPEC['statement'])
overlap = sorted(title_topic & stmt)
print('Check1 topic-term overlap between statement and title topic:', overlap, '-> size', len(overlap))
assert len(overlap) == 0
for w in ['vat', 'tax', 'directive', 'e-book', 'ebook', 'place of supply', 'rate']:
    assert w not in SPEC['statement'].lower()
print('Check1: statement names no VAT / tax / e-book / rule / quantity at all')

# ---- Check 2: criteria contain zero quantitative / machine-checkable predicates ----
digits = sum(ch.isdigit() for ch in SPEC['criteria'])
print('Check2 digits in criteria:', digits)
assert digits == 0
for w in ['threshold', 'error', 'metric', 'dataset', 'tolerance', 'p-value', 'score', 'schema']:
    assert w not in SPEC['criteria'].lower()
print('Check2: no threshold / metric / dataset / schema; verifier_repo is a pending stub:', SPEC['verifier_repo'])

# ---- Check 3: tier/domain mismatch: tier3 demands lab confirmation for a legal-fiscal policy note ----
lab_terms = ['assay', 'cell', 'protein', 'reagent', 'sample', 'wet', 'in vitro', 'in vivo', 'spectro', 'sequenc']
title_l = SPEC['title'].lower()
lab_hits = [t for t in lab_terms if t in title_l]
print('Check3 lab-relevant terms in title:', lab_hits, '| tier:', SPEC['tier'], '| domain:', SPEC['domain'])
assert not lab_hits and 'lab' in SPEC['tier'] and 'lab' in SPEC['criteria'].lower()
print('Check3: criteria require "experimental lab confirmation" (the other branch is unspecified "expert review")')


# ---- Check 4: literal grader derived from criteria cannot discriminate contradictory claims ----
def grader_from_criteria(sub):
    stage1 = bool(sub.get('screening', '').strip())   # 'reproducible in-silico / analytical screening' (no definition)
    stage2 = bool(sub.get('review', '').strip())      # 'expert review' (no reviewer, rubric or ground truth)
    return stage1 and stage2


sub_a = {'claim': 'Platform-hosted e-books should be taxed at a 0% VAT rate', 'screening': 'analysis', 'review': 'reviewed'}
sub_b = {'claim': 'Platform-hosted e-books should be taxed at a 100% VAT rate', 'screening': 'analysis', 'review': 'reviewed'}
sub_c = {'claim': 'arbitrary text', 'screening': 'x', 'review': 'y'}
res = [grader_from_criteria(s) for s in (sub_a, sub_b, sub_c)]
print('Check4 grader results for contradictory/arbitrary claims:', res)
assert all(res)

# ---- Check 5: the statement is a generic template, instantiable for any field ----
template = 'Peer-reviewed open frontier ({y}, {c} citations) in {f} > {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
other = template.format(y=2018, c=6, f='Physics', s='Condensed Matter')
stripped_a = SPEC['statement'].replace('Business & Management > Finance & Accounting', 'X')
stripped_b = other.replace('Physics > Condensed Matter', 'X')
print('Check5 statements identical after masking field names:', stripped_a == stripped_b)
assert stripped_a == stripped_b

print('RESULT: spec has 0 topic content, 0 quantitative criteria, a lab-tier requirement for a legal policy note, and accepts contradictory claims.')
