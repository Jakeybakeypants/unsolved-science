from collections import defaultdict, deque

ALPHABET = '01'
EMPTY = ('empty',)
EPSILON = ('epsilon',)


def dfa_expression(transitions, accepting):
    n = len(transitions)
    paths = []
    for source in range(n):
        row = []
        for target in range(n):
            terms = [EPSILON] if source == target else []
            terms.extend(('literal', symbol) for column, symbol in enumerate(ALPHABET)
                         if transitions[source][column] == target)
            row.append(('union', *terms) if terms else EMPTY)
        paths.append(row)
    for k in range(n):
        loop = ('star', paths[k][k])
        paths = [[('union', paths[i][j],
                   ('concat', paths[i][k], loop, paths[k][j]))
                  for j in range(n)] for i in range(n)]
    return ('union', *(paths[0][j] for j in sorted(accepting)))


def star_depth(expression):
    kind, *children = expression
    if kind in ('empty', 'epsilon', 'literal'):
        return 0
    return (kind == 'star') + max(map(star_depth, children), default=0)


def check_equivalence(expression, transitions, accepting):
    edges = defaultdict(set)
    next_state = 0

    def compile_expression(node):
        nonlocal next_state
        start, end = next_state, next_state + 1
        next_state += 2
        kind, *children = node
        if kind == 'literal':
            edges[start, children[0]].add(end)
        elif kind == 'epsilon':
            edges[start, None].add(end)
        elif kind == 'union':
            for child in children:
                left, right = compile_expression(child)
                edges[start, None].add(left)
                edges[right, None].add(end)
        elif kind == 'concat':
            previous = start
            for child in children:
                left, right = compile_expression(child)
                edges[previous, None].add(left)
                previous = right
            edges[previous, None].add(end)
        elif kind == 'star':
            left, right = compile_expression(children[0])
            edges[start, None].update((end, left))
            edges[right, None].update((end, left))
        else:
            assert kind == 'empty'
        return start, end

    def closure(states):
        reached = set(states)
        pending = list(reached)
        while pending:
            for target in edges.get((pending.pop(), None), ()):
                if target not in reached:
                    reached.add(target)
                    pending.append(target)
        return frozenset(reached)

    start, end = compile_expression(expression)
    initial = (0, closure((start,)))
    pending = deque([initial])
    seen = {initial}
    while pending:
        dfa_state, subset = pending.popleft()
        assert (dfa_state in accepting) == (end in subset), 'Language mismatch'
        for column, symbol in enumerate(ALPHABET):
            targets = {target for state in subset
                       for target in edges.get((state, symbol), ())}
            successor = (transitions[dfa_state][column], closure(targets))
            if successor not in seen:
                seen.add(successor)
                pending.append(successor)
    return len(seen)


def main():
    for n in (2, 3, 4):
        transitions = [tuple((2 * state + bit) % n for bit in (0, 1))
                       for state in range(n)]
        accepting = {0}
        expression = dfa_expression(transitions, accepting)
        depth = star_depth(expression)
        assert depth == n
        checked = check_equivalence(expression, transitions, accepting)
        print(f'DFA states={n}, constructed star depth={depth}, '
              f'reachable product states checked={checked}, acceptance mismatches=0')
    print('For every n-state DFA, the initial path expressions have depth 0. '
          'Each of n elimination rounds adds at most one level, so depth <= n. '
          'The bound depends on the DFA. The measured depths are construction '
          'depths and do not give lower bounds on minimum generalized star height.')


if __name__ == '__main__':
    main()
