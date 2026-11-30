# Cubic flat 3-torus of side L: number of nonzero lattice vectors n*L with |n|L <= 2R (matched circle pairs on the last-scattering sphere).
# R = comoving distance to last scattering, ASSUMED 14.0 Gpc (round number, not a fitted value).
import math
R=14.0
print('L_Gpc  matched_circle_pairs(lattice vectors/2)')
for L in (5,10,14,20,25,28,30,40,100):
    m=int(2*R/L)+1; cnt=0
    for i in range(-m,m+1):
        for j in range(-m,m+1):
            for k in range(-m,m+1):
                if (i,j,k)!=(0,0,0) and math.sqrt(i*i+j*j+k*k)*L<=2*R: cnt+=1
    print('%5d  %d'%(L,cnt//2))
