from collections import Counter


def fca_risk(loss, handover):
    return 'buyer' if loss > handover else 'seller'


def vessel_proxy(loss, vessel_loading):
    return 'buyer' if loss > vessel_loading else 'seller'


def score(cases):
    return sum(fca_risk(loss, handover) == vessel_proxy(loss, vessel)
               for loss, handover, vessel in cases)


# FCA at the seller's premises: handover is completed loading onto
# buyer-arranged transport. The agreed on-board bill records later
# vessel loading. Assume accidental damage and no breach or exception.
vessel = 18
screen = [(loss, 10 + i % 5, vessel)
          for i in range(100) for loss in (8, 20)]
gap = [(loss, 10, vessel) for loss in range(11, 18)]

# Same named place, FCA terms, goods, damage time, and on-board record.
# Only the unobserved time of completed truck loading differs.
paired = [(12, 10, vessel), (12, 14, vessel)]
groups = {}
for loss, handover, vessel_loading in paired:
    observed = ('FCA 2020 seller premises', 'same goods', loss, vessel_loading)
    groups.setdefault(observed, Counter())[fca_risk(loss, handover)] += 1
ceiling = sum(max(counts.values()) for counts in groups.values())

assert score(screen) == len(screen)
assert score(gap) == 0
assert len(groups) == 1 and ceiling == 1
print(f'Vessel-date proxy on screen with no gap cases: {score(screen)}/{len(screen)} correct')
print(f'Vessel-date proxy on handover-to-vessel gap: {score(gap)}/{len(gap)} correct')
for loss, handover, vessel_loading in paired:
    print(f'Damage hour {loss}, vessel hour {vessel_loading}, truck handover hour {handover}: {fca_risk(loss, handover)} bears risk')
print(f'Best accuracy using only the shared record on the matched pair: {ceiling}/{len(paired)}')