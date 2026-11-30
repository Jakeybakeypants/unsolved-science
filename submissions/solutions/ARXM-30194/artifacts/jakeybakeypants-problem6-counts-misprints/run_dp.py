"""Run benzel_dp on an (a,b)-benzel and reconstruct the exact count by CRT (mod 2^128 * 8 primes),
which is exact because the number of tilings is at most 4^(N/3) (<=4 placements have a given minimal cell)."""
import sys,json,subprocess,time,sympy,gen_instance as G
from sympy.ntheory.modular import crt
HERE=__file__.rsplit('/',1)[0] if '/' in __file__ else '.'
def exact(a,b,ijk,LA=40,DEPTH=6,order='-i,j'):
    N,pl=G.instance(a,b,ijk,G.KEYS[order])
    inp=f"{N} {len(pl)}\n"+"".join(f"{m} {o1} {o2} {({'R':1,'L':2}.get(nm,0))}\n" for m,o1,o2,nm in pl)
    t=time.time(); out=subprocess.run([HERE+'/benzel_dp',str(LA),str(DEPTH)],input=inp,capture_output=True,text=True,check=True).stdout
    d=json.loads(out); d['sec']=round(time.time()-t,2)
    assert all(sympy.isprime(p) for p in d['primes'])
    mods=[2**128]+d['primes']; res=[(d['mod2_128_hi']<<64)|d['mod2_128_lo']]+d['residues']
    M=1
    for m in mods: M*=m
    bound=4**(N//3)
    assert M>bound, "moduli product does not exceed the 4^(N/3) bound"
    T=int(crt(mods,res)[0])
    return T,d
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); print(exact(a,b,tuple(int(x) for x in sys.argv[3])))
