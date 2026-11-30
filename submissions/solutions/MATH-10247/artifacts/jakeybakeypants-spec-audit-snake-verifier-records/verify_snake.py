#!/usr/bin/env python3
"""Exact verifier for snake-in-the-box and coil-in-the-box certificates (MATH-10247).

A *snake* in the d-dimensional hypercube Q_d is an induced path: a sequence of
distinct vertices v_0..v_L in {0,1}^d such that v_i and v_j are adjacent in Q_d
(differ in exactly one bit) if and only if |i-j| = 1.  Its length is L, the number
of edges (the convention of OEIS A099155).  A *coil* is an induced cycle; its
length is the number of vertices, which equals the number of edges (A000937).

Everything here is integer bit arithmetic: there is no floating point and no
search, so a PASS is a proof that the given sequence is a snake/coil of the
reported length.  Standard library only.

Input: either a transition sequence (one coordinate per edge, starting from
vertex 0) or an explicit vertex list (integers, bit j = coordinate j).

    python3 verify_snake.py --d 4 --kind snake --transitions 0120310
    python3 verify_snake.py --d 13 --kind snake --file q13_2946.txt --alphabet base36
    python3 verify_snake.py --d 3 --kind snake --vertices "0 1 3 7 6"
    python3 verify_snake.py --selftest

Exit status: 0 = valid certificate, 1 = invalid, 2 = usage error.
"""
import argparse
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TABLE_FILE = HERE / "records_table.json"
_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def parse_transitions(text, alphabet="base36"):
    """Transition string -> list of coordinates.

    alphabet 'hex' / 'base36': one character per edge ('a' = 10, ...); white space,
    commas and backslashes are ignored.  alphabet 'ints': white-space or comma
    separated decimal coordinates (needed above 36 dimensions, or for the
    'actions' column of the Caltech census files).
    """
    if alphabet == "ints":
        return [int(tok) for tok in text.replace(",", " ").split()]
    limit = 16 if alphabet == "hex" else 36
    out = []
    for ch in text.lower():
        if ch in " \t\r\n,\\":
            continue
        k = _DIGITS.find(ch)
        if k < 0 or k >= limit:
            raise ValueError(f"character {ch!r} is not a {alphabet} coordinate digit")
        out.append(k)
    return out


def vertices_from_transitions(trans, start=0):
    v = start
    verts = [v]
    for t in trans:
        if t < 0:
            raise ValueError("negative coordinate")
        v ^= 1 << t
        verts.append(v)
    return verts


def verify(d, kind, vertices):
    """Check that `vertices` is a snake (induced path) or coil (induced cycle) in Q_d.

    For a coil the list may either repeat the first vertex at the end or not.
    Returns a dict with 'valid', 'length', 'errors' (first few) and bookkeeping.
    The induced test is exact: for every path vertex and each of its d hypercube
    neighbours, if that neighbour is on the path it must be a path-neighbour.
    """
    errors = []
    if kind not in ("snake", "coil"):
        raise ValueError("kind must be 'snake' or 'coil'")
    if not isinstance(d, int) or d < 1:
        raise ValueError("d must be a positive integer")
    verts = list(vertices)
    if kind == "coil":
        if len(verts) >= 2 and verts[0] == verts[-1]:
            verts = verts[:-1]          # closing vertex written out: drop the repeat
        n = len(verts)
        if n < 4:
            errors.append(f"a coil needs at least 4 vertices, got {n}")
    else:
        n = len(verts)
        if n < 1:
            errors.append("empty vertex list")
    size = 1 << d
    for i, v in enumerate(verts):
        if not isinstance(v, int) or v < 0 or v >= size:
            errors.append(f"vertex #{i} = {v!r} is not a vertex of Q_{d}")
            break
    index = {}
    for i, v in enumerate(verts):
        if v in index:
            errors.append(f"vertex {v} repeats at positions {index[v]} and {i}")
            if len(errors) > 8:
                break
        else:
            index[v] = i
    # consecutive vertices must be adjacent (differ in exactly one bit)
    steps = n if kind == "coil" else n - 1
    for i in range(steps):
        x = verts[i] ^ verts[(i + 1) % n]
        if x == 0 or x & (x - 1):
            errors.append(f"positions {i} and {(i + 1) % n} are not adjacent in Q_{d}")
            if len(errors) > 8:
                break
    # induced: no chord between vertices that are not consecutive on the path/cycle
    chords = 0
    if not errors:
        for i, v in enumerate(verts):
            for b in range(d):
                j = index.get(v ^ (1 << b))
                if j is None or j < i:
                    continue            # each unordered pair is examined once (j > i)
                gap = j - i
                if kind == "coil":
                    gap = min(gap, n - gap)
                if gap != 1:
                    chords += 1
                    if len(errors) < 8:
                        errors.append(f"chord: positions {i} and {j} (vertices {v}, {verts[j]}) are adjacent in Q_{d}")
    used = 0
    for i in range(steps):
        used |= verts[i] ^ verts[(i + 1) % n]
    length = n if kind == "coil" else n - 1
    return {
        "valid": not errors,
        "kind": kind,
        "d": d,
        "length": length if not errors else None,
        "claimed_vertices": n,
        "coordinates_used": bin(used).count("1"),
        "chords": chords,
        "errors": errors,
    }


