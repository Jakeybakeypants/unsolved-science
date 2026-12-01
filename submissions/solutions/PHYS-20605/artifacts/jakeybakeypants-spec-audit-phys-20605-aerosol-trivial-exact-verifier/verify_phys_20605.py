from fractions import Fraction
import math


def tokenize(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
        elif c in '+-*/()':
            out.append(c)
            i += 1
        elif c.isdigit() or c == '.':
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                j += 1
            out.append(s[i:j])
            i = j
        else:
            raise ValueError('bad char %r' % c)
    return out


class P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        v = self.peek()
        self.i += 1
        return v

    def expr(self):
        v = self.term()
        while self.peek() in ('+', '-'):
            op = self.take()
            r = self.term()
            v = v + r if op == '+' else v - r
        return v

    def term(self):
        v = self.atom()
        while self.peek() in ('*', '/'):
            op = self.take()
            r = self.atom()
            v = v * r if op == '*' else v / r
        return v

    def atom(self):
        t = self.take()
        if t == '(':
            v = self.expr()
            assert self.take() == ')'
            return v
        if t == '-':
            return -self.atom()
        return Fraction(t)


def exact(s):
    p = P(tokenize(s))
    v = p.expr()
    assert p.peek() is None
    return v


def exact_numeric_verifier(problem_id, payload):
    # Faithful model of the catalog criterion: 'exact algebraic/numeric
    # verification with zero approximation'. Nothing in the spec binds the
    # payload to the aerosol source paper, so problem_id is never consulted.
    return exact(payload['lhs']) == exact(payload['rhs'])


print('--- 1. Content-free payload is accepted for PHYS-20605 ---')
trivial = {'lhs': '1/2 + 1/3', 'rhs': '5/6'}
ok = exact_numeric_verifier('PHYS-20605', trivial)
print('payload', trivial, '-> accepted =', ok)
assert ok

print('--- 2. Identical payload accepted for unrelated problem ids ---')
for pid in ['PHYS-20605', 'MATH-00001', 'BIO-12345', 'CS-0001']:
    r = exact_numeric_verifier(pid, trivial)
    print(pid, r)
    assert r

print('--- 3. Aerosol-labelled tautology also passes ---')
claim = {'lhs': '7/3', 'rhs': '14/6', 'note': 'aerosol grand challenge resolved'}
r = exact_numeric_verifier('PHYS-20605', claim)
print(claim, '->', r)
assert r

print('--- 4. Exactness is ill-defined for empirical aerosol physics ---')
# Cunningham slip correction Cc = 1 + Kn*(A + B*exp(-C/Kn)); A,B,C are empirical fits.
sets = {'Davies': (1.257, 0.4, 1.1),
        'Kim2005': (1.165, 0.483, 0.997),
        'AllenRaabe': (1.142, 0.558, 0.999)}
Kn = 1.0
vals = {}
for k, (A, B, C) in sets.items():
    vals[k] = 1 + Kn * (A + B * math.exp(-C / Kn))
    print(k, 'Cc(Kn=1) = %.5f' % vals[k])
spread = (max(vals.values()) - min(vals.values())) / min(vals.values())
print('relative spread between published fits = %.2f%%' % (100 * spread))
assert spread > 0.01
# Each is exactly 'verified' once the submitter rationalises their chosen decimals:
for k, v in vals.items():
    rat = Fraction(repr(round(v, 5)))
    p = {'lhs': str(rat), 'rhs': str(rat)}
    assert exact_numeric_verifier('PHYS-20605', p)
print('All three mutually inconsistent values pass as exact self-equalities.')

print('--- 5. Tier mismatch ---')
print('Criterion demands Lean/Coq proof OR exact numerics, but source is a')
print('2019 review of measurement-driven aerosol challenges (no theorem, no')
print('closed-form target). No verifier-checkable statement exists.')
print('RESULT: verifier accepts vacuous claims; spec has loophole.')
