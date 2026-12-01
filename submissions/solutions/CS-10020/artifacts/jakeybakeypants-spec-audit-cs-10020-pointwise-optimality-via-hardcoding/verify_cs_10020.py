def compile_length(n):
    read_states = [{}]
    output_states = []
    output_entries = {}
    operands = range(1 << (n - 1), 1 << n)
    for x in operands:
        for y in operands:
            state = 0
            for symbol in f'{x:b}#{y:b}$':
                edges = read_states[state]
                if symbol not in edges:
                    edges[symbol] = len(read_states)
                    read_states.append({})
                state = edges[symbol]
            next_state = -1
            for bit in reversed(f'{x * y:b}'):
                output_states.append((bit, next_state))
                next_state = len(output_states) - 1
            output_entries[state] = next_state
    return read_states, output_states, output_entries


def run(machine, word):
    read_states, output_states, output_entries = machine
    state = 0
    transitions = 0
    for symbol in word:
        state = read_states[state][symbol]
        transitions += 1
    # In finite control, the end-marker edge targets the first output state directly.
    state = output_entries[state]
    bits = []
    while state != -1:
        bit, state = output_states[state]
        bits.append(bit)
        transitions += 1
    return ''.join(bits), transitions


def shift_and_add(x, y):
    result = 0
    while y:
        if y & 1:
            result += x
        x <<= 1
        y >>= 1
    return result


def main():
    print('bits | checked pairs | output states | worst transitions | write lower bound')
    for n in range(2, 8):
        machine = compile_length(n)
        operands = range(1 << (n - 1), 1 << n)
        checked = 0
        worst = 0
        for x in operands:
            for y in operands:
                word = f'{x:b}#{y:b}$'
                output, transitions = run(machine, word)
                assert output == f'{shift_and_add(x, y):b}'
                checked += 1
                worst = max(worst, transitions)
        lower_bound = 2 * n - 1
        assert checked == 4 ** (n - 1)
        assert len(machine[1]) >= lower_bound * checked
        assert worst == 4 * n + 2
        print(f'{n:4} | {checked:13} | {len(machine[1]):13} | {worst:17} | {lower_bound:17}')
    print('For each n the specialized machine reads 2n+2 symbols and writes at most 2n bits.')
    print('Other lengths can use ordinary multiplication after rewinding the unchanged input.')
    print('The pointwise optimum is Theta(n) by the output-write lower bound.')
    print('The specialized finite control grows exponentially with the selected length.')


if __name__ == '__main__':
    main()
