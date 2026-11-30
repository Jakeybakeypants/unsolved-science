// Exchange neighbourhood of a known witness.  Input: an n-uniform hypergraph H with m <= 64
// edges and no proper 2-colouring.  Question, for a given k: is there a set R of k edges
// of H and a set F of k-1 new n-subsets of the SAME vertex set such that (H minus R) plus F
// still has no proper 2-colouring?  That would be a witness with m-1 edges.
//
// Exact method.  For every colouring c let M(c) be the set of edges of H monochromatic in c
// (never empty).  After removing R the proper colourings are exactly P(R) = {c : M(c) is a
// subset of R}.  F must put a monochromatic edge into each of them.  The colourings are
// indexed by M(c), so P(R) is read off from the at most 2^k - 1 non-empty subsets of R.
// Covering P(R) with k-1 edges is decided by a complete search: each new edge is kept as
// the vertex set X it still may be chosen from (the intersection of one colour class from
// each colouring it has to cover, |X| >= n); every colouring joins one of the existing
// X's on one of its two colour classes or opens a new one.
//
// Build: gcc -O2 -o exchange exchange.c       Run: ./exchange n k edges.txt [node_cap_per_R]
// Prints a JSON line; a hit is printed as "R: ..." / "X: ..." lines and still has to be
// rebuilt and certified with property_b_certify.py.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static int n, N, m, K; static uint32_t full, edge[64];
static uint64_t *mono;                       // per colouring (last vertex colour 0)
static uint64_t *hkey; static uint32_t *hhead, *nxt; static uint32_t hsize;   // mono-set -> chain of colourings
static uint32_t *Q; static int q; static uint32_t X[64]; static int ng;
static long long nodes, cap, capped;
static inline uint32_t hfind(uint64_t key){ uint32_t h = (uint32_t)((key * 0x9E3779B97F4A7C15ULL) >> 40) & (hsize - 1);
  while(hkey[h] && hkey[h] != key) h = (h + 1) & (hsize - 1);
  return h; }
static int place(int i){
  if(i == q) return 1;
  if(++nodes > cap) return 0;
  uint32_t ones = Q[i], zeros = full & ~Q[i];
  for(int g = 0; g < ng; g++) if((X[g] & ones) == X[g] || (X[g] & zeros) == X[g]) return place(i + 1);   // already covered
  for(int g = 0; g < ng; g++){ uint32_t old = X[g];
    for(int s = 0; s < 2; s++){ uint32_t y = old & (s ? zeros : ones);
      if(__builtin_popcount(y) >= n){ X[g] = y; if(place(i + 1)) return 1; X[g] = old; } } }
  if(ng < K - 1){ for(int s = 0; s < 2; s++){ uint32_t y = s ? zeros : ones;
      if(__builtin_popcount(y) >= n){ X[ng++] = y; if(place(i + 1)) return 1; ng--; } } }
  return 0;
}
int main(int argc, char **argv){
  n = atoi(argv[1]); K = atoi(argv[2]); cap = argc > 4 ? atoll(argv[4]) : 2000000; clock_t t0 = clock();
  FILE *f = fopen(argv[3], "r"); char line[512]; m = 0; N = 0;
  while(fgets(line, sizeof line, f)){ uint32_t e = 0; int k = 0; char *p = line;
    while(*p){ if(*p >= '0' && *p <= '9'){ int v = strtol(p, &p, 10); e |= 1u << v; if(v + 1 > N) N = v + 1; k++; } else p++; }
    if(k == n) edge[m++] = e; }
  fclose(f); full = (1u << N) - 1; uint32_t NC = 1u << (N - 1);
  mono = malloc(8 * (size_t)NC); nxt = malloc(4 * (size_t)NC); Q = malloc(4 * (size_t)NC);
  hsize = 1; while(hsize < 4 * NC) hsize <<= 1; hkey = calloc(hsize, 8); hhead = malloc(4 * (size_t)hsize); memset(hhead, 0xff, 4 * (size_t)hsize);
  long hist[8] = {0};
  for(uint32_t c = 0; c < NC; c++){ uint64_t M = 0;
    for(int j = 0; j < m; j++){ uint32_t a = c & edge[j]; if(a == 0 || a == edge[j]) M |= 1ULL << j; }
    mono[c] = M; int pc = __builtin_popcountll(M); hist[pc > 7 ? 7 : pc]++;
    if(!M){ printf("{\"error\": \"input hypergraph has a proper 2-colouring\"}\n"); return 1; }
    if(pc <= K){ uint32_t h = hfind(M); hkey[h] = M; nxt[c] = hhead[h]; hhead[h] = c; } }
  unsigned long long tested = 0, hits = 0, emptyP = 0; long maxq = 0; double sumq = 0;
  int idx[16]; for(int i = 0; i < K; i++) idx[i] = i;
  for(;;){
    uint64_t R = 0; for(int i = 0; i < K; i++) R |= 1ULL << idx[i];
    q = 0;
    for(uint64_t S = R; S; S = (S - 1) & R){ uint32_t h = hfind(S); if(hkey[h] == S) for(uint32_t c = hhead[h]; c != 0xffffffffu; c = nxt[c]) Q[q++] = c; }
    tested++; sumq += q; if(q > maxq) maxq = q; if(!q) emptyP++;
    ng = 0; nodes = 0;
    int ok = place(0);
    if(nodes > cap) capped++;
    if(ok){ hits++; if(hits <= 3){ printf("R:"); for(int i = 0; i < K; i++) printf(" %d", idx[i]); printf("\n");
        for(int g = 0; g < ng; g++){ printf("X:"); for(int v = 0; v < N; v++) if(X[g] >> v & 1) printf(" %d", v); printf("\n"); } } }
    int i = K - 1; while(i >= 0 && idx[i] == m - K + i) i--;
    if(i < 0) break; idx[i]++; for(int j = i + 1; j < K; j++) idx[j] = idx[j-1] + 1;
  }
  printf("{\"n\": %d, \"vertices\": %d, \"edges\": %d, \"k_removed\": %d, \"k_minus_1_added\": %d, \"removal_sets_tested\": %llu, "
         "\"hits\": %llu, \"undecided_node_cap\": %lld, \"mean_colourings_to_cover\": %.1f, \"max_colourings_to_cover\": %ld, "
         "\"colourings_by_number_of_mono_edges_1_to_6\": [%ld, %ld, %ld, %ld, %ld, %ld], \"cpu_s\": %.1f}\n",
         n, N, m, K, K - 1, tested, hits, capped, sumq / tested, maxq, hist[1], hist[2], hist[3], hist[4], hist[5], hist[6], (double)(clock()-t0)/CLOCKS_PER_SEC);
  return 0;
}
