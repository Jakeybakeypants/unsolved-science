import json,benzel_tm as B, tables as T
rep={}
for ijk,tab in T.TABLES.items():
    bad=[];n=0
    for a in range(2,11):
        for b in range(2,11):
            if a<=2*b-2 and b<=2*a-2 or (a,b)==(2,2):
                exp=tab.get((a,b),0); got=B.count(a,b,ijk); n+=1
                if got!=exp: bad.append((a,b,exp,got))
    rep[''.join(map(str,ijk))]={'cells_checked':n,'mismatches':bad}
    print(ijk,n,bad,flush=True)
json.dump(rep,open('table_check.json','w'),indent=1)
