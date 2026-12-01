import itertools
import random

# Literal reading of PHYS-20834 verification.criteria:
# 'reproducible in-silico / analytical screening followed by experimental lab
# confirmation OR expert review.'  => stage1 AND (lab OR expert)
def accepts(stage1, lab, expert):
    return stage1 and (lab or expert)

rows = list(itertools.product([False, True], repeat=3))
accepted = [r for r in rows if accepts(*r)]
no_lab = [r for r in accepted if not r[1]]
print('assignments (stage1, lab, expert) total:', len(rows))
print('accepted:', len(accepted))
print('accepted with NO wet-lab evidence:', len(no_lab), 'of', len(accepted))
print('fraction of accepting paths bypassing the lab tier: %.2f' % (len(no_lab) / len(accepted)))

# Stage 1 has no observable, target, or threshold in the spec, so any
# 'screening' output is indistinguishable from noise. Simulate arbitrary
# claims about alkoxyallene cyclization yields (no ground truth is defined).
random.seed(0)
claims = [random.uniform(-100.0, 200.0) for _ in range(1000)]  # nonsense 'yields' %
# Spec-implied stage-1 check: 'a screening result was reproduced' -> no bound
# on value, so every claim, even physically impossible yields, passes.
spec_pass = sum(1 for c in claims)
physical = sum(1 for c in claims if 0.0 <= c <= 100.0)
print('claims passing spec-implied stage 1:', spec_pass, '/', len(claims))
print('claims physically valid (0-100%% yield): %d' % physical)
print('unphysical claims accepted by spec:', spec_pass - physical)

assert len(no_lab) == 1 and len(accepted) == 3
assert spec_pass - physical > 0
print('PROOF: tier3_hybrid_lab can be satisfied by expert review alone; stage 1 is unconstrained.')
