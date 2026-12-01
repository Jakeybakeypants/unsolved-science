def measure(truth, ai, final):
    positives = sum(truth)
    negatives = len(truth) - positives
    missed_by_ai = sum(label == 1 and initial == 0 for label, initial in zip(truth, ai))
    correct = sum(label == decision for label, decision in zip(truth, final))
    overrides = sum(initial != decision for initial, decision in zip(ai, final))
    true_positives = sum(label == 1 and decision == 1 for label, decision in zip(truth, final))
    true_negatives = sum(label == 0 and decision == 0 for label, decision in zip(truth, final))
    rescued = sum(label == 1 and initial == 0 and decision == 1 for label, initial, decision in zip(truth, ai, final))
    return correct / len(truth), overrides / len(truth), true_positives / positives, true_negatives / negatives, rescued / missed_by_ai, positives - true_positives


truth = [1] * 100 + [0] * 100
ai = [1] * 80 + [0] * 20 + [1] * 20 + [0] * 80
rescue_misses = ai.copy()
rescue_misses[80:100] = [1] * 20
remove_false_alarms = ai.copy()
remove_false_alarms[100:120] = [0] * 20

baseline = measure(truth, ai, ai)
rescue = measure(truth, ai, rescue_misses)
false_alarm = measure(truth, ai, remove_false_alarms)
assert baseline == (0.8, 0.0, 0.8, 0.8, 0.0, 20)
assert rescue == (0.9, 0.1, 1.0, 0.8, 1.0, 0)
assert false_alarm == (0.9, 0.1, 0.8, 1.0, 0.0, 20)
assert rescue[:2] == false_alarm[:2]

for name, result in [('AI alone', baseline), ('Rescue missed referrals', rescue), ('Remove false alarms', false_alarm)]:
    accuracy, overrides, sensitivity, specificity, rescue_rate, missed = result
    print(f'{name}: accuracy={accuracy:.0%}, overrides={overrides:.0%}, sensitivity={sensitivity:.0%}, specificity={specificity:.0%}, AI misses rescued={rescue_rate:.0%}, missed referrals={missed}')
