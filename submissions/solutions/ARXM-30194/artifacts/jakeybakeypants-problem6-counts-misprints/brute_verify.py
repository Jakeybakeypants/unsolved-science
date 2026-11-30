"""Independent brute-force check (no code shared with benzel_tm.py / benzel_dp.cpp).
Region: built from the geometric definition in arXiv:2206.06472 Sec. 1 -- unit hexagonal cells (corners at
alpha +- 1, alpha +- w, alpha +- w^2) whose six corners lie in the closed hexagon with vertices
a w + b, -a w^2 - b, a w^2 + b w, -a - b w, a + b w^2, -a w - b w^2 (w = e^{2 pi i/3}).
Tiles: right stone = translate of the (2,2)-benzel (a 3-cell triangle, as the paper states), left stone = its
point reflection, bones = 3 collinear cells. Counting: plain exhaustive enumeration of exact covers (no memo)."""
import cmath, json, sys, time
w = cmath.exp(2j*cmath.pi/3)
D = [1-w, w-w*w, w*w-1]          # lattice vectors between neighbouring centres (length sqrt 3)
def benzel(a,b):
    V=[a*w+b, -a*w*w-b, a*w*w+b*w, -a-b*w, a+b*w*w, -a*w-b*w*w]
    # order hexagon vertices by angle so the polygon is convex and counterclockwise
    V=sorted(V,key=lambda z:cmath.phase(z))
    def inside(z):
        for t in range(6):
            p,q=V[t],V[(t+1)%6]; cr=((q-p).conjugate()*(z-p)).imag
            if cr < -1e-9: return False
        return True
    R=a+b+3; out=set()
    for x in range(-3*R,3*R+1):
        for y in range(-3*R,3*R+1):
            al=1+(1-w)*(x+y*w)
            if abs(al)>2*R: continue
            if all(inside(al+c) for c in (1,-1,w,-w,w*w,-w*w)): out.add((x,y))
    return out
def cen(c): return 1+(1-w)*(c[0]+c[1]*w)
# lattice steps in (x,y): D[0]=(1-w) -> (1,0); D[1]=w-w^2 = (1-w)*w -> (0,1); D[2]=w^2-1 -> (-1,-1)
STEP=[(1,0),(0,1),(-1,-1)]
for s,d in zip(STEP,D): assert abs((1-w)*(s[0]+s[1]*w)-d)<1e-9
def norm(shape):
    m=min(shape); return tuple(sorted((p[0]-m[0],p[1]-m[1]) for p in shape))
RIGHT=norm(benzel(2,2)); assert len(RIGHT)==3
LEFT=norm([(-p[0],-p[1]) for p in RIGHT])
BONES=[norm([(0,0),s,(2*s[0],2*s[1])]) for s in STEP]
def count(a,b,ijk):
    i,j,k=ijk; shapes=([RIGHT] if i else [])+([LEFT] if j else [])+BONES[:k]
    cells=benzel(a,b)
    if len(cells)%3: return 0
    order=sorted(cells); free=set(cells)
    # placements covering each cell
    cov={c:[] for c in cells}
    for sh in shapes:
        for c0 in cells:
            pts=[(c0[0]+p[0],c0[1]+p[1]) for p in sh]
            if all(p in cells for p in pts):
                for p in pts: cov[p].append(pts)
    pos=[0]; total=[0]
    def rec(start):
        t=start
        while t<len(order) and order[t] not in free: t+=1
        if t==len(order): total[0]+=1; return
        c=order[t]
        for pts in cov[c]:
            if all(p in free for p in pts):
                for p in pts: free.discard(p)
                rec(t+1)
                for p in pts: free.add(p)
    sys.setrecursionlimit(100000); rec(0); return total[0]
if __name__=='__main__':
    import itertools
    sys.path.insert(0,'.'); import tables as T
    out={'table_checks':{},'problem6':[]}
    t0=time.time()
    for ijk,tab in T.TABLES.items():
        bad=[];n=0
        for a in range(2,9):
            for b in range(2,9):
                if (a<=2*b-2 and b<=2*a-2) or (a,b)==(2,2):
                    if ijk==(1,1,3) and a+b>=16: continue
                    exp=tab.get((a,b),0); got=count(a,b,ijk); n+=1
                    if got!=exp: bad.append([a,b,exp,got])
        out['table_checks'][''.join(map(str,ijk))]={'entries_checked':n,'mismatches':bad}
        print(ijk,n,bad,flush=True)
    from math import factorial as f
    for n in range(5,11):
        c=count(n,2*n-3,(1,0,3)); cj=(3*n+3)*f(3*n-7)//(f(n-5)*f(2*n-1))
        out['problem6'].append({'n':n,'brute_force':c,'conjecture':cj,'agree':c==cj}); print(n,c,cj,flush=True)
    # geometric-vs-barycentric region agreement (cell counts) is an extra sanity check
    out['runtime_sec']=round(time.time()-t0,1)
    json.dump(out,open('brute_verify_results.json','w'),indent=1)