def verify_bruteforce(d, kind, vertices):
    """Independent O(n^2) check straight from the definition (used by --selftest and
    --bruteforce): every pair of positions is adjacent iff consecutive."""
    verts = list(vertices)
    if kind == "coil" and len(verts) >= 2 and verts[0] == verts[-1]:
        verts = verts[:-1]
    n = len(verts)
    if n == 0 or (kind == "coil" and n < 4):
        return False
    if any((not isinstance(v, int)) or v < 0 or v >> d for v in verts):
        return False
    for i in range(n):
        vi = verts[i]
        for j in range(i + 1, n):
            x = vi ^ verts[j]
            if x == 0:
                return False
            adjacent = (x & (x - 1)) == 0
            gap = j - i
            if kind == "coil":
                gap = min(gap, n - gap)
            if adjacent != (gap == 1):
                return False
    return True


def canonical_transitions(d, vertices):
    """Transition list from a vertex list (path order), relabelled so coordinates are
    numbered in order of first use.  Gives a translation- and permutation-normalised
    form of the same snake (not minimised over reversal)."""
    relabel = {}
    out = []
    for a, b in zip(vertices, vertices[1:]):
        c = (a ^ b).bit_length() - 1
        if c not in relabel:
            relabel[c] = len(relabel)
        out.append(relabel[c])
    return out


def load_table():
    with open(TABLE_FILE) as fh:
        return json.load(fh)


def compare_to_table(d, kind, length, table=None):
    """Classify a verified length against the table of verified published values."""
    table = table or load_table()
    row = table["rows"].get(str(d))
    key = {"snake": "snake", "coil": "coil"}[kind]
    if row is None or row.get(key) is None:
        return {"status": "no_table_entry", "reference": None,
                "note": f"the table has no {kind} entry for d={d}; nothing can be claimed from this verifier alone"}
    ref = row[key]
    exact = bool(row.get(key + "_exact"))
    if length > ref:
        status = "IMPOSSIBLE_exceeds_proven_maximum" if exact else "exceeds_table_candidate_record"
        note = ("exceeds a proven maximum: the certificate or the table is wrong" if exact else
                "longer than the best published length in the table as fetched on "
                + table["fetched_utc"] + "; re-fetch the live table before claiming a record")
    elif length == ref:
        status = "equals_proven_maximum" if exact else "equals_best_known"
        note = "matches the " + ("proven maximum" if exact else "best published lower bound")
    else:
        status = "below_proven_maximum" if exact else "below_best_known"
        note = f"{ref - length} short of the " + ("proven maximum" if exact else "best published lower bound")
    return {"status": status, "reference": ref, "reference_is_exact": exact, "note": note}


