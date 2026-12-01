HORIZON = 1000
INITIAL_STATE = 0


def transition(state, limit):
    return min(state + 1, limit)


def is_safe(state):
    return state <= HORIZON


def bounded_certificate(limit):
    state = INITIAL_STATE
    rows = [(0, state, is_safe(state))]
    for step in range(1, HORIZON + 1):
        state = transition(state, limit)
        rows.append((step, state, is_safe(state)))
    return rows


def reachable_states(limit):
    seen = set()
    state = INITIAL_STATE
    while state not in seen:
        seen.add(state)
        state = transition(state, limit)
    return seen


def main():
    stable_limit = HORIZON
    delayed_failure_limit = HORIZON + 1
    stable_rows = bounded_certificate(stable_limit)
    delayed_rows = bounded_certificate(delayed_failure_limit)
    assert stable_rows == delayed_rows
    safe_rows = sum(safe for _, _, safe in delayed_rows)
    assert safe_rows == len(delayed_rows) == HORIZON + 1

    stable_unsafe = sorted(state for state in reachable_states(stable_limit) if not is_safe(state))
    delayed_unsafe = sorted(state for state in reachable_states(delayed_failure_limit) if not is_safe(state))
    assert stable_unsafe == []
    assert delayed_unsafe == [HORIZON + 1]
    final_step, final_state, _ = delayed_rows[-1]
    assert transition(final_state, delayed_failure_limit) == delayed_unsafe[0]
    print(f'Identical exact bounded certificate for both systems: {safe_rows}/{len(delayed_rows)} safe observations.')
    print(f'Unsafe reachable states from complete traversal: stable={stable_unsafe}, delayed={delayed_unsafe}.')
    print(f'First unsafe step in the delayed-failure system: {final_step + 1}.')
    print('Result concerns the published criteria and an illustrative safety claim.')


if __name__ == '__main__':
    main()
