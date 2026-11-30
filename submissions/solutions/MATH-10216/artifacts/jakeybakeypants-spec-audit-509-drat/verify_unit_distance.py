#!/usr/bin/env python3
"""Exact unit-distance verifier for planar graphs given as Mathematica-style .vtx files.

Each line of a .vtx file is a point {x, y}; x and y are expressions built from integers,
+ - * /, parentheses and Sqrt[...].  The graph is the unit-distance graph on those points:
u ~ v  iff  |p_u - p_v| = 1 exactly.

How the check is made exact (no floating point decides an edge):

* Every coordinate is parsed into the commutative ring
      R = Q[s_p : p prime] / (s_p^2 - p),
  whose elements are Q-combinations of square-free products prod s_p.  The map
  phi: s_p -> sqrt(p) respects the relations, so it is a ring homomorphism R -> reals.
  The parser only turns a string with real value v into r with phi(r) = v:
    - Sqrt[q] for rational q > 0 becomes (1/d) * prod s_p over the squarefree part of n*d;
    - Sqrt[x] for non-rational x is accepted only if the parser can exhibit a candidate
      root r (from a short list of denestings, here Sqrt[5(7 +- Sqrt[33])/2] =
      (Sqrt[55] +- Sqrt[15])/2), checks r*r - x == 0 in R, and proves phi(r) > 0 with an
      outward-rounded interval enclosure;
    - division is allowed only by a single nonzero monomial q * prod s_p (inverted exactly);
    - anything else raises an error: the file is rejected, never approximated.
* For each pair (u, v), D = (x_u-x_v)^2 + (y_u-y_v)^2 - 1 is computed in R.  If D is the
  zero element of R then phi(D) = 0: the distance is exactly 1 and (u, v) is an edge.
* A pair is a certified non-edge when an outward-rounded interval enclosure of
  (x_u-x_v)^2 + (y_u-y_v)^2 (mpmath.iv, 240-bit) excludes 1.  A pair whose enclosure
  contains 1 but whose D is not zero in R would be reported as UNDECIDED and fails the run.
* Distinct points: every pair's enclosure of the squared distance must exclude 0.

Only the edges matter for soundness of a non-colourability claim (each listed edge is a
genuine unit distance); the non-edge certificate shows the edge list is also complete.

Usage: python3 verify_unit_distance.py <file.vtx> <out.edges> [--ref-edge <dimacs .edge>]
Writes the certified edge list (0-based "u v" lines, sorted) and prints a JSON summary.
"""
import hashlib
import json
import re
import sys
import time
from fractions import Fraction
from itertools import combinations

from mpmath import iv

iv.prec = 240


