def digits_neg(n, b):
    ds = []
    while n != 0:
        r = n % b
        ds.append(r)
        n = (n - r) // (-b)
    return ds or [0]

def digits_pos(n, b):
    ds = []
    while n:
        ds.append(n % b)
        n //= b
    return ds or [0]

def happy(n, b, f):
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n)
        n = sum(d * d for d in f(n, b))
    return n == 1

N = 3000
print('FORM-21048 spec audit: negative-base happy numbers, no concrete target stated')
any_diff = False
for b in range(3, 11):
    pos = [n for n in range(1, N + 1) if happy(n, b, digits_pos)]
    neg = [n for n in range(1, N + 1) if happy(n, b, digits_neg)]
    negdom = [n for n in range(-N, 0) if happy(n, b, digits_neg)]
    first = next((n for n in range(1, N + 1)
                  if happy(n, b, digits_pos) != happy(n, b, digits_neg)), None)
    if first is not None:
        any_diff = True
    print('base', b, 'vs -%d: happy count 1..%d: pos=%d neg=%d | first disagreement n=%s | happy among negative n in base -%d: %d'
          % (b, N, len(pos), len(neg), first, b, len(negdom)))
print('Positive and negative base disagree for some base:', any_diff)
# A finite exact check of a universal claim 'happy set(-b) == happy set(b)' passes for small N
# only if N is below the first disagreement; show the bound sensitivity.
b = 10
first = next((n for n in range(1, 100000)
              if happy(n, b, digits_pos) != happy(n, b, digits_neg)), None)
print('Base 10: claim happy(-10)==happy(10) verified exactly for all n <', first,
      'and fails at n =', first)
print('Conclusion: criteria accept any exact finite check; the statement names no definition (digit set, negative n, density vs finiteness) or target.')
