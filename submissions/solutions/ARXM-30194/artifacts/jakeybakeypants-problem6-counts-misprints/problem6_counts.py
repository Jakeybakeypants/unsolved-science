"""Problem 6 of arXiv:2206.06472 (Propp): is T_103(n,2n-3) = (3n+3)(3n-7)!/((n-5)!(2n-1)!) for n>=5?
(T_103 = tilings of the (a,b)-benzel by right stones and all three bones.)
Usage: python3 problem6_counts.py NMIN NMAX   -> merges results into problem6_results.json
Method A: benzel_dp.cpp (frontier transfer-matrix DP, exact via CRT mod 2^128 * 8 primes > 4^(N/3)).
Method B (n<=12): benzel_tm.py (pure-Python frontier DP with Python big integers, no pruning).
Method C (n<=10): brute_verify.py exhaustive enumeration (independent geometry), see brute_verify_results.json."""
import sys, os, json, subprocess, time
from math import factorial as f
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists('benzel_dp') or os.path.getmtime('benzel_dp') < os.path.getmtime('benzel_dp.cpp'):
    subprocess.run(['g++','-O2','-o','benzel_dp','benzel_dp.cpp'],check=True)
import run_dp, benzel_tm
def conj(n):
    num=(3*n+3)*f(3*n-7); den=f(n-5)*f(2*n-1); assert num%den==0; return num//den
path='problem6_results.json'
res=json.load(open(path)) if os.path.exists(path) else {'problem':'ARXM-30194 / Propp Problem 6','rows':{}}
for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
    t=time.time(); T,d=run_dp.exact(n,2*n-3,(1,0,3),60,16)
    row={'n':n,'a':n,'b':2*n-3,'cells':d['N'],'tiles':d['N']//3,'count_methodA':str(T),'conjecture':str(conj(n)),
         'agree':T==conj(n),'methodA_max_states':d['max_states'],'methodA_wall_sec':round(time.time()-t,1)}
    if n<=12:
        TB=benzel_tm.count(n,2*n-3,(1,0,3)); row['count_methodB']=str(TB); row['A_equals_B']=(TB==T)
    res['rows'][str(n)]=row; print(json.dumps(row),flush=True)
    json.dump(res,open(path,'w'),indent=1)