def factor_squarefree(n):
    """Return (square_part, squarefree_primes) with n = square_part^2 * prod(primes)."""
    sq, primes, p = 1, [], 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        sq *= p ** (e // 2)
        if e % 2:
            primes.append(p)
        p += 1
    if n > 1:
        primes.append(n)
    return sq, tuple(primes)


def mono_mul(m1, m2):
    """prod s_p (m1) * prod s_p (m2) = coef * prod s_p (m1 xor m2)."""
    s1, s2 = set(m1), set(m2)
    coef = 1
    for p in s1 & s2:
        coef *= p
    return coef, tuple(sorted(s1 ^ s2))


class E:
    """Element of R: dict {sorted tuple of primes: Fraction}."""

    __slots__ = ("t",)

    def __init__(self, t=None):
        self.t = {k: v for k, v in (t or {}).items() if v != 0}

    @staticmethod
    def rat(q):
        return E({(): Fraction(q)})

    @staticmethod
    def root(*primes, coef=1):
        return E({tuple(sorted(primes)): Fraction(coef)})

    def __add__(self, o):
        t = dict(self.t)
        for k, v in o.t.items():
            t[k] = t.get(k, 0) + v
        return E(t)

    def __neg__(self):
        return E({k: -v for k, v in self.t.items()})

    def __sub__(self, o):
        return self + (-o)

    def __mul__(self, o):
        t = {}
        for m1, v1 in self.t.items():
            for m2, v2 in o.t.items():
                f, m = mono_mul(m1, m2)
                t[m] = t.get(m, 0) + v1 * v2 * f
        return E(t)

    def is_zero(self):
        return not self.t

    def is_rational(self):
        return all(k == () for k in self.t)

    def inverse_monomial(self):
        if len(self.t) != 1:
            raise ValueError("division by a non-monomial is not supported")
        m, v = next(iter(self.t.items()))
        prod = 1
        for p in m:
            prod *= p
        return E({m: Fraction(1) / (v * prod)})

    def enclose(self):
        """Outward-rounded interval enclosure of phi(self)."""
        s = iv.mpf(0)
        for m, v in self.t.items():
            term = iv.mpf(v.numerator) / v.denominator
            for p in m:
                term *= iv.sqrt(p)
            s += term
        return s


# Denestings offered for Sqrt[non-rational]; each is verified (r*r == x in R, phi(r) > 0)
# at the moment it is used, so a wrong entry can only cause a rejection, never a false edge.
HALF = Fraction(1, 2)
DENEST_CANDIDATES = [
    E.root(5, 11, coef=HALF) + E.root(3, 5, coef=HALF),   # sqrt(5(7+sqrt33)/2)
    E.root(5, 11, coef=HALF) - E.root(3, 5, coef=HALF),   # sqrt(5(7-sqrt33)/2)
]
NESTED_USED = set()


def sqrt_of(x):
    if x.is_rational():
        q = x.t.get((), Fraction(0))
        if q < 0:
            raise ValueError("Sqrt of a negative rational")
        if q == 0:
            return E()
        sq, primes = factor_squarefree(q.numerator * q.denominator)
        return E({primes: Fraction(sq, q.denominator)})
    for r in DENEST_CANDIDATES:
        if (r * r - x).is_zero():
            lo = r.enclose()
            if not lo.a > 0:
                raise ValueError("candidate root not provably positive")
            NESTED_USED.add(str(sorted((k, str(v)) for k, v in x.t.items())) +
                            " -> " + str(sorted((k, str(v)) for k, v in r.t.items())))
            return r
    raise ValueError("unsupported nested radical: " + str(x.t))


TOK = re.compile(r"\s*(?:(\d+)|(Sqrt)|(.))")


def tokenize(s):
    out = []
    for num, sq, ch in TOK.findall(s):
        if num:
            out.append(("num", int(num)))
        elif sq:
            out.append(("sqrt", None))
        elif ch.strip():
            if ch not in "+-*/()[]":
                raise ValueError(f"unexpected character {ch!r}")
            out.append((ch, None))
    return out


class Parser:
    def __init__(self, s):
        self.toks, self.i = tokenize(s), 0

    def peek(self):
        return self.toks[self.i][0] if self.i < len(self.toks) else None

    def eat(self, kind):
        if self.peek() != kind:
            raise ValueError(f"expected {kind}, got {self.peek()}")
        self.i += 1
        return self.toks[self.i - 1][1]

    def parse(self):
        e = self.expr()
        if self.i != len(self.toks):
            raise ValueError("trailing tokens")
        return e

    def expr(self):
        e = self.term()
        while self.peek() in ("+", "-"):
            op = self.peek()
            self.i += 1
            r = self.term()
            e = e + r if op == "+" else e - r
        return e

    def term(self):
        e = self.unary()
        while self.peek() in ("*", "/"):
            op = self.peek()
            self.i += 1
            r = self.unary()
            e = e * r if op == "*" else e * r.inverse_monomial()
        return e

    def unary(self):
        if self.peek() == "-":
            self.i += 1
            return -self.unary()
        if self.peek() == "+":
            self.i += 1
            return self.unary()
        return self.atom()

    def atom(self):
        k = self.peek()
        if k == "num":
            return E.rat(self.eat("num"))
        if k == "(":
            self.i += 1
            e = self.expr()
            self.eat(")")
            return e
        if k == "sqrt":
            self.i += 1
            self.eat("[")
            e = self.expr()
            self.eat("]")
            return sqrt_of(e)
        raise ValueError(f"unexpected token {k}")


def parse_point(line):
    line = line.strip()
    if not (line.startswith("{") and line.endswith("}")):
        raise ValueError(f"bad line {line!r}")
    body = line[1:-1]
    depth, cut = 0, None
    for i, ch in enumerate(body):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch == "," and depth == 0:
            if cut is not None:
                raise ValueError("more than two coordinates")
            cut = i
    return Parser(body[:cut]).parse(), Parser(body[cut + 1:]).parse()


def read_dimacs_edges(path):
    edges = set()
    with open(path) as f:
        for line in f:
            if line.startswith("e "):
                _, u, v = line.split()
                u, v = int(u) - 1, int(v) - 1
                edges.add((min(u, v), max(u, v)))
    return edges


def main():
    args = sys.argv[1:]
    ref = None
    if "--ref-edge" in args:
        j = args.index("--ref-edge")
        ref = args[j + 1]
        del args[j:j + 2]
    vtx, out = args
    raw = open(vtx, "rb").read()
    t0 = time.time()
    lines = [l for l in raw.decode("ascii").splitlines() if l.strip()]
    pts = [parse_point(l) for l in lines]
    t_parse = time.time() - t0
    encl = [(x.enclose(), y.enclose()) for x, y in pts]
    one = iv.mpf(1)
    edges, undecided, coincident, exact_checks = [], [], [], 0
    radicals = set()
    for x, y in pts:
        for e in (x, y):
            for m in e.t:
                radicals.add(m)
    t1 = time.time()
    for u, v in combinations(range(len(pts)), 2):
        dx, dy = encl[u][0] - encl[v][0], encl[u][1] - encl[v][1]
        d2 = dx * dx + dy * dy
        if 0 in d2:
            coincident.append((u, v))
        if 1 not in d2:
            continue
        exact_checks += 1
        ex = pts[u][0] - pts[v][0]
        ey = pts[u][1] - pts[v][1]
        if (ex * ex + ey * ey - E.rat(1)).is_zero():
            edges.append((u, v))
        else:
            undecided.append((u, v))
    t_pairs = time.time() - t1
    text = "".join(f"{u} {v}\n" for u, v in edges)
    with open(out, "w") as f:
        f.write(text)
    deg = [0] * len(pts)
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    res = {
        "vtx_file": vtx.split("/")[-1],
        "vtx_sha256": hashlib.sha256(raw).hexdigest(),
        "vertices": len(pts),
        "pairs_checked": len(pts) * (len(pts) - 1) // 2,
        "edges_exact_unit": len(edges),
        "pairs_needing_exact_check": exact_checks,
        "undecided_pairs": len(undecided),
        "coincident_vertex_pairs": len(coincident),
        "min_degree": min(deg),
        "max_degree": max(deg),
        "square_roots_of_primes_used": sorted({p for m in radicals for p in m}),
        "nested_radicals_used": sorted(NESTED_USED),
        "edges_file": out.split("/")[-1],
        "edges_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "seconds_parse": round(t_parse, 2),
        "seconds_all_pairs": round(t_pairs, 2),
    }
    if ref:
        r = read_dimacs_edges(ref)
        mine = set(edges)
        res["reference_edge_file"] = ref.split("/")[-1]
        res["reference_edges"] = len(r)
        res["reference_edges_match_exactly"] = r == mine
        res["reference_only"] = len(r - mine)
        res["ours_only"] = len(mine - r)
    res["ok"] = not undecided and not coincident
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