def sha256_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def selftest():
    ok = True

    def expect(name, cond):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + name)
        ok = ok and cond

    # positive cases from OEIS A099155 / A000937 examples
    s3 = [0b000, 0b100, 0b101, 0b111, 0b011]
    r = verify(3, "snake", s3)
    expect("A099155 example: 3-snake of length 4", r["valid"] and r["length"] == 4)
    s4 = [int(x, 2) for x in "0000 1000 1010 1110 0110 0111 0101 1101".split()]
    r = verify(4, "snake", s4)
    expect("A099155 example: 4-snake of length 7", r["valid"] and r["length"] == 7)
    c4 = [int(x, 2) for x in "0000 1000 1100 1110 0110 0111 0011 0001 0000".split()]
    r = verify(4, "coil", c4)
    expect("A000937 example: 4-coil of length 8", r["valid"] and r["length"] == 8)
    c6 = [0, 1, 3, 7, 6, 14, 10, 26, 27, 25, 29, 21, 53, 37, 36, 44, 40, 41, 43, 47, 63, 62, 54, 50, 48, 16]
    r = verify(6, "coil", c6)
    expect("A000937 example: 6-coil of length 26", r["valid"] and r["length"] == 26)
    # negative cases
    expect("chord rejected (0,1,3,2 is a 4-cycle, not a snake)", not verify(2, "snake", [0, 1, 3, 2])["valid"])
    expect("chord rejected in Q_3 (0,1,3,7,5: 5 is adjacent to 1)", not verify(3, "snake", [0, 1, 3, 7, 5])["valid"])
    expect("repeated vertex rejected", not verify(3, "snake", [0, 1, 0])["valid"])
    expect("non-edge step rejected", not verify(3, "snake", [0, 3])["valid"])
    expect("vertex outside Q_d rejected", not verify(3, "snake", [0, 8])["valid"])
    expect("open path is not a coil", not verify(4, "coil", s4)["valid"])
    expect("the 4-coil is not a snake when written closed", not verify(4, "snake", c4)["valid"])
    expect("a closed coil minus one vertex is a snake", verify(4, "snake", c4[:-2])["valid"])
    expect("declaring too small a dimension is rejected", not verify(3, "snake", s4)["valid"])
    # fast check agrees with the O(n^2) definition on every vertex sequence of Q_3 up to 5 vertices
    import itertools
    agree = True
    count = 0
    for n in range(1, 6):
        for seq in itertools.product(range(8), repeat=n):
            for kind in ("snake", "coil"):
                count += 1
                if verify(3, kind, list(seq))["valid"] != verify_bruteforce(3, kind, list(seq)):
                    agree = False
    expect(f"fast check == brute-force definition on all {count} sequences over Q_3 with <= 5 vertices", agree)
    # transition parsing
    expect("hex transitions", vertices_from_transitions(parse_transitions("0120 310", "hex")) == [0, 1, 3, 7, 6, 14, 12, 13])
    expect("int transitions", parse_transitions("0 12, 3", "ints") == [0, 12, 3])
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--d", type=int, help="dimension of the hypercube")
    ap.add_argument("--kind", choices=["snake", "coil"], default="snake")
    ap.add_argument("--transitions", help="transition sequence (see --alphabet)")
    ap.add_argument("--vertices", help="vertex list as integers")
    ap.add_argument("--file", help="read the transition sequence (or, with --file-vertices, the vertex list) from a file")
    ap.add_argument("--file-vertices", action="store_true")
    ap.add_argument("--alphabet", choices=["hex", "base36", "ints"], default="base36")
    ap.add_argument("--bruteforce", action="store_true", help="also run the O(n^2) definition check")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    if a.d is None:
        ap.error("--d is required: a certificate without a dimension is not checkable")
    text = None
    if a.file:
        text = pathlib.Path(a.file).read_text()
    try:
        if a.vertices is not None or (a.file and a.file_vertices):
            src = a.vertices if a.vertices is not None else text
            verts = [int(t) for t in src.replace(",", " ").split()]
        elif a.transitions is not None or text is not None:
            verts = vertices_from_transitions(parse_transitions(a.transitions if a.transitions is not None else text, a.alphabet))
        else:
            ap.error("give --transitions, --vertices or --file")
    except ValueError as exc:
        print("INVALID input:", exc)
        return 1
    rep = verify(a.d, a.kind, verts)
    if a.bruteforce:
        rep["bruteforce_agrees"] = verify_bruteforce(a.d, a.kind, verts) == rep["valid"]
    if rep["valid"]:
        rep["table"] = compare_to_table(a.d, a.kind, rep["length"]) if TABLE_FILE.exists() else None
        path = verts[:-1] if (a.kind == "coil" and verts[0] == verts[-1]) else verts
        rep["sha256_vertices"] = sha256_text(" ".join(map(str, path)))
    if a.json:
        print(json.dumps(rep, indent=1))
    else:
        print(f"dimension d        = {a.d}  (coordinates used: {rep['coordinates_used']})")
        print(f"kind               = {a.kind}")
        if rep["valid"]:
            unit = "edges" if a.kind == "snake" else "vertices (= edges)"
            print(f"length             = {rep['length']} {unit}")
            print("chords             = 0 (induced)")
            if rep.get("table"):
                print(f"table              = {rep['table']['status']} (reference {rep['table']['reference']}): {rep['table']['note']}")
            if a.bruteforce:
                print(f"brute-force agrees = {rep['bruteforce_agrees']}")
            print("VALID")
        else:
            for e in rep["errors"]:
                print("error:", e)
            print("INVALID")
    return 0 if rep["valid"] and rep.get("bruteforce_agrees", True) else 1


if __name__ == "__main__":
    sys.exit(main())
