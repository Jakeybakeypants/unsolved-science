import json

SPEC = {
    'title': 'Renal interoception: form, function, and open questions',
    'subfield': 'Cardiology & Cardiovascular Medicine',
    'field': 'Medicine & Clinical Sciences',
    'year': 2025,
    'cites': 1,
    'statement': 'Peer-reviewed open frontier (2025, 1 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20668',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute': 'contributor_local',
    'doi': '10.1016/j.conb.2025.103067',
}


def gen_statement(year, cites, field, subfield):
    # Catalog template. NOTE: the title is not an input.
    return ('Peer-reviewed open frontier (%d, %d citations) in %s > %s. '
            'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
            % (year, cites, field, subfield))


def main():
    s = SPEC
    results = {}

    # A. Statement carries zero problem-specific information.
    regen = gen_statement(s['year'], s['cites'], s['field'], s['subfield'])
    results['A_statement_is_pure_template_without_title'] = (regen == s['statement'])
    topic_words = ['renal', 'kidney', 'interocept', 'afferent', 'nephr', 'vagal', 'sensory']
    hits = [w for w in topic_words if w in s['statement'].lower()]
    results['A_topic_words_in_statement'] = len(hits)
    print('A. statement regenerated from (year, cites, field, subfield) only:', regen == s['statement'])
    print('   topic words present in statement:', len(hits), '/', len(topic_words))

    # B. Criteria contain no quantitative/identifiable acceptance condition.
    crit = s['criteria'].lower()
    n_digits = sum(ch.isdigit() for ch in crit)
    metric_words = ['threshold', 'p-value', 'error', 'accuracy', 'tolerance', 'metric', 'endpoint',
                    'sample size', 'effect size', 'auc', 'dataset', 'hypothesis', 'kidney', 'renal']
    mhits = [w for w in metric_words if w in crit]
    results['B_digits_in_criteria'] = n_digits
    results['B_metric_words_in_criteria'] = len(mhits)
    print('B. digits in criteria:', n_digits, '| metric/endpoint/topic words:', len(mhits))

    # C. Domain mismatch: DOI suffix 'conb' = Current Opinion in Neurobiology;
    #    title is about kidney-brain sensing; subfield is Cardiology.
    journal_is_neurobiology = 'conb' in s['doi'].lower()
    cardio_in_title = any(w in s['title'].lower() for w in ['cardi', 'heart', 'vascular'])
    results['C_source_journal_neurobiology_but_subfield_cardiology'] = journal_is_neurobiology and not cardio_in_title
    print('C. DOI journal code conb (Curr Opin Neurobiol):', journal_is_neurobiology,
          '| cardio term in title:', cardio_in_title, '| subfield =', s['subfield'])

    # D. Tier / adapter / runtime mismatch.
    stages_required = ('in-silico' in crit) and ('lab confirmation' in crit)
    stage2_is_or = 'lab confirmation or expert review' in crit
    verifier_pending = 'pending' in s['verifier_repo']
    local_cannot_do_lab = (s['compute'] == 'contributor_local')
    results['D_mismatch'] = stages_required and stage2_is_or and verifier_pending and local_cannot_do_lab
    print('D. two stages promised:', stages_required, '| stage 2 satisfiable by mere expert review (OR):', stage2_is_or,
          '| verifier repo is pending stub:', verifier_pending, '| wet-lab stage on contributor_local:', local_cannot_do_lab)

    # E. Best-possible machine predicate derivable from the criteria text: stage1 non-empty AND stage2 non-empty.
    def derived_accept(sub):
        return bool(str(sub.get('in_silico', '')).strip()) and bool(str(sub.get('review_or_lab', '')).strip())

    vacuous = {'in_silico': 'x', 'review_or_lab': 'reviewed'}
    # Two mutually incompatible targets (an anatomical mapping claim vs. a hemodynamic/hypertension claim)
    claim_a = {'in_silico': 'Renal afferent fibres project to nucleus tractus solitarius; no effect on BP',
               'review_or_lab': 'reviewer ok'}
    claim_b = {'in_silico': 'Renal interoception is irrelevant; kidney sensory input has zero projection',
               'review_or_lab': 'reviewer ok'}
    acc = [derived_accept(vacuous), derived_accept(claim_a), derived_accept(claim_b)]
    results['E_vacuous_and_contradictory_all_accepted'] = all(acc)
    print('E. acceptance of vacuous / claim A / contradictory claim B:', acc)

    ok = (results['A_statement_is_pure_template_without_title']
          and results['A_topic_words_in_statement'] == 0
          and results['B_digits_in_criteria'] == 0
          and results['B_metric_words_in_criteria'] == 0
          and results['C_source_journal_neurobiology_but_subfield_cardiology']
          and results['D_mismatch']
          and results['E_vacuous_and_contradictory_all_accepted'])
    print(json.dumps(results, sort_keys=True))
    print('LOOPHOLE CONFIRMED' if ok else 'not confirmed')
    assert ok


main()
