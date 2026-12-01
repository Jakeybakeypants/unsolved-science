from fractions import Fraction as F


def flux(state):
    h, q = state
    assert h > 0
    return q, q * q / h + h * h / 2


def entropy_pair(state):
    h, q = state
    return q * q / (2 * h) + h * h / 2, q * (q * q / (2 * h * h) + h)


def check(label, left, right):
    speed = F(0)
    rh = tuple(fr - fl - speed * (ur - ul) for fl, fr, ul, ur in zip(flux(left), flux(right), left, right))
    el, gl = entropy_pair(left)
    er, gr = entropy_pair(right)
    production = gr - gl - speed * (er - el)
    print(f'{label}: h_L={left[0]}, h_R={right[0]}, FL={flux(left)}, FR={flux(right)}')
    print(f'  mass residual={rh[0]}, momentum residual={rh[1]}, entropy production={production} (required <= 0)')
    assert rh == (0, 0)
    return production


def main():
    deep = F(8), F(6)
    shallow = F(1), F(6)
    assert check('Stationary expansion jump', deep, shallow) == F(1029, 16)
    assert check('Reversed jump (control)', shallow, deep) == -F(1029, 16)
    print('Both jumps conserve mass and momentum exactly; the expansion jump violates the energy inequality.')


if __name__ == '__main__':
    main()
