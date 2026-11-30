"""Exact transfer-matrix (frontier DP) count of stones-and-bones tilings of (a,b)-benzels.
Cells: barycentric (i,j,k), i+j+k=1, -(a-1) <= j-i, k-j, i-k <= b-1 (Propp, arXiv:2206.06472 Sec. 1).
"""
import sys
from collections import defaultdict

E = [(1,-1,0),(0,1,-1),(-1,0,1)]   # three unit directions summing to zero
def add(c,d,s=1): return (c[0]+s*d[0],c[1]+s*d[1],c[2]+s*d[2])

def cells(a,b):
    R=range(-3*(a+b),3*(a+b)+1); out=set()
    for i in R:
        for j in R:
            k=1-i-j
            if all(-(a-1)<=v<=b-1 for v in (j-i,k-j,i-k)): out.add((i,j,k))
    return out

def prototiles():
    """Shapes as lists of offsets (first = (0,0,0)). 'R'/'L' stones, bones 'B0','B1','B2'."""
    z=(0,0,0)
    # triangle types: {c, c+e1, c+e1+e2} and {c, c-e1, c-e1-e2} (with cyclic shifts giving the same triangles)
    t1=[z,E[0],add(E[0],E[1])]
    t2=[z,add(z,E[0],-1),add(add(z,E[0],-1),E[1],-1)]
    bones=[[z,E[d],add(E[d],E[d])] for d in range(3)]
    return t1,t2,bones

def tileset(i,j,k,swap=True):
    t1,t2,bones=prototiles()
    right,left=(t1,t2) if not swap else (t2,t1)
    ts=[]
    if i: ts.append(('R',right))
    if j: ts.append(('L',left))
    ts+= [('B%d'%d,bones[d]) for d in range(k)]
    return ts

def count(a,b,ijk,weight_R=1,weight_L=1,swap=True,return_stats=False,order_key=None):
    cs=cells(a,b)
    key=order_key or (lambda c:(c[1],c[0]))          # default: scan rows of constant j, then i
    order=sorted(cs,key=key)
    idx={c:n for n,c in enumerate(order)}
    N=len(order)
    if N%3: return 0
    shapes=tileset(*ijk,swap=swap)
    # all placements, grouped by minimal cell index; stored as (min, bitmask relative to min, weight)
    place=defaultdict(list)
    for name,sh in shapes:
        w = weight_R if name=='R' else (weight_L if name=='L' else 1)
        for c0 in cs:
            pts=[add(c0,o) for o in sh]
            if all(p in idx for p in pts):
                ids=sorted(idx[p] for p in pts)
                m=ids[0]; mask=0
                for t in ids: mask|=1<<(t-m)
                place[m].append((mask,w))
    # forward DP: state = bitmask of covered cells relative to current position p
    cur={0:1}; maxst=0
    for p in range(N):
        nxt=defaultdict(int)
        P=place.get(p,())
        for mask,cnt in cur.items():
            if mask&1:
                nxt[mask>>1]+=cnt
            else:
                for pm,w in P:
                    if not (pm & mask):
                        nxt[(mask|pm)>>1]+=cnt*w
        cur=nxt; maxst=max(maxst,len(cur))
        if not cur: break
    res=cur.get(0,0)
    return (res,maxst,N//3) if return_stats else res

if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); t=sys.argv[3]
    print(count(a,b,tuple(int(x) for x in t),return_stats=True))
