import itertools


def tm_run(s):
    """One-tape Turing machine style palindrome recognizer; counts head moves exactly."""
    tape = list(s)
    n = len(tape)
    head = 0
    steps = 0
    l, r = 0, n - 1
    while True:
        if l > r:
            return True, steps
        a = tape[l]
        tape[l] = None
        if l == r:
            return True, steps + 1
        while head < r:
            head += 1
            steps += 1
        if tape[r] != a:
            return False, steps
        tape[r] = None
        l += 1
        r -= 1
        while head > l:
            head -= 1
            steps += 1


def ram_run(s):
    """Two-pointer RAM recognizer; counts symbol comparisons."""
    n = len(s)
    cmp = 0
    for i in range(n // 2):
        cmp += 1
        if s[i] != s[n - 1 - i]:
            return False, cmp
    return True, cmp


def mock_exact_numeric_verifier(payload):
    """Literal implementation of the criteria: exact, zero-approximation integer checks.
    Note the spec defines no claim schema, so any exactly true finite check is accepted."""
    for s, expected in payload["checks"]:
        if tm_run(s)[0] != expected:
            return False
    return True


# 1. Finite exhaustive exact check of a palindrome recognizer (N <= 12) passes the criteria.
N = 12
checks = []
for n in range(0, N + 1):
    for tup in itertools.product("01", repeat=n):
        s = "".join(tup)
        checks.append((s, s == s[::-1]))
ok = mock_exact_numeric_verifier({"checks": checks})
print("Finite exhaustive exact check, strings up to length", N, ":", len(checks), "cases, verifier accepts =", ok)
print("  -> accepted with zero approximation, yet this resolves no open problem about palindrome recognition.")

# 2. Same title problem, different cost models give incompatible exact numbers.
print()
print("Model dependence of 'palindrome recognition complexity' (worst-case palindromic input 0^n):")
print("  n     TM1_steps   RAM_cmps   TM1_steps/n^2")
ratios = []
for n in (50, 100, 200, 400, 800):
    s = "0" * n
    _, t = tm_run(s)
    _, c = ram_run(s)
    ratios.append(t / n**2)
    print("  %-5d %-11d %-10d %.4f" % (n, t, c, t / n**2))

quad = abs(ratios[-1] - ratios[-2]) < 0.01 and ratios[-1] > 0.2
print("One-tape cost is quadratic (ratio stable ~0.25):", quad)
print("RAM cost is exactly n//2 (linear). Statement fixes no machine model, so 'O(n)' and 'Theta(n^2)'")
print("claims are both exactly verifiable and mutually contradictory for the same problem title.")

# 3. The self-referential title is trivially satisfiable.
print()
print("Title asks 'Are there open problems related to palindrome recognition?' -> any 'yes' is vacuous; no instance family, bound, or model is specified.")
assert ok and quad
print("PROOF COMPLETE: vacuous finite exact verification accepted; model ambiguity demonstrated.")
