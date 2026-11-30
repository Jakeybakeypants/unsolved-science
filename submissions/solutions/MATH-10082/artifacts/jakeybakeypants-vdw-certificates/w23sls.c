/* w23sls.c -- tabu local search for good colourings of {1..n} for w(2;3,t):
 * a set A (colour 0) with no 3-term AP such that every t-term AP in {1..n} meets A
 * (so colour 1 = complement has no t-term AP).
 *
 * Incremental strategy (as in Ahmed-Kullmann-Snevily, Section 6.2): start from a good
 * colouring of {1..n-1}, extend by one integer (at the right end, the left end, or an
 * interior insertion), repair by robust tabu search; on success continue with n+1.
 *
 * usage: w23sls t start_colouring_file seed cutoff_steps time_limit_seconds outprefix [mode]
 *   start file: one line of 0/1 characters (0 = colour with no 3-AP).
 *   mode: 0 = alternate right/left/insert (default), 1 = right only, 2 = left only
 *   environment: P_RW (random-walk probability in 1/1000, default 8), P_TMIN, P_TMAX
 *   (tabu tenure range, default 8..28).
 * Cost = (#3-APs inside A) + (#t-APs missing A).  sc[i] holds the cost change of flipping
 * i and is maintained incrementally; each step takes the best non-tabu flip (aspiration:
 * a tabu flip that gives a new best cost).
 * build: gcc -O3 -march=native -o w23sls w23sls.c
 * Every solution found is re-checked by brute force before it is written to
 *   <outprefix>_n<n>.txt
 * This program is a search heuristic only; certification is done by vdw_verify.py.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static uint64_t rs[2];
static inline uint64_t rnd(void){uint64_t s1=rs[0],s0=rs[1];rs[0]=s0;s1^=s1<<23;rs[1]=s1^s0^(s1>>17)^(s0>>26);return rs[1]+s0;}
static inline uint32_t rndn(uint32_t n){return (uint32_t)((rnd()>>32)*(uint64_t)n>>32);}

static int T,N,D;            /* t, n, max difference of a t-AP */
static int nap;              /* number of t-APs */
static int *apA,*apD,*apoff; /* AP id -> first term, difference; offset per d */
static int *cnt; static long *sum;
static int **inc,*ninc;      /* APs containing element i */
static char *inA;
static int *Alist,*Apos,nA;
static int *c3,*u,*crit;
static int *sc;   /* sc[i] = change of cost if i is flipped */
static long n3,nU;
static int *tabu; static long *lastflip;

