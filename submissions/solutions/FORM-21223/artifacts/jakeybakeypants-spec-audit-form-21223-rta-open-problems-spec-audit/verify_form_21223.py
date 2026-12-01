"""Spec audit repro for FORM-21223: The RTA List of Open Problems."""

from __future__ import annotations

SPEC = {
    "id": "FORM-21223",
    "title": "The RTA List of Open Problems",
    "domain": "Formal Sciences",
    "field": "Computer Science",
    "subfield": "Software Engineering",
    "openalex_topic_ids": ["T10126"],
    "statement": (
        "Peer-reviewed open frontier (2010, 0 citations) in Computer Science > "
        "Software Engineering. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21223",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def make_sk(k: int, base: tuple) -> tuple:
    t = base
    for _ in range(k):
        t = ("s", t)
    return t


def term_size(t: tuple) -> int:
    if len(t) == 1:
        return 1
    return 1 + sum(term_size(c) for c in t[1:])


def term_str(t: tuple) -> str:
    if len(t) == 1:
        return t[0]
    args = ", ".join(term_str(c) for c in t[1:])
    return f"{t[0]}({args})"


def one_step_rewrites(t: tuple, sk0: tuple, sk1: tuple) -> list[tuple]:
    results: list[tuple] = []
    op = t[0]
    if op == "g":
        results.append(t[1])
        results.append(t[2])
    elif op == "f":
        if t[1] == sk0 and t[2] == sk1:
            x = t[3]
            results.append(("f", x, x, x))
    for i in range(1, len(t)):
        for sub in one_step_rewrites(t[i], sk0, sk1):
            results.append(t[:i] + (sub,) + t[i + 1 :])
    return results


def find_cycle_or_verify(
    start: tuple,
    sk0: tuple,
    sk1: tuple,
    term_memo: set[tuple],
    max_visit: int = 5000,
) -> tuple[bool, list[tuple]]:
    if start in term_memo:
        return True, []
    stack: list[tuple[tuple, int, list[tuple]]] = [
        (start, 0, one_step_rewrites(start, sk0, sk1))
    ]
    on_stack: dict[tuple, int] = {start: 0}
    visited_count = 0
    while stack:
        node, idx, children = stack[-1]
        if idx < len(children):
            stack[-1] = (node, idx + 1, children)
            nxt = children[idx]
            if nxt in on_stack:
                pos = on_stack[nxt]
                cycle = [item[0] for item in stack[pos:]] + [nxt]
                return False, cycle
            if nxt not in term_memo:
                visited_count += 1
                if visited_count > max_visit:
                    return False, [item[0] for item in stack]
                on_stack[nxt] = len(stack)
                stack.append((nxt, 0, one_step_rewrites(nxt, sk0, sk1)))
        else:
            stack.pop()
            del on_stack[node]
            term_memo.add(node)
    return True, []


def enumerate_terms(max_size: int) -> dict[int, list[tuple]]:
    by_size: dict[int, list[tuple]] = {sz: [] for sz in range(1, max_size + 1)}
    by_size[1] = [("0",), ("1",)]
    for sz in range(2, max_size + 1):
        terms: list[tuple] = []
        for t1 in by_size[sz - 1]:
            terms.append(("s", t1))
        for sz1 in range(1, sz - 1):
            sz2 = sz - 1 - sz1
            for t1 in by_size[sz1]:
                for t2 in by_size[sz2]:
                    terms.append(("g", t1, t2))
        for sz1 in range(1, sz - 2):
            for sz2 in range(1, sz - 1 - sz1):
                sz3 = sz - 1 - sz1 - sz2
                if sz3 >= 1:
                    for t1 in by_size[sz1]:
                        for t2 in by_size[sz2]:
                            for t3 in by_size[sz3]:
                                terms.append(("f", t1, t2, t3))
        by_size[sz] = terms
    return by_size


def main() -> None:
    print("=== FORM-21223 Specification Audit ===")
    v = SPEC["verification"]
    is_pending = "pending" in v["verifier_repo"]
    has_or_disjunction = " or " in v["criteria"].lower()
    print(f"Title: {SPEC['title']}")
    print(f"Subfield: {SPEC['subfield']} (expected: Term Rewriting / Formal Methods)")
    print(f"Verifier repo: {v['verifier_repo']} (pending={is_pending})")
    print(f"Tier / Adapter: {v['tier']} / {v['adapter']} (OR-criteria={has_or_disjunction})")
    print()

    print("--- Soundness Gap: tier1_formal TRS vs. exact_numeric_verifier ---")
    max_enum_size = 8
    terms_by_size = enumerate_terms(max_enum_size)
    total_enum = sum(len(terms_by_size[sz]) for sz in range(1, max_enum_size + 1))
    print(f"Exhaustive ground term count (size 1..{max_enum_size}): {total_enum}")

    for k in (0, 1, 2):
        sk0 = make_sk(k, ("0",))
        sk1 = make_sk(k, ("1",))
        memo: set[tuple] = set()

        bound = 5 if k == 0 else max_enum_size
        tested = 0
        passed = 0
        for sz in range(1, bound + 1):
            for term in terms_by_size[sz]:
                tested += 1
                ok, _ = find_cycle_or_verify(term, sk0, sk1, memo)
                if ok:
                    passed += 1

        witness = ("f", sk0, sk1, make_sk(k, ("g", ("0",), ("1",))))
        witness_sz = term_size(witness)
        witness_ok, cycle = find_cycle_or_verify(witness, sk0, sk1, set())
        pass_pct = 100.0 * passed / tested
        print(
            f"R_{k}: bounded exact check size <= {bound}: "
            f"{passed}/{tested} ({pass_pct:.2f}%) terminate | "
            f"size-{witness_sz} witness terminates={witness_ok} "
            f"(cycle_steps={len(cycle) - 1})"
        )
        if k <= 1:
            cycle_txt = " -> ".join(term_str(c) for c in cycle)
            print(f"  Loop witness: {cycle_txt}")

    assert is_pending, "Expected pending verifier"
    assert has_or_disjunction, "Expected disjunctive verification criteria"


if __name__ == "__main__":
    main()
