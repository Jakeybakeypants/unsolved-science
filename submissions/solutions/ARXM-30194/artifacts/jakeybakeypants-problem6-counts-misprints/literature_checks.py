"""Checks of the recurrences stated for Propp's Problems 8-11 (type-112 tilings, central diagonals).
1. Recompute T_112 on the four families for n=1..5 with benzel_dp (exact) and compare with the factored
   values printed in arXiv:2206.06472v4 (Tables 7-10).
2. Using those values, test each relation as printed in:
   - Propp arXiv:2206.06472v4, Problems 8 and 10;
   - Defant-Foster-Li-Propp-Young arXiv:2403.07663v1, Conjectures 5.1-5.3 and Question 5.4;
   - Byun-Ciucu-Lee arXiv:2406.18419v3, Remark 2, eq. (eco) (the restated Problem 10).
Writes literature_checks.json. Runtime about 2 minutes on one core."""
import json, os, time
from fractions import Fraction as F
from math import factorial as f
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import run_dp
def fac(s):
    v=1
    for t in s.split():
        p,e=t.split('^'); v*=int(p)**int(e)
    return v
PAPER={ # factored values transcribed from arXiv:2206.06472v4 Tables 7-10 (n = 1, 2, ...)
 'P8_(3n,3n)':["2^1","2^4 3^1","2^10 3^1 5^1","2^16 7^1 11^1 13^1","2^28 3^2 7^1 13^1 17^1","2^38 3^2 11^1 17^2 19^2","2^50 5^1 11^2 13^1 17^1 19^2 23^2","2^64 3^3 5^4 11^1 13^2 19^1 23^3 29^1","2^84 3^4 5^3 13^2 17^1 23^2 29^3 31^2"],
 'P9_(3n+1,3n+1)':["2^2","2^5 7^1","2^10 3^1 5^1 11^1","2^17 7^1 11^1 13^2","2^30 3^1 13^1 17^2 19^1","2^38 3^1 11^1 17^2 19^3 23^1"],
 'P10_(3n+1,3n+2)':["2^1 3^1","2^9","2^9 3^1 5^1 7^1 11^1","2^25 3^1 7^1 13^1","2^28 3^2 11^1 13^1 17^2 19^1","2^50 3^1 11^1 17^1 19^2 23^1","2^49 3^2 5^2 11^2 13^2 17^1 19^2 23^3","2^81 3^3 5^4 13^2 23^2 29^2 31^1"],
 'P11_(3n-1,3n)':["1^1","2^4","2^5 3^1 5^1 7^1","2^16 11^1 13^1","2^19 3^1 7^1 11^1 13^2 17^1","2^39 3^1 17^2 19^2","2^37 5^1 11^2 13^1 17^2 19^3 23^2"]}
FAM={'P8_(3n,3n)':lambda n:(3*n,3*n),'P9_(3n+1,3n+1)':lambda n:(3*n+1,3*n+1),'P10_(3n+1,3n+2)':lambda n:(3*n+1,3*n+2),'P11_(3n-1,3n)':lambda n:(3*n-1,3*n)}
V={k:[None]+[fac(s) for s in v] for k,v in PAPER.items()}
out={'recomputed_vs_paper_tables':[], 'relations':{}}
for n in range(1,6):
    for k,fa in FAM.items():
        a,b=fa(n); t=time.time(); T,d=run_dp.exact(a,b,(1,1,2),60,8)
        out['recomputed_vs_paper_tables'].append({'family':k,'n':n,'a':a,'b':b,'count':str(T),'paper':str(V[k][n]),'agree':T==V[k][n],'sec':round(time.time()-t,1)})
        print(out['recomputed_vs_paper_tables'][-1],flush=True)
def df(m):
    r=1
    while m>1: r*=m; m-=2
    return r
T8,T9,T10,T11=(V[k] for k in FAM)
def r8(n): return F(256*(2*n+3)**2*(4*n+1)*(4*n+3)**2*(4*n+5),27*(3*n+1)*(3*n+2)**2*(3*n+4)**2*(3*n+5))
def r10(n,e):
    return F(65536*(2*n+3)*(2*n+5)**2*(2*n+7)*(4*n+3)*(4*n+5)**2*(4*n+7)**2*(4*n+9)**2*(4*n+11),
             729*(3*n+2)*(3*n+4)**e*(3*n+5)**2*(3*n+7)**2*(3*n+8)**e*(3*n+10))