static void build(int n){
  int i,d,j;
  N=n; D=(n-1)/(T-1);
  apoff=realloc(apoff,sizeof(int)*(D+2)); nap=0;
  for(d=1;d<=D;d++){apoff[d]=nap; nap+=n-(T-1)*d;}
  apA=realloc(apA,sizeof(int)*nap); apD=realloc(apD,sizeof(int)*nap);
  cnt=realloc(cnt,sizeof(int)*nap); sum=realloc(sum,sizeof(long)*nap);
  for(d=1;d<=D;d++) for(i=1;i<=n-(T-1)*d;i++){apA[apoff[d]+i-1]=i;apD[apoff[d]+i-1]=d;}
  if(inc){ /* free old */ }
  inc=malloc(sizeof(int*)*(n+2)); ninc=calloc(n+2,sizeof(int));
  for(i=1;i<=n;i++){
    int c=0;
    for(d=1;d<=D;d++) for(j=0;j<T;j++){int a=i-j*d; if(a>=1 && a<=n-(T-1)*d) c++;}
    inc[i]=malloc(sizeof(int)*(c+1)); c=0;
    for(d=1;d<=D;d++) for(j=0;j<T;j++){int a=i-j*d; if(a>=1 && a<=n-(T-1)*d) inc[i][c++]=apoff[d]+a-1;}
    ninc[i]=c;
  }
  inA=realloc(inA,n+2); Alist=realloc(Alist,sizeof(int)*(n+2)); Apos=realloc(Apos,sizeof(int)*(n+2));
  sc=realloc(sc,sizeof(int)*(n+2)); c3=realloc(c3,sizeof(int)*(n+2)); u=realloc(u,sizeof(int)*(n+2)); crit=realloc(crit,sizeof(int)*(n+2));
  tabu=realloc(tabu,sizeof(int)*(n+2)); lastflip=realloc(lastflip,sizeof(long)*(n+2));
}
static inline void c3add(int p,int dl){ c3[p]+=dl; sc[p]+= inA[p] ? -dl : dl; }
static inline void third(int i,int a,int dl){
  int p=2*a-i; if(p>=1&&p<=N) c3add(p,dl);
  p=2*i-a; if(p>=1&&p<=N) c3add(p,dl);
  if(((a+i)&1)==0) c3add((a+i)>>1,dl);
}
static void addA(int i){
  int k,j;
  n3+=c3[i];
  for(k=0;k<nA;k++) third(i,Alist[k],1);
  Apos[i]=nA; Alist[nA++]=i; inA[i]=1;
  for(k=0;k<ninc[i];k++){
    int id=inc[i][k]; cnt[id]++; sum[id]+=i;
    if(cnt[id]==1){ nU--; int a=apA[id],d=apD[id]; for(j=0;j<T;j++){ u[a+j*d]--; sc[a+j*d]++; } crit[i]++; }
    else if(cnt[id]==2){ int e=sum[id]-i; crit[e]--; sc[e]--; }
  }
  sc[i]=crit[i]-c3[i];
}
static void delA(int i){
  int k,j;
  n3-=c3[i];
  int p=Apos[i]; Alist[p]=Alist[--nA]; Apos[Alist[p]]=p; inA[i]=0;
  for(k=0;k<nA;k++) third(i,Alist[k],-1);
  for(k=0;k<ninc[i];k++){
    int id=inc[i][k]; cnt[id]--; sum[id]-=i;
    if(cnt[id]==0){ nU++; int a=apA[id],d=apD[id]; for(j=0;j<T;j++){ u[a+j*d]++; sc[a+j*d]--; } crit[i]--; }
    else if(cnt[id]==1){ int e=sum[id]; crit[e]++; sc[e]++; }
  }
  sc[i]=c3[i]-u[i];
}
static void init_state(const char *col){ /* col[1..N], '0' => in A */
  int i,j,id;
  nA=0; n3=0; nU=nap;
  memset(inA,0,N+2);
  for(i=0;i<=N+1;i++){c3[i]=0;crit[i]=0;u[i]=0;tabu[i]=0;lastflip[i]=0;}
  for(id=0;id<nap;id++){cnt[id]=0;sum[id]=0; for(j=0;j<T;j++) u[apA[id]+j*apD[id]]++;}
  for(i=0;i<=N+1;i++) sc[i]=-u[i];
  for(i=1;i<=N;i++) if(col[i]=='0') addA(i);
}
static int brute_ok(void){
  int a,d,j;
  for(a=1;a<=N;a++) if(inA[a]) for(d=1;a+2*d<=N;d++) if(inA[a+d]&&inA[a+2*d]) return 0;
  for(d=1;(T-1)*d<=N-1;d++) for(a=1;a+(T-1)*d<=N;a++){ for(j=0;j<T;j++) if(inA[a+j*d]) break; if(j==T) return 0; }
  return 1;
}
static double now(void){struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);return ts.tv_sec+1e-9*ts.tv_nsec;}

/* robust tabu search; returns best cost reached (0 = solved, state is the solution) */
static int P_RW=8,P_TMIN=8,P_TMAX=28;
static long search(long cutoff,double tend,long *steps_out){
  int step; long best=n3+nU; int i; int tmin=P_TMIN,tmax=P_TMAX,ten=tmin+rndn(tmax-tmin+1);
  for(step=1;step<=cutoff;step++){
    long cost=n3+nU;
    if(cost==0){*steps_out=step;return 0;}
    if((step&1023)==0){ ten=tmin+rndn(tmax-tmin+1); if((step&0xfffff)==0 && now()>tend) break; }
    int bi=-1;
    if(rndn(1000)<(uint32_t)P_RW){
      /* random walk: pick a random violated t-AP (if any) and put a random member with
         smallest c3 into A, or else remove a random member of A lying in a 3-AP */
      if(nU>0 && (n3==0 || (rnd()&1))){
        int tries; int bestm=-1,bc=1<<30;
        for(tries=0;tries<64;tries++){ int m=1+rndn(N); if(!inA[m]&&u[m]>0){ if(c3[m]<bc){bc=c3[m];bestm=m;} if(bc==0)break; } }
        if(bestm>0) bi=bestm;
      } else if(n3>0){
        int tries; for(tries=0;tries<64;tries++){ int m=Alist[rndn(nA)]; if(c3[m]>0){bi=m;break;} }
      }
    }
    if(bi<0){
      /* pass 1 (vectorisable): minimum over non-tabu elements and over all elements */
      int mn=1<<30, ma=1<<30;
      for(i=1;i<=N;i++){
        int v=sc[i]; int w=v+((tabu[i]>step)?(1<<20):0);
        ma = v<ma ? v : ma; mn = w<mn ? w : mn;
      }
      int target, usetabu;
      if(cost+ma<best && ma<mn){ target=ma; usetabu=1; } else { target=mn; usetabu=0; }
      if(target<(1<<19)){
        /* pass 2: first match scanning cyclically from a random offset */
        int off=1+rndn(N);
        for(i=off;i<=N;i++) if(sc[i]==target && (usetabu || tabu[i]<=step)){bi=i;break;}
        if(bi<0) for(i=1;i<off;i++) if(sc[i]==target && (usetabu || tabu[i]<=step)){bi=i;break;}
      }
    }
    if(bi<0) continue;
    if(inA[bi]) delA(bi); else addA(bi);
    tabu[bi]=step+ten; lastflip[bi]=step;
    cost=n3+nU;
    if(cost<best) best=cost;
  }
  *steps_out=step;
  return (n3+nU==0)?0:best;
}

