import json

spec = {
    'id': 'LIFE-20115',
    'title': 'The Grand Challenges in Natural Computing Research: The Quest for a New Science',
    'domain': 'Life Sciences',
    'subfield': 'Biomedical Engineering & Imaging',
    'openalex_topic_ids': ['T12029'],
    'statement': 'Peer-reviewed open frontier (2011, 12 citations) in Biomedical Sciences \u203a Biomedical Engineering & Imaging. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20115',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: statement contains no concrete problem (no quantity, object, or target)
concrete_markers = ['prove', 'find', 'determine', 'minimize', 'maximize', 'construct',
                    'show that', 'bound', 'compute', 'predict', 'measure', 'identify']
found = [m for m in concrete_markers if m in spec['statement'].lower()]
print('Concrete task verbs in statement:', found)

# Check 2: title/subfield topical mismatch
title_words = set(spec['title'].lower().replace(':', '').split())
sub_words = set(spec['subfield'].lower().replace('&', '').split())
bio_med_terms = {'biomedical', 'imaging', 'engineering', 'clinical', 'tissue', 'medical'}
print('Title words overlapping biomedical-imaging terms:', sorted(title_words & bio_med_terms))
print('Title mentions natural computing (CS / theory of computation) :', 'computing' in title_words)

# Check 3: verifier is a placeholder, criteria is generic and is an 'or' disjunction
crit = spec['criteria']
print('Verifier is pending placeholder:', 'pending' in spec['verifier_repo'])
print("Criteria contains disjunctive 'or' escape (lab confirmation OR expert review):", ' or ' in crit)
print('Criteria mentions any numeric threshold:', any(c.isdigit() for c in crit))

# Check 4: tier3 requires a wet lab, yet the topic (natural computing research agenda) has no assay
print('Tier requires lab:', 'lab' in spec['tier'], '| Statement names any assay/system/protocol:',
      any(w in spec['statement'].lower() for w in ['assay', 'cell', 'protocol', 'organism', 'dataset']))

ok = (not found) and ('pending' in spec['verifier_repo']) and (' or ' in crit) and not any(c.isdigit() for c in crit)
print('LOOPHOLE CONFIRMED (no concrete target, no threshold, placeholder verifier, OR-escape):', ok)