rel={
 'Propp P8 / 2403 Conj 5.1: T(n)T(n+2)/T(n+1)^2 = r8(n)':[F(T8[n]*T8[n+2],T8[n+1]**2)==r8(n) for n in range(1,8)],
 '2403 Conj 5.2 (sharpened P9): T(n)/T(n-1) = 2^{2n}(4n-1)!(4n-2)!n!/((3n)!(3n-1)!(3n-2)!)':
   [F(T9[n],T9[n-1])==F(2**(2*n)*f(4*n-1)*f(4*n-2)*f(n),f(3*n)*f(3*n-1)*f(3*n-2)) for n in range(2,7)],
 'Propp P10 as printed: T(n)T(n+3)/(T(n+1)T(n+2)) = r10 with (3n+4)^3,(3n+8)^3':[F(T10[n]*T10[n+3],T10[n+1]*T10[n+2])==r10(n,3) for n in range(1,6)],
 '2403 Conj 5.3 as printed: T(n)T(n+2)/T(n+1)^2 = r10 with (3n+4)^3,(3n+8)^3':[F(T10[n]*T10[n+2],T10[n+1]**2)==r10(n,3) for n in range(1,7)],
 '2406 Remark 2 eq.(eco) as printed: T(n)T(n+3)/(T(n+1)T(n+2)) = r10 with (3n+4)^2,(3n+8)^2':[F(T10[n]*T10[n+3],T10[n+1]*T10[n+2])==r10(n,2) for n in range(1,6)],
 '2403 Question 5.4 (sharpened P11): T(n)/T(n-1) = 2^{2n-3}(4n-2)!(4n-4)!(n-1)!!(n-3)!!/((3n-1)!!(3n-2)!(3n-3)!(3n-5)!!)':
   [F(T11[n],T11[n-1])==F(2**(2*n-3)*f(4*n-2)*f(4*n-4)*df(n-1)*df(n-3),df(3*n-1)*f(3*n-2)*f(3*n-3)*df(3*n-5)) for n in range(2,8)],
}
def P(lo,hi,g):
    r=F(1)
    for i in range(lo,hi+1): r*=g(i)
    return r
BCL={ # Byun-Ciucu-Lee arXiv:2406.18419v3, Theorem 3.2 eqs (eca)-(ecd) with Corollary 3.3 (a)-(d)
 'P8_(3n,3n)':lambda n:2**(n*n)*F(df(2*n-1),f(n))*P(1,2*n-1,lambda i:F(f(2*i),f(n+i))),
 'P9_(3n+1,3n+1)':lambda n:2**(n*(n+1))*P(0,n-1,lambda i:F(f(4*i+2)*f(4*i+3),f(n+2*i+1)*f(n+2*i+2))),
 'P11_(3n-1,3n)':lambda n:2**(n*n-1)*P(0,n-1,lambda i:F(f(4*i+2),f(n+2*i+1)))*P(0,n-2,lambda i:F(f(4*i+3),f(n+2*i+1))),
 'P10_(3n+1,3n+2)':lambda n:2**(n*(n+1))*F(df(2*n+1),f(n+1))*P(0,n-1,lambda i:F(f(4*i+2)*f(4*i+4),f(n+2*i+1)*f(n+2*i+3)))}
for k,g in BCL.items():
    rel['2406 Thm 3.2 explicit formula, '+k+' (n=1..%d)'%(len(V[k])-1)]=[g(n)==V[k][n] for n in range(1,len(V[k]))]
g=BCL['P10_(3n+1,3n+2)']; G=[None]+[g(n) for n in range(1,54)]
rel['2406 formula (ecd), n=1..50: 4-term ratio equals r10 with exponent 3 (Propp P10)']=all(G[n]*G[n+3]/(G[n+1]*G[n+2])==r10(n,3) for n in range(1,51))
rel['2406 formula (ecd), n=1..50: 4-term ratio equals r10 with exponent 2 (2406 eq. eco as printed), count of n where it holds']=sum(G[n]*G[n+3]/(G[n+1]*G[n+2])==r10(n,2) for n in range(1,51))
rel['2406 formula (ecd), n=1..50: T(n)T(n+2)/T(n+1)^2 equals r10 exponent 3 (2403 Conj 5.3 as printed), count of n where it holds']=sum(G[n]*G[n+2]/G[n+1]**2==r10(n,3) for n in range(1,51))
out['relations']={k:{'holds_for_each_n_tested':v} for k,v in rel.items()}
for k,v in rel.items(): print(k,v)
json.dump(out,open('literature_checks.json','w'),indent=1)
