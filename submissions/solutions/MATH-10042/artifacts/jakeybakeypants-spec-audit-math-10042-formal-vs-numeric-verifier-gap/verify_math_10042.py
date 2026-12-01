import heapq
import itertools


def reduce_word(word):
    stack = []
    for ch in word:
        if stack and stack[-1] == -ch:
            stack.pop()
        else:
            stack.append(ch)
    return tuple(stack)


def mul_words(w1, w2):
    return reduce_word(w1 + w2)


def inv_word(word):
    return tuple(-ch for ch in reversed(word))


def conj_word(word, gen):
    return reduce_word((gen,) + word + (-gen,))


def ac_neighbors(r1, r2):
    yield (inv_word(r1), r2)
    yield (r1, inv_word(r2))
    yield (r2, r1)
    yield (mul_words(r1, r2), r2)
    yield (mul_words(r2, r1), r2)
    yield (r1, mul_words(r2, r1))
    yield (r1, mul_words(r1, r2))
    for gen in (1, -1, 2, -2):
        yield (conj_word(r1, gen), r2)
        yield (r1, conj_word(r2, gen))


def is_standard_trivial(r1, r2):
    return (r1 == (1,) and r2 == (2,)) or (r1 == (2,) and r2 == (1,))


def bounded_ac_search(start, max_states=12000, max_word_len=14):
    start = (reduce_word(start[0]), reduce_word(start[1]))
    visited = {start: 0}
    pq = [(len(start[0]) + len(start[1]), 0, start)]
    while pq and len(visited) < max_states:
        _, depth, state = heapq.heappop(pq)
        r1, r2 = state
        if is_standard_trivial(r1, r2):
            return True, depth, len(visited)
        for nxt in ac_neighbors(r1, r2):
            if len(nxt[0]) > max_word_len or len(nxt[1]) > max_word_len:
                continue
            if nxt not in visited:
                visited[nxt] = depth + 1
                heapq.heappush(pq, (len(nxt[0]) + len(nxt[1]), depth + 1, nxt))
    return False, -1, len(visited)


def perm_mul(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def perm_inv(p):
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return tuple(inv)


def perm_pow(p, exp):
    n = len(p)
    res = tuple(range(n))
    base = perm_inv(p) if exp < 0 else p
    for _ in range(abs(exp)):
        res = perm_mul(res, base)
    return res


def check_ico_relators(r, s):
    n = len(r)
    ident = tuple(range(n))
    rel1 = perm_mul(perm_pow(r, 2), perm_pow(s, -3))
    sr = perm_mul(perm_inv(s), r)
    rel2 = perm_mul(perm_pow(r, 2), perm_pow(sr, -5))
    return rel1 == ident and rel2 == ident


def main():
    ak1 = ((1, 2, 1, -2, -1, -2), (1, -2, -2))
    ak3 = ((1, 2, 1, -2, -1, -2), (1, 1, 1, -2, -2, -2, -2))

    ok1, d1, v1 = bounded_ac_search(ak1, max_states=12000, max_word_len=14)
    ok3, d3, v3 = bounded_ac_search(ak3, max_states=12000, max_word_len=14)
    print("Vector A - Bounded AC search (max_states=12000, max_word_len=14):")
    print(f"  AK(1) total_len=9:  trivialized={ok1}, depth={d1}, visited={v1}")
    print(f"  AK(3) total_len=13: trivialized={ok3}, depth={d3}, visited={v3}")
    assert ok1 and not ok3

    det_ab = 2 * 5 - (-3) * (-3)
    s4_elems = list(itertools.permutations(range(4)))
    s4_homs = sum(
        1 for r in s4_elems for s in s4_elems if check_ico_relators(r, s)
    )
    r_a5 = (0, 3, 4, 1, 2)
    s_a5 = (1, 2, 0, 3, 4)
    a5_valid = check_ico_relators(r_a5, s_a5)
    print("Vector B - Exact algebraic proxy failure on P_ico:")
    print(f"  det(M_ab) = {det_ab} (trivial abelianization H_1 = 0)")
    print(f"  |Hom(P_ico, S_4)| = {s4_homs} (only trivial map to S_4)")
    print(f"  Non-trivial map P_ico -> A_5 exists: {a5_valid}")
    assert det_ab == 1 and s4_homs == 1 and a5_valid

    one_gen_ok = reduce_word((-1,)) == (-1,) and inv_word((-1,)) == (1,)
    print(f"Vector C - Unspecified rank/target: n=1 trivial check={one_gen_ok}")
    print("CONFIRMED: MATH-10042 allows bounded exact_numeric_verifier gaming and omits rank/target bounds.")


if __name__ == "__main__":
    main()
