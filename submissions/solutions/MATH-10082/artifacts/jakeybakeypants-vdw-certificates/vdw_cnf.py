#!/usr/bin/env python3
"""CNF encoding of van der Waerden problems.

F(r; k_1..k_r; n) is satisfiable  <=>  there is a colouring of {1..n} with r colours in
which colour j contains no k_j-term arithmetic progression  <=>  w(r; k_1..k_r) > n.
So UNSAT of F(...; n) proves w(r; k_1..k_r) <= n, and a model is a lower-bound certificate.

Encoding
  r = 2 : one Boolean variable x_i per integer i (variable number i);
          x_i false = colour 0, true = colour 1.
          clause (x_a v x_{a+d} v ... )           for every k_0-term AP  (not all colour 0)
          clause (-x_a v -x_{a+d} v ... )         for every k_1-term AP  (not all colour 1)
  r >= 3: variable v(i, j) = (i-1)*r + j + 1 means "integer i may take colour j".
          clause (v(i,0) v ... v v(i,r-1))        for every i            (at least one colour)
          clause (-v(a,j) v -v(a+d,j) v ...)      for every k_j-term AP and colour j
          No at-most-one clauses are needed: any model yields a colouring by picking one
          true colour per integer.  No symmetry breaking is added unless --fix-first is
          given, so the UNSAT proof needs no argument outside the proof checker.
  --palindromic (r = 2 only): identify x_i with x_{n+1-i} (variables 1..ceil(n/2)).
  --fix-first: add the unit clause "integer 1 has colour 0"; sound only when all k_j are
          equal (colours can be permuted); stated in a 'c' comment line in the output.
Usage: vdw_cnf.py r k_1,...,k_r n [--palindromic] [--fix-first] > out.cnf
"""
import sys


def clauses(r, ks, n, palindromic=False, fix_first=False):
    out = []
    if r == 2:
        def var(i):
            return min(i, n + 1 - i) if palindromic else i
        nvars = (n + 1) // 2 if palindromic else n
        seen = set()
        for sign, k in ((1, ks[0]), (-1, ks[1])):
            d = 1
            while (k - 1) * d <= n - 1:
                for a in range(1, n - (k - 1) * d + 1):
                    cl = tuple(sorted({sign * var(a + j * d) for j in range(k)}, key=abs))
                    if palindromic:
                        if cl in seen:
                            continue
                        seen.add(cl)
                    out.append(cl)
                d += 1
        if fix_first:
            out.append((-1,))
    else:
        assert not palindromic
        nvars = n * r

        def v(i, j):
            return (i - 1) * r + j + 1
        for i in range(1, n + 1):
            out.append(tuple(v(i, j) for j in range(r)))
        for j in range(r):
            k = ks[j]
            d = 1
            while (k - 1) * d <= n - 1:
                for a in range(1, n - (k - 1) * d + 1):
                    out.append(tuple(-v(a + t * d, j) for t in range(k)))
                d += 1
        if fix_first:
            out.append((v(1, 0),))
    return nvars, out


def write(r, ks, n, fh, palindromic=False, fix_first=False):
    nvars, cls = clauses(r, ks, n, palindromic, fix_first)
    fh.write("c van der Waerden instance F(%d; %s; %d)%s%s\n" % (
        r, ",".join(map(str, ks)), n, " palindromic" if palindromic else "",
        " with unit clause fixing the colour of 1 (colour symmetry)" if fix_first else ""))
    fh.write("c satisfiable <=> w(%d; %s) > %d\n" % (r, ",".join(map(str, ks)), n))
    fh.write("p cnf %d %d\n" % (nvars, len(cls)))
    for cl in cls:
        fh.write(" ".join(map(str, cl)) + " 0\n")


def model_to_colouring(r, n, true_vars, palindromic=False):
    """true_vars: set of positive literals of a model."""
    if r == 2:
        if palindromic:
            return "".join("1" if min(i, n + 1 - i) in true_vars else "0" for i in range(1, n + 1))
        return "".join("1" if i in true_vars else "0" for i in range(1, n + 1))
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
    s = []
    for i in range(1, n + 1):
        js = [j for j in range(r) if (i - 1) * r + j + 1 in true_vars]
        s.append(alphabet[js[0]])
    return "".join(s)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    if len(args) != 3:
        sys.exit(__doc__)
    r = int(args[0]); ks = [int(x) for x in args[1].split(",")]; n = int(args[2])
    if len(ks) == 1:
        ks = ks * r
    assert len(ks) == r
    write(r, ks, n, sys.stdout, "--palindromic" in flags, "--fix-first" in flags)
