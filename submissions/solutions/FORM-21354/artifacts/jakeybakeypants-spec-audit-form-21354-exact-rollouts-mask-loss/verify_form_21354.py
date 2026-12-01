from fractions import Fraction


def main():
    # Each tuple lists terminal scores after the opponent's legal replies.
    # The opponent chooses one reply. A draw scores one half.
    replies = {
        'risky': (Fraction(1),) * 15 + (Fraction(0),),
        'safe': (Fraction(1, 2),) * 16,
    }
    uniform_value = {
        move: sum(scores, Fraction(0)) / len(scores)
        for move, scores in replies.items()
    }
    minimax_value = {move: min(scores) for move, scores in replies.items()}
    rollout_move = max(replies, key=uniform_value.__getitem__)
    minimax_move = max(replies, key=minimax_value.__getitem__)
    regret = minimax_value[minimax_move] - minimax_value[rollout_move]

    for move in replies:
        print(f'{move}: exact uniform-reply score {uniform_value[move]}, minimax score {minimax_value[move]}')
    print(f'Uniform-reply choice: {rollout_move}; minimax choice: {minimax_move}; worst-case regret: {regret}')
    assert uniform_value['risky'] == Fraction(15, 16)
    assert rollout_move == 'risky' and minimax_move == 'safe'
    assert minimax_value[rollout_move] == 0 and regret == Fraction(1, 2)


if __name__ == '__main__':
    main()
