from fractions import Fraction as F


def channel_yields(capture, formation, survival):
    assert capture > 0 and 0 < formation < 1 and 0 < survival < 1
    residue = capture * formation * survival
    compound_nonresidue = capture * formation * (1 - survival)
    noncompound = capture * (1 - formation)
    assert residue + compound_nonresidue + noncompound == capture
    return residue, compound_nonresidue, noncompound


def inclusive(yields):
    residue, compound_nonresidue, noncompound = yields
    return residue, compound_nonresidue + noncompound


for index, (capture, residue_fraction) in enumerate(
    [(80, F(1, 8)), (120, F(1, 10)), (160, F(1, 16))], start=1
):
    p_a, p_b = F(1, 4), F(3, 4)
    q_a, q_b = residue_fraction / p_a, residue_fraction / p_b
    a = channel_yields(capture, p_a, q_a)
    b = channel_yields(capture, p_b, q_b)
    target = (capture * residue_fraction, capture * (1 - residue_fraction))
    assert inclusive(a) == target == inclusive(b)
    delta = tuple(y - x for x, y in zip(a, b))
    assert delta == (0, F(capture, 2), -F(capture, 2))
    print(f'Energy bin {index}: inclusive cross sections {tuple(map(str, target))}; exact residual 0 for both models')
    print(f'  Formation and survival: A=({p_a}, {q_a}), B=({p_b}, {q_b})')
    print(f'  Compound formation cross sections: A={sum(a[:2])}, B={sum(b[:2])}')
    print(f'  Latent channel difference B minus A: {tuple(map(str, delta))}')

print('The inclusive map has rank 2 on 3 channel yields; its null direction is (0, 1, -1).')
print('For any residue fraction r in (0, 1), every formation probability p in (r, 1) with survival r/p gives the same inclusive yields.')
