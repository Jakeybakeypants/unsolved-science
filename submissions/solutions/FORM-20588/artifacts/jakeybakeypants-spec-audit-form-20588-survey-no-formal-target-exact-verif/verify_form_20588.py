from fractions import Fraction

SPEC = {
    "id": "FORM-20588",
    "title": "Computational game content generation and socially responsible design: Current practices, challenges, and open problems",
    "statement": "Peer-reviewed open frontier (2026, 2 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}


def literal_verifier(payload, problem_id):
    """Literal model of the stated criteria: exact (zero-approximation) rational
    identity check. The spec defines no target quantity, so the verifier has
    nothing problem-specific to bind to; problem_id is accepted but unused."""
    lhs = sum(Fraction(x) for x in payload["lhs_terms"])
    rhs = Fraction(payload["rhs"])
    return lhs == rhs


def numeric_tokens(text):
    toks, cur = [], ""
    for ch in text:
        if ch.isdigit():
            cur += ch
        else:
            if cur:
                toks.append(cur)
            cur = ""
    if cur:
        toks.append(cur)
    return toks


def main():
    print("=== 1. Mathematical content of the FORM-20588 statement ===")
    toks = numeric_tokens(SPEC["statement"])
    print("numeric tokens in statement:", toks, "(these are only the year 2026 and the citation count 2)")
    for w in ("theorem", "conjecture", "bound", "prove", "minimize", "maximize", "equation", "constant"):
        assert w not in SPEC["statement"].lower()
    print("no theorem/conjecture/bound/equation/objective appears in statement or title")
    print("title describes a survey of practices and 'socially responsible design' (normative, not exact)")
    print()

    print("=== 2. Literal exact_numeric_verifier accepts content-free payloads ===")
    payload_trivial = {"lhs_terms": ["1/2", "1/3"], "rhs": "5/6"}
    payload_pro = {"claim": "PCG systems are socially responsible", "lhs_terms": ["1"], "rhs": "1"}
    payload_anti = {"claim": "PCG systems are NOT socially responsible", "lhs_terms": ["2"], "rhs": "2"}
    results = {}
    for name, p in (("trivial 1/2+1/3=5/6", payload_trivial),
                    ("pro-claim + 1=1", payload_pro),
                    ("contradictory anti-claim + 2=2", payload_anti)):
        ok = literal_verifier(p, "FORM-20588")
        results[name] = ok
        print(f"{name:35s} -> verified={ok}")
    assert all(results.values())
    print("=> mutually contradictory 'solutions' are both verified: no discrimination")
    print()

    print("=== 3. Same payload verifies for ANY problem id (no problem binding) ===")
    ids = ["FORM-20588", "FORM-00001", "MATH-12345", "PHYS-99999"]
    outs = [literal_verifier(payload_trivial, i) for i in ids]
    for i, o in zip(ids, outs):
        print(i, o)
    assert all(outs)
    print()

    print("=== 4. Tier/domain mismatch summary ===")
    print("tier:", SPEC["tier"], "| adapter:", SPEC["adapter"])
    print("source is a Computers & Graphics survey (doi 10.1016/j.cag.2026.104683); no formal object to prove or compute exactly")
    print("Result: spec is satisfiable by a trivial exact identity; verification is vacuous.")


main()
