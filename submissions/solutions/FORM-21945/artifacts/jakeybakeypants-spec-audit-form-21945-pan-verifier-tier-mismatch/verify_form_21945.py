from fractions import Fraction
import itertools
import json


SPEC = {
    "id": "FORM-21945",
    "title": "Open Questions in Path Aware Networking",
    "domain": "Formal Sciences",
    "field": "Computer Science",
    "subfield": "Systems & Networking",
    "statement": (
        "Peer-reviewed open frontier (2017, 0 citations) in Computer Science "
        "Systems & Networking. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21945",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    ver = spec["verification"]
    template_markers = [
        "Peer-reviewed open frontier",
        "Ready for anti-loophole formalization",
    ]
    is_template = all(m in stmt for m in template_markers)
    is_pending_verifier = "pending" in ver["verifier_repo"]
    math_tokens = ["=", "<", ">", "forall", "exists", "sum", "graph", "G ="]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt)
    tier_adapter_conflict = (
        ver["tier"] == "tier1_formal"
        and "Lean 4 / Coq" in ver["criteria"]
        and ver["adapter"] == "exact_numeric_verifier"
    )
    return {
        "statement_chars": len(stmt),
        "is_generic_template": is_template,
        "is_pending_verifier": is_pending_verifier,
        "math_token_hits": math_token_hits,
        "tier_adapter_conflict": tier_adapter_conflict,
    }


def verify_braess_pan_conflation() -> dict:
    # Exact affine link latencies on 4-node diamond (S, A, B, T)
    # Pre-PAN paths: P1 = (S->A->T) latency x_1 + 1, P2 = (S->B->T) latency 1 + x_2
    x1_pre = Fraction(1, 2)
    eq_latency_pre = x1_pre + 1

    # Post-PAN: shortcut (A->B) with cost 0 exposed; P3 = (S->A->B->T)
    # Unique Wardrop equilibrium shifts all unit demand to P3: x1=0, x2=0, x3=1
    x_post = (Fraction(0, 1), Fraction(0, 1), Fraction(1, 1))
    flow_sa = x_post[0] + x_post[2]
    flow_bt = x_post[1] + x_post[2]
    lat_p1_post = flow_sa + 1
    lat_p2_post = 1 + flow_bt
    lat_p3_post = flow_sa + 0 + flow_bt
    assert lat_p3_post <= lat_p1_post and lat_p3_post <= lat_p2_post

    # Naive single-packet (zero-load) shortest-path check on the same topology
    single_flow_pre = Fraction(0, 1) + Fraction(1, 1)
    single_flow_post = Fraction(0, 1) + Fraction(0, 1) + Fraction(0, 1)

    degradation_ratio = lat_p3_post / eq_latency_pre
    return {
        "single_flow_pre": str(single_flow_pre),
        "single_flow_post": str(single_flow_post),
        "eq_latency_pre": str(eq_latency_pre),
        "eq_latency_post": str(lat_p3_post),
        "eq_degradation_ratio": str(degradation_ratio),
        "eq_degradation_pct": float((degradation_ratio - 1) * 100),
    }


def verify_bad_gadget_oscillation() -> dict:
    # 3-AS Griffin-Shepherd-Wilfman Bad Gadget to destination 0
    # State s_i in {0: None, 1: Direct (i, 0), 2: Indirect (i, next, 0)}
    def best_response(state: tuple[int, int, int]) -> tuple[int, int, int]:
        s1, s2, s3 = state
        b1 = 2 if s2 == 1 else 1
        b2 = 2 if s3 == 1 else 1
        b3 = 2 if s1 == 1 else 1
        return (b1, b2, b3)

    all_states = list(itertools.product([0, 1, 2], repeat=3))
    equilibria = [s for s in all_states if best_response(s) == s]
    active_states = list(itertools.product([1, 2], repeat=3))

    cur = [2, 1, 1]
    seen = {}
    state_trace = []
    step = 0
    while (tuple(cur), step % 3) not in seen:
        seen[(tuple(cur), step % 3)] = step
        state_trace.append(tuple(cur))
        as_idx = step % 3
        br = best_response(tuple(cur))
        cur[as_idx] = br[as_idx]
        step += 1
    start_idx = seen[(tuple(cur), step % 3)]
    cycle_turns = step - start_idx
    distinct_cycle_states = len(set(state_trace[start_idx:]))

    return {
        "total_states_checked": len(all_states),
        "active_connected_states": len(active_states),
        "stable_equilibria_count": len(equilibria),
        "async_cycle_turns": cycle_turns,
        "distinct_cycle_states": distinct_cycle_states,
    }


def main() -> None:
    spec_audit = audit_spec_completeness(SPEC)
    braess = verify_braess_pan_conflation()
    gadget = verify_bad_gadget_oscillation()

    report = {
        "problem_id": SPEC["id"],
        "spec_audit": spec_audit,
        "mode_a_braess_metric_conflation": braess,
        "mode_b_policy_oscillation": gadget,
        "loophole_confirmed": (
            spec_audit["is_generic_template"]
            and spec_audit["is_pending_verifier"]
            and spec_audit["tier_adapter_conflict"]
            and gadget["stable_equilibria_count"] == 0
            and braess["eq_degradation_pct"] > 0.0
        ),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
