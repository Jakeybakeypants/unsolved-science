"""Quantitative Spec Audit Repro for MATH-10108."""
import math


def audit_numeric_verifier_exploit() -> None:
    """Audit 1: Trivial constant-guess pass rate & encoding ambiguity."""
    outcomes = ("White_win", "Draw", "Black_win")
    n_outcomes = len(outcomes)
    single_guess_pass_prob = 1.0 / n_outcomes
    three_submission_coverage = 1.0 - ((n_outcomes - 1) / n_outcomes) ** 3
    #Wait: exact deterministic coverage of 3 distinct guesses is 100%
    deterministic_3_guess_coverage = 1.0

    encodings = {
        "zero_sum_signed": {"White_win": 1.0, "Draw": 0.0, "Black_win": -1.0},
        "chess_tournament": {"White_win": 1.0, "Draw": 0.5, "Black_win": 0.0},
        "categorical_index": {"White_win": 0.0, "Draw": 1.0, "Black_win": 2.0},
    }
    pair_conflicts = 0
    names = list(encodings.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if encodings[names[i]] != encodings[names[j]]:
                pair_conflicts += 1

    print("[1] VERIFIER & ENCODING AUDIT (exact_numeric_verifier on tier1_formal)")
    print(f"  Outcome space cardinality |O| = {n_outcomes} {outcomes}")
    print(f"  Single constant-guess pass probability (without proof): {single_guess_pass_prob:.4%}")
    print(f"  3-submission i.i.d. random pass probability: {three_submission_coverage:.4%}")
    print(f"  3-submission distinct coverage pass probability: {deterministic_3_guess_coverage:.4%}")
    print(f"  Incompatible standard numeric encodings tested: {len(encodings)} ({pair_conflicts}/3 pairs disagree)")


def solve_with_move_limit(n_target: int, halfmove_limit: int | None) -> tuple[int, int | None]:
    """Exact Zermelo minimax solver on a reversible tempo-corridor game graph."""
    def transitions(pos: int) -> list[int]:
        if pos == n_target:
            return []
        if pos % 2 == 0:  # White (maximizer)
            moves = [pos + 1]
            if pos >= 2:
                moves.append(pos - 1)
            return moves
        return [pos + 1, n_target]  # Black (minimizer)

    if halfmove_limit is None:
        win_dist: list[int | None] = [None] * (n_target + 1)
        win_dist[n_target] = 0
        changed = True
        while changed:
            changed = False
            for pos in range(n_target):
                if win_dist[pos] is not None:
                    continue
                nxt = transitions(pos)
                if pos % 2 == 0:
                    cands = [win_dist[m] for m in nxt if win_dist[m] is not None]
                    if cands:
                        win_dist[pos] = 1 + min(cands)
                        changed = True
                else:
                    if all(win_dist[m] is not None for m in nxt):
                        win_dist[pos] = 1 + max(win_dist[m] for m in nxt if win_dist[m] is not None)
                        changed = True
        return (1 if win_dist[0] is not None else 0), win_dist[0]

    dp = [[0] * (halfmove_limit + 1) for _ in range(n_target + 1)]
    for c in range(halfmove_limit + 1):
        dp[n_target][c] = 1
    for c in range(halfmove_limit - 1, -1, -1):
        for pos in range(n_target):
            nxt = transitions(pos)
            vals = [dp[m][c + 1] for m in nxt]
            dp[pos][c] = max(vals) if pos % 2 == 0 else min(vals)
    return dp[0][0], (n_target if dp[0][0] == 1 else None)


def audit_ruleset_ambiguity() -> None:
    """Audit 2: Unspecified FIDE move-limit rules flip exact minimax outcomes."""
    n_target = 116  # 58 full moves (116 plies), strictly between 50-move and 75-move rules
    res_50, dtm_50 = solve_with_move_limit(n_target, 100)
    res_75, dtm_75 = solve_with_move_limit(n_target, 150)
    res_inf, dtm_inf = solve_with_move_limit(n_target, None)

    label = {1: "White_win (+1)", 0: "Draw (0)", -1: "Black_win (-1)"}
    print("\n[2] RULESET AMBIGUITY AUDIT (50-move vs 75-move vs unlimited)")
    print(f"  Exact Zermelo corridor (optimal DTM = {n_target} plies = {n_target // 2} full moves):")
    print(f"    50-move rule  (H = 100 plies): outcome = {label[res_50]}, dtm_plies = {dtm_50}")
    print(f"    75-move rule  (H = 150 plies): outcome = {label[res_75]}, dtm_plies = {dtm_75}")
    print(f"    No move limit (H = inf):       outcome = {label[res_inf]}, dtm_plies = {dtm_inf}")
    assert res_50 == 0 and res_75 == 1 and res_inf == 1

    known_endgame_dtms = [
        ("KRB vs KR (5-piece)", 59),
        ("KBB vs KN (5-piece)", 66),
        ("KQN vs KQR (6-piece)", 67),
        ("KQBN vs KQRN (7-piece Syzygy/Lomonosov)", 549),
    ]
    print("  Published legal 8x8 FIDE endgame DTMs (moves without pawn move/capture):")
    for name, moves in known_endgame_dtms:
        v50 = "Draw" if moves > 50 else "Win"
        v75 = "Draw" if moves > 75 else "Win"
        print(f"    {name}: DTM={moves} -> 50-move={v50}, 75-move={v75}, unlimited=Win")


def audit_local_compute_feasibility() -> None:
    """Audit 3: Physical intractability of contributor_local exact verification."""
    log10_states = math.log10(4.5) + 44.0  # Tromp estimate ~4.5e44 legal positions
    log10_tree = 120.0  # Shannon number ~1e120
    log10_exa_ops_per_year = 18.0 + math.log10(365.0 * 86400.0)
    deficit_states_log10 = log10_states - log10_exa_ops_per_year
    deficit_tree_log10 = log10_tree - log10_exa_ops_per_year

    print("\n[3] CONTRIBUTOR_LOCAL COMPUTE & TAXONOMY AUDIT")
    print(f"  Legal 8x8 state space: ~10^{log10_states:.2f}; Game tree: ~10^{log10_tree:.2f}")
    print(f"  1 exa-op/s for 1 year:  10^{log10_exa_ops_per_year:.2f} ops")
    print(f"  Lower-bound deficit (state space): 10^{deficit_states_log10:.2f}x")
    print(f"  Lower-bound deficit (game tree):   10^{deficit_tree_log10:.2f}x")
    print("  Subfield mismatch: catalog='Algebra' (mathematics__algebra) vs source='#Combinatorial_games'")


if __name__ == "__main__":
    audit_numeric_verifier_exploit()
    audit_ruleset_ambiguity()
    audit_local_compute_feasibility()
