#!/usr/bin/env python3
# Bounded termination test for all one-rule string rewriting systems l->r over {a,b}, |l|,|r|<=3, l!=r.
# For each word of length<=7 follow the leftmost-rewrite path (deterministic) up to CAP steps:
# 'halt' = reaches normal form, 'cycle' = repeats a word, 'undecided' = hits CAP or length>60 without either.
import itertools
CAP=2000
def words(n):
    return [''.join(p) for k in range(n+1) for p in itertools.product('ab',repeat=k)]
rules=[(l,r) for lk in range(1,4) for rk in range(0,4) for l in map(''.join,itertools.product('ab',repeat=lk)) for r in map(''.join,itertools.product('ab',repeat=rk)) if l!=r]
W=words(7)
def classify(l,r):
    und=0;cyc=0
    for w in W:
        seen=set();x=w;ok=None
        for _ in range(CAP):
            i=x.find(l)
            if i<0: ok='halt';break
            if x in seen: ok='cycle';break
            seen.add(x);x=x[:i]+r+x[i+len(l):]
            if len(x)>60: break
        if ok=='cycle': cyc+=1
        elif ok is None: und+=1
    return cyc,und
tot=len(rules);term=0;cycl=0;undec=0;examples=[]
for l,r in rules:
    c,u=classify(l,r)
    if c==0 and u==0: term+=1
    elif u>0: undec+=1;examples.append((l,r,u))
    else: cycl+=1
print('rules=%d  terminating-on-all-tested-words=%d  with-detected-cycle(no undecided)=%d  with-undecided-words=%d'%(tot,term,cycl,undec))
print('undecided examples:',examples[:8])