int main(int argc,char **argv){
  if(argc<7){fprintf(stderr,"usage: %s t startfile seed cutoff timelimit outprefix [mode]\n",argv[0]);return 2;}
  if(getenv("P_RW")) P_RW=atoi(getenv("P_RW"));
  if(getenv("P_TMIN")) P_TMIN=atoi(getenv("P_TMIN"));
  if(getenv("P_TMAX")) P_TMAX=atoi(getenv("P_TMAX"));
  T=atoi(argv[1]); long seed=atol(argv[3]); long cutoff=atol(argv[4]); double tl=atof(argv[5]);
  const char *pre=argv[6]; int mode=argc>7?atoi(argv[7]):0;
  rs[0]=0x9E3779B97F4A7C15ULL^(uint64_t)seed*0xBF58476D1CE4E5B9ULL; rs[1]=0x94D049BB133111EBULL+seed; {int k;for(k=0;k<20;k++)rnd();}
  static char buf[1<<20]; FILE *f=fopen(argv[2],"r"); if(!f||!fgets(buf,sizeof buf,f)){fprintf(stderr,"bad start file\n");return 2;} fclose(f);
  int m=0; while(buf[m]=='0'||buf[m]=='1') m++; buf[m]=0;
  char *cur=malloc(m+4096); strcpy(cur+1,buf); /* cur[1..m] */
  double t0=now(),tend=t0+tl; long attempt=0,totsteps=0;
  /* check the start colouring */
  build(m); init_state(cur); 
  fprintf(stderr,"start: t=%d n=%d |A|=%d cost=%ld brute_ok=%d\n",T,m,nA,n3+nU,brute_ok());
  if(n3+nU!=0){ /* start is not a solution: first repair at the same n */
    long st; long b=search(cutoff,tend,&st); if(b!=0){fprintf(stderr,"could not repair start (best %ld)\n",b);return 1;}
    int i; for(i=1;i<=m;i++) cur[i]=inA[i]?'0':'1';
  }
  while(now()<tend){
    int n=m+1; char *col=malloc(n+3); int how;
    if(mode==1) how=0; else if(mode==2) how=1; else { int r=rndn(10); how = r<4?0 : r<8?1 : 2; }
    int pos = how==0? n : how==1? 1 : 2+(int)rndn(n-2);
    memcpy(col+1,cur+1,pos-1); col[pos]='1'; memcpy(col+pos+1,cur+pos,m-pos+1); col[n+1]=0;
    build(n); init_state(col);
    long st=0; long b=search(cutoff,tend,&st); attempt++; totsteps+=st;
    fprintf(stderr,"[%.0fs] t=%d n=%d attempt %ld how=%d pos=%d steps=%ld best=%ld |A|=%d  (%.0f steps/s)\n",now()-t0,T,n,attempt,how,pos,st,b,nA,totsteps/(now()-t0+1e-9));
    if(b==0 && brute_ok()){
      int i; cur=realloc(cur,n+4096); for(i=1;i<=n;i++) cur[i]=inA[i]?'0':'1'; cur[n+1]=0; m=n;
      char fn[512]; snprintf(fn,sizeof fn,"%s_n%d.txt",pre,n); FILE *o=fopen(fn,"w"); fprintf(o,"%s\n",cur+1); fclose(o);
      fprintf(stderr,"SOLVED t=%d n=%d -> %s\n",T,n,fn); fflush(stderr);
    }
    { int i; for(i=1;i<=n;i++) free(inc[i]); free(inc); free(ninc); inc=0; }
    free(col);
  }
  return 0;
}
