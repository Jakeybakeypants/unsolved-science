#!/usr/bin/env python3
"""Writes the two constructed edge lists into hypergraphs/ (the third, the 23-edge
4-uniform one, is a verbatim download from OEIS A392185; see literature.sources in results.json).

fano_3u_7.txt   the Fano plane as the cyclic difference set {1,2,4} mod 7 (OEIS A392185 example).
aht_5u_51.txt   the Abbott-Hanson construction for n = 5 with the Fano plane as core, as
                described in Aglave, Amarnath, Shannigrahi, Singh (arXiv:1602.00218, sec. 2.2):
                vertices 0..6 core, a_j = 7+j, b_j = 12+j (j = 0..4);
                  (i)   e + {a_j, b_j}            for the 7 core edges e and 5 values of j  (35)
                  (ii)  {a_k} + (B minus {b_k})   for |K| = 1                               (5)
                  (iii) (A minus A_K) + B_K       for |K| = 2                               (10)
                  (iv)  A                                                                   (1)
"""
import itertools, os
here = os.path.dirname(os.path.abspath(__file__))
fano = [sorted({(1 + i) % 7, (2 + i) % 7, (4 + i) % 7}) for i in range(7)]
A = [7 + j for j in range(5)]
B = [12 + j for j in range(5)]
aht = [sorted(e + [A[j], B[j]]) for e in fano for j in range(5)]
aht += [sorted([A[k]] + [B[j] for j in range(5) if j != k]) for k in range(5)]
aht += [sorted([A[j] for j in range(5) if j not in K] + [B[j] for j in K])
        for K in itertools.combinations(range(5), 2)]
aht += [A]
for name, edges in (("fano_3u_7.txt", fano), ("aht_5u_51.txt", aht)):
    with open(os.path.join(here, "hypergraphs", name), "w") as f:
        for e in edges:
            f.write(" ".join(map(str, e)) + "\n")
    print(name, len(edges))
