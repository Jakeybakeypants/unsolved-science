from fractions import Fraction as F

# Synthetic models, not estimates of clinical rates.
# Outcome order: neither defect, omphalocele, gastroschisis.
labels = ('neither', 'omphalocele', 'gastroschisis')
latent_risks = ((F(90, 100), F(8, 100), F(2, 100)),
                (F(90, 100), F(2, 100), F(8, 100)))
# Rows index latent susceptibility U; columns index antecedent X.
x_given_u = ((F(3, 4), F(1, 4)), (F(1, 4), F(3, 4)))

# Model A: X is randomized and directly changes subtype risks.
risk_a = ((F(90, 100), F(65, 1000), F(35, 1000)),
          (F(90, 100), F(35, 1000), F(65, 1000)))
joint_a = tuple(tuple(F(1, 2) * p for p in row) for row in risk_a)

# Model B: U influences X and the outcome; X has no causal effect.
joint_b = tuple(tuple(sum(F(1, 2) * x_given_u[u][x] * latent_risks[u][y]
                          for u in range(2))
                      for y in range(3))
                for x in range(2))
base_b = tuple(sum(F(1, 2) * latent_risks[u][y] for u in range(2))
               for y in range(3))
risk_b = (base_b, base_b)

assert sum(map(sum, joint_a)) == sum(map(sum, joint_b)) == 1
max_gap = max(abs(a - b) for row_a, row_b in zip(joint_a, joint_b)
              for a, b in zip(row_a, row_b))
assert max_gap == 0
print('Maximum absolute difference across all six observable joint cells:', max_gap)
print('Observational likelihood ratio A/B for every dataset of independent (X,Y) pairs: 1')
rd_a = tuple(b - a for a, b in zip(*risk_a))
rd_b = tuple(b - a for a, b in zip(*risk_b))
assert rd_a == (0, F(-3, 100), F(3, 100))
assert rd_b == (0, 0, 0)
print('Effects of setting X to 1 instead of 0, in percentage points:')
for label, a, b in zip(labels, rd_a, rd_b):
    print(f'{label}: direct model {float(100 * a):+.1f}; confounded model {float(100 * b):+.1f}')
assert sum(rd_a[1:]) == sum(rd_b[1:]) == 0
print('Pooled effect on either defect: 0 percentage points in both models')
