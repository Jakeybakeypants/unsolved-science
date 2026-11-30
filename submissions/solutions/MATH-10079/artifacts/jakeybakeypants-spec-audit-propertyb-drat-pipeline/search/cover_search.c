// Local search for an n-uniform hypergraph with m edges on V vertices that has no proper
// 2-colouring.  State: m distinct n-subsets.  A colouring is "uncovered" when no edge is
// monochromatic in it; the search minimises the number U of uncovered colourings (vertex
// V-1 is fixed to colour 0, so each complementary pair is counted once).  U = 0 would be a
// witness for m(n) <= m; it is only a candidate until property_b_certify.py certifies it.
//
// Step: pick an uncovered colouring, add the edge (out of K sampled inside its colour
// classes) that covers the most weighted uncovered colourings, then delete the edge whose
// removal uncovers the least weight (not the one just added, not a tabu one).  Uncovered
// colourings gain weight while they stay uncovered (a set-cover version of clause weighting).
//
// Build: gcc -O2 -o cover_search cover_search.c
// Run:   ./cover_search n V m seed steps [K=40] [start_file]
// Prints one summary line; writes the best edge set to stdout after it.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static uint64_t rs;
static inline uint64_t rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static int n, V, m, K = 40;
static uint32_t N, lowmask;
static uint8_t *cnt, *xk;      // per colouring: number of monochromatic edges, xor of their slots
static uint16_t *wt;           // per colouring weight
static int32_t *pos; static uint32_t *ulist; static uint32_t U;
static uint32_t edge[256]; static int64_t crit[256]; static long tabu[256];

static inline void uadd(uint32_t c){ pos[c] = U; ulist[U++] = c; }
static inline void udel(uint32_t c){ uint32_t p = pos[c], l = ulist[--U]; ulist[p] = l; pos[l] = p; pos[c] = -1; }

static void put(int slot, uint32_t e){
  edge[slot] = e; crit[slot] = 0;
  uint32_t low = e & lowmask, fr = lowmask & ~low, s = fr;
  int both = !(e >> (V-1) & 1);
  for(;;){
    for(int k = 0; k <= both; k++){
      uint32_t c = k ? (s | low) : s;
      if(cnt[c] == 0){ udel(c); crit[slot] += wt[c]; }
      else if(cnt[c] == 1){ crit[xk[c]] -= wt[c]; }
      cnt[c]++; xk[c] ^= (uint8_t)slot;
    }
    if(!s) break; s = (s-1) & fr;
  }
}
static void take(int slot){
  uint32_t e = edge[slot];
  uint32_t low = e & lowmask, fr = lowmask & ~low, s = fr;
  int both = !(e >> (V-1) & 1);
  for(;;){
    for(int k = 0; k <= both; k++){
      uint32_t c = k ? (s | low) : s;
      cnt[c]--; xk[c] ^= (uint8_t)slot;
      if(cnt[c] == 0){ uadd(c); }
      else if(cnt[c] == 1){ crit[xk[c]] += wt[c]; }
    }
    if(!s) break; s = (s-1) & fr;
  }
  crit[slot] = 0;
}
static inline int mono(uint32_t e, uint32_t c){ uint32_t a = e & c; return a == 0 || a == e; }
static uint32_t randsub(uint32_t cls, int sz){  // random n-subset of the set bits of cls
  int idx[32], k = 0; for(int v = 0; v < V; v++) if(cls >> v & 1) idx[k++] = v;
  uint32_t e = 0;
  for(int i = 0; i < n; i++){ int j = i + rnd() % (sz - i); int t = idx[i]; idx[i] = idx[j]; idx[j] = t; e |= 1u << idx[i]; }
  return e;
}
static int has(uint32_t e){ for(int i = 0; i < m; i++) if(edge[i] == e) return 1; return 0; }

