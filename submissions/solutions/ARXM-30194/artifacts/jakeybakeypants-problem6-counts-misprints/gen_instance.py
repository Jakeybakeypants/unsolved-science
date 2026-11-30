"""Write the placement list of an (a,b)-benzel tiling problem for benzel_dp.cpp.
Format: N W K / then for each placement: min_index  offsets(3)  weightclass"""
import sys, benzel_tm as B
KEYS={'-i,j':lambda c:(-c[0],c[1]),'i,j':lambda c:(c[0],c[1]),'j,i':lambda c:(c[1],c[0]),'-j,i':lambda c:(-c[1],c[0]),
      'i-j':lambda c:(c[0]-c[1],c[0]),'j-i':lambda c:(c[1]-c[0],c[0]),'i-k':lambda c:(c[0]-c[2],c[0]),'k-i':lambda c:(c[2]-c[0],c[0]),'j-k':lambda c:(c[1]-c[2],c[1]),'k-j':lambda c:(c[2]-c[1],c[1])}
def instance(a,b,ijk,key=KEYS['-i,j']):
    cs=B.cells(a,b); order=sorted(cs,key=key); idx={c:t for t,c in enumerate(order)}
    pl=[]
    for name,sh in B.tileset(*ijk,swap=True):
        for c0 in cs:
            pts=[B.add(c0,o) for o in sh]
            if all(p in idx for p in pts):
                ids=sorted(idx[p] for p in pts); pl.append((ids[0],ids[1]-ids[0],ids[2]-ids[0],name))
    return len(order),sorted(set(pl))
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ijk=tuple(int(x) for x in sys.argv[3])
    N,pl=instance(a,b,ijk)
    print(N,len(pl))
    for m,o1,o2,name in pl: print(m,o1,o2,{'R':1,'L':2}.get(name,0))
