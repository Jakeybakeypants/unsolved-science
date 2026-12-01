from collections import Counter
from math import log2


PROMPTS = ('Describe the room you want.', 'Describe the route you prefer.')
N = 64


def measure(mode):
    joint = Counter()
    intents = Counter()
    outputs = Counter()
    actions = 0
    correct = 0
    for prompt in PROMPTS:
        for intended in range(N):
            for cue in range(N):
                if mode == 'baseline':
                    response, cost = intended, 6
                else:
                    response, cost = cue, 1
                joint[prompt, intended, response] += 1
                intents[prompt, intended] += 1
                outputs[prompt, response] += 1
                actions += cost
                correct += response == intended
    total = sum(intents.values())
    completed = sum(outputs.values())
    best = Counter()
    bits = 0.0
    for (prompt, intended, response), count in joint.items():
        key = (prompt, response)
        best[key] = max(best[key], count)
        bits += count / total * log2(count * (total // len(PROMPTS)) / (intents[prompt, intended] * outputs[key]))
    return total, completed / total, actions / total, correct / total, sum(best.values()) / total, bits, outputs


baseline = measure('baseline')
shortcut = measure('shortcut')
assert baseline[6] == shortcut[6]
assert baseline[1] == shortcut[1] == 1
assert baseline[2] == 6 and shortcut[2] == 1
assert baseline[3:6] == (1, 1, 6)
assert shortcut[3:6] == (1 / N, 1 / N, 0)
print(f'Exhaustive trials per system: {baseline[0]}')
for name, result in [('baseline', baseline), ('intent-blind shortcut', shortcut)]:
    _, completion, burden, accuracy, best_accuracy, bits, _ = result
    print(f'{name}: completion={completion:.0%}, mean actions={burden:.0f}, intent accuracy={accuracy:.4%}, best decoder={best_accuracy:.4%}, conditional mutual information={bits:.1f} bits')
print('Per-prompt submitted-response histograms are identical.')
print(f'Action reduction: {1 - shortcut[2] / baseline[2]:.2%}')
print('Actions plus completion: shortcut wins.')
print('Same comparison with a 5 percentage point fidelity-loss cap: shortcut fails.')
