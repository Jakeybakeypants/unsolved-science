// Exact frontier (transfer-matrix) DP for tilings given as placement lists (see gen_instance.py).
// State = 128-bit mask of covered cells at offsets [p, p+128). Counts kept modulo 2^128 and modulo
// several primes; exact value reconstructed by CRT in Python using the rigorous bound T <= 4^(N/3).
// Dead-state pruning: (1) every uncovered cell in the lookahead window must still be coverable by
// some placement disjoint from the mask; (2) optional depth-D DFS lookahead. Pruning only removes
// states with no completion, so it never changes the count.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <unordered_map>
#include <algorithm>
typedef unsigned __int128 u128; typedef uint64_t u64;
static const int K=8; // number of prime moduli
static const u64 PR[K]={4611686018427387847ULL,4611686018427387817ULL,4611686018427387787ULL,4611686018427387761ULL,
                        4611686018427387751ULL,4611686018427387737ULL,4611686018427387733ULL,4611686018427387709ULL};
struct Val{u128 w; u64 r[K];};
struct H{size_t operator()(const u128&x)const{u64 a=(u64)x,b=(u64)(x>>64);return (size_t)(a*0x9E3779B97F4A7C15ULL ^ (b+0x632BE59BD9B4E019ULL)*0xC2B2AE3D27D4EB4FULL);}};
int N,P; std::vector<std::vector<u128>> place; // place[m]: rel masks with min m
std::vector<std::vector<std::pair<int,u128>>> cover; // cover[q]: (min m, rel mask) of placements containing q
int W=0, LA=0, DEPTH=0;
static inline bool bit(u128 m,int i){return i<128 && ((m>>i)&1);}
bool localok(int p,u128 mask){
  for(int d=0; d<LA && p+d<N; d++){
    if(bit(mask,d)) continue; int q=p+d; bool ok=false;
    for(auto&pr:cover[q]){int m=pr.first; if(m<p) continue; int s=m-p; if(s+W>=128) {ok=true;break;} // cannot test: be conservative
      if(!((pr.second<<s)&mask)){ok=true;break;}}
    if(!ok) return false;
  }
  return true;
}
bool dfs(int p,u128 mask,int depth){
  while(p<N && (mask&1)){mask>>=1;p++;}
  if(p>=N) return mask==0;
  if(depth==0) return true;
  for(u128 pm:place[p]) if(!(pm&mask)) if(dfs(p+1,(mask|pm)>>1,depth-1)) return true;
  return false;
}
int main(int argc,char**argv){
  LA=argc>1?atoi(argv[1]):0; DEPTH=argc>2?atoi(argv[2]):0;
  if(scanf("%d %d",&N,&P)!=2) return 1;
  place.assign(N,{}); cover.assign(N,{});
  for(int t=0;t<P;t++){int m,o1,o2,c; if(scanf("%d %d %d %d",&m,&o1,&o2,&c)!=4) return 1;
    if(o2>=128){fprintf(stderr,"window too wide\n");return 2;}
    W=std::max(W,o2); u128 r=((u128)1)|((u128)1<<o1)|((u128)1<<o2);
    place[m].push_back(r); cover[m].push_back({m,r}); cover[m+o1].push_back({m,r}); cover[m+o2].push_back({m,r});}
  if(LA>128-W) LA=128-W;
  std::unordered_map<u128,Val,H> cur,nxt; Val one; one.w=1; for(int k=0;k<K;k++) one.r[k]=1; cur[(u128)0]=one;
  size_t maxst=1;
  for(int p=0;p<N;p++){
    nxt.clear(); nxt.reserve(cur.size()*2+16);
    for(auto&kv:cur){u128 mask=kv.first; const Val&v=kv.second;
      auto push=[&](u128 nm){
        auto it=nxt.find(nm); if(it==nxt.end()) nxt.emplace(nm,v); else {Val&x=it->second; x.w+=v.w; for(int k=0;k<K;k++){u64 s=x.r[k]+v.r[k]; if(s>=PR[k]) s-=PR[k]; x.r[k]=s;}}};
      if(mask&1) push(mask>>1); else for(u128 pm:place[p]) if(!(pm&mask)) push((mask|pm)>>1);
    }
    // prune dead states once per distinct state (pruning removes only states with no completion)
    for(auto it=nxt.begin(); it!=nxt.end();){ u128 nm=it->first;
      if((LA && !localok(p+1,nm)) || (DEPTH && !dfs(p+1,nm,DEPTH))) it=nxt.erase(it); else ++it; }
    std::swap(cur,nxt); maxst=std::max(maxst,cur.size());
    if(cur.empty()) break;
  }
  auto it=cur.find((u128)0);
  u128 w=0; u64 r[K]={0}; if(it!=cur.end()){w=it->second.w; for(int k=0;k<K;k++) r[k]=it->second.r[k];}
  printf("{\"N\":%d,\"W\":%d,\"max_states\":%zu,\"mod2_128_hi\":%llu,\"mod2_128_lo\":%llu,\"residues\":[",N,W,maxst,(unsigned long long)(u64)(w>>64),(unsigned long long)(u64)w);
  for(int k=0;k<K;k++) printf("%s%llu",k?",":"",(unsigned long long)r[k]); printf("],\"primes\":[");
  for(int k=0;k<K;k++) printf("%s%llu",k?",":"",(unsigned long long)PR[k]); printf("]}\n");
}