int main(int argc, char **argv){
  if(argc < 6){ fprintf(stderr, "usage: n V m seed steps [K] [start_file]\n"); return 2; }
  n = atoi(argv[1]); V = atoi(argv[2]); m = atoi(argv[3]); rs = 88172645463325252ULL ^ (strtoull(argv[4],0,10) * 0x9E3779B97F4A7C15ULL);
  long steps = atol(argv[5]); if(argc > 6) K = atoi(argv[6]);
  for(int i = 0; i < 20; i++) rnd();
  N = 1u << (V-1); lowmask = N - 1;
  cnt = calloc(N,1); xk = calloc(N,1); wt = malloc(2*(size_t)N); pos = malloc(4*(size_t)N); ulist = malloc(4*(size_t)N);
  for(uint32_t c = 0; c < N; c++){ wt[c] = 1; pos[c] = c; ulist[c] = c; } U = N;
  int have = 0;
  if(argc > 7){ FILE *f = fopen(argv[7],"r"); char line[512];
    while(f && have < m && fgets(line,sizeof line,f)){ uint32_t e = 0; int k = 0; char *p = line;
      while(*p){ if(*p >= '0' && *p <= '9'){ e |= 1u << strtol(p,&p,10); k++; } else p++; }
      if(k == n && !has(e)){ put(have, e); have++; } }
    if(f) fclose(f); }
  for(int i = have; i < m; i++){ uint32_t e; do e = randsub((V == 32) ? ~0u : ((1u << V) - 1), V); while(has(e)); put(i, e); }
  uint32_t best = U; uint32_t beste[256]; memcpy(beste, edge, sizeof edge); long beststep = 0;
  for(int i = 0; i < m; i++) tabu[i] = -1;
  long t; clock_t t0 = clock();
  for(t = 0; t < steps && U > 0; t++){
    uint32_t c = ulist[rnd() % U];
    uint32_t full = c, ones = full, zeros = ((V == 32) ? ~0u : ((1u << V) - 1)) & ~full;
    int s1 = __builtin_popcount(ones), s0 = __builtin_popcount(zeros);
    uint32_t bestE = 0; int64_t bestG = -1;
    uint32_t lim = U < 4000 ? U : 4000;
    for(int k = 0; k < K; k++){
      uint32_t cls; int sz;
      if(s1 < n){ cls = zeros; sz = s0; } else if(s0 < n){ cls = ones; sz = s1; }
      else if(rnd() & 1){ cls = ones; sz = s1; } else { cls = zeros; sz = s0; }
      uint32_t e = randsub(cls, sz); if(has(e)) continue;
      int64_t g = 0;
      if(U <= 4000){ for(uint32_t i = 0; i < U; i++) if(mono(e, ulist[i])) g += wt[ulist[i]]; }
      else { for(uint32_t i = 0; i < lim; i++){ uint32_t d = ulist[rnd() % U]; if(mono(e, d)) g += wt[d]; } }
      if(g > bestG || (g == bestG && (rnd() & 1))){ bestG = g; bestE = e; }
    }
    if(bestG < 0) continue;
    // free a slot: delete the cheapest non-tabu edge, then put the new edge there
    int out = -1; int64_t oc = INT64_MAX;
    for(int i = 0; i < m; i++){ if(tabu[i] > t) continue;
      if(crit[i] < oc || (crit[i] == oc && (rnd() & 1))){ oc = crit[i]; out = i; } }
    if(out < 0) out = rnd() % m;
    take(out); put(out, bestE); tabu[out] = t + 3 + rnd() % 8;
    if(U < best){ best = U; memcpy(beste, edge, sizeof edge); beststep = t; }
    if((t & 63) == 63 && U <= 20000){   // weight the colourings that are still uncovered
      for(uint32_t i = 0; i < U; i++) if(wt[ulist[i]] < 60000) wt[ulist[i]]++;
    }
    if((t & 0xFFFFF) == 0xFFFFF){        // forget weights now and then; recompute crit from scratch
      for(uint32_t d = 0; d < N; d++) wt[d] = 1;
      for(int i = 0; i < m; i++) crit[i] = 0;
      for(uint32_t d = 0; d < N; d++) if(cnt[d] == 1) crit[xk[d]] += 1;
    }
  }
  if(U == 0){ best = 0; memcpy(beste, edge, sizeof edge); beststep = t; }
  printf("# n=%d V=%d m=%d seed=%s steps_done=%ld best_uncovered=%u of %u at_step=%ld cpu_s=%.1f\n",
         n, V, m, argv[4], t, best, N, beststep, (double)(clock()-t0)/CLOCKS_PER_SEC);
  for(int i = 0; i < m; i++){ int f = 1; for(int v = 0; v < V; v++) if(beste[i] >> v & 1){ printf(f ? "%d" : " %d", v); f = 0; } printf("\n"); }
  return 0;
}
