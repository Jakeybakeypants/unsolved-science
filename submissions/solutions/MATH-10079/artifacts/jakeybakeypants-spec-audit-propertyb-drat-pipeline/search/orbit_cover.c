// Exhaustive search for a 5-uniform hypergraph with at most B edges and no proper
// 2-colouring among the hypergraphs on N points that are invariant under a given
// permutation group (unions of the group's orbits on 5-subsets).
//
// Colourings fall into classes under the group and colour swap; an orbit "covers" a class
// when one of its edges is monochromatic there.  A witness is a set of orbits, total size
// <= B, covering every class: a weighted set cover.  The search is a complete
// branch-and-bound: take the uncovered class that the fewest orbits cover (static order),
// branch on each orbit that covers it and still fits the budget, and forbid an orbit in the
// later branches once its own branch is finished (so no set of orbits is visited twice).
// "exhausted": true means every invariant hypergraph with <= B edges was ruled out, unless
// "witnesses" > 0.  A witness is only a candidate until property_b_certify.py certifies it.
//
// Build: gcc -O2 -o orbit_cover orbit_cover.c
// Run:   ./orbit_cover B node_limit [cpu_seconds_limit] < group.txt     (group.txt: N, g, then g permutations of 0..N-1)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MAXN 26
static int N, ng, perm[8][MAXN]; static uint32_t full;
static uint64_t binom[33][6];
static inline uint32_t app(int g, uint32_t x){ uint32_t y = 0; while(x){ int i = __builtin_ctz(x); x &= x-1; y |= 1u << perm[g][i]; } return y; }
static inline uint32_t rank5m(uint32_t m){ uint32_t r = 0; int k = 1; while(m){ int i = __builtin_ctz(m); m &= m-1; r += binom[i][k++]; } return r; }
static int32_t *orb; static int norb; static int *osz; static uint32_t **omem;
static uint32_t *reps; static size_t ncls; static size_t Wd;
static uint64_t **cov; static uint32_t *order; static uint32_t *scount;
static int B; static long long nodes, node_limit; static int witnesses, stopped;
static clock_t T0; static double cpu_limit = 1e18;
static uint8_t *excl; static int chosen[64], bestsol[64], bestlen = -1, bestcost;

static void markall(uint32_t cls, size_t r){
  int idx[32], k = 0; for(int i = 0; i < N; i++) if(cls >> i & 1) idx[k++] = i;
  for(int i0 = 0; i0 < k; i0++) for(int i1 = i0+1; i1 < k; i1++) for(int i2 = i1+1; i2 < k; i2++)
  for(int i3 = i2+1; i3 < k; i3++) for(int i4 = i3+1; i4 < k; i4++){
    uint32_t rk = binom[idx[i0]][1] + binom[idx[i1]][2] + binom[idx[i2]][3] + binom[idx[i3]][4] + binom[idx[i4]][5];
    cov[orb[rk]][r >> 6] |= 1ULL << (r & 63); }
}
static void dfs(uint64_t *U, int budget, int depth){
  if(stopped) return;
  if(++nodes > node_limit || ((nodes & 255) == 0 && (double)(clock() - T0) / CLOCKS_PER_SEC > cpu_limit)){ stopped = 1; return; }
  // hardest uncovered class in the static order
  size_t c = (size_t)-1;
  for(size_t i = 0; i < ncls; i++){ uint32_t x = order[i]; if(U[x >> 6] >> (x & 63) & 1){ c = x; break; } }
  if(c == (size_t)-1){
    witnesses++; int cost = B - budget;
    if(bestlen < 0 || cost < bestcost){ bestlen = depth; bestcost = cost; memcpy(bestsol, chosen, sizeof(int) * depth); }
    return; }
  // bound: with every still-allowed orbit that fits, spend the budget in order of
  // (uncovered classes covered) / (edges); if even that fractional packing cannot reach
  // all uncovered classes, no completion exists.
  long need = 0; for(size_t w = 0; w < Wd; w++) need += __builtin_popcountll(U[w]);
  int cand[4096], nc = 0; long gain[4096];
  int *all = malloc(sizeof(int) * norb); long *ag = malloc(sizeof(long) * norb); int na = 0;
  for(int o = 0; o < norb; o++){
    if(excl[o] || osz[o] > budget) continue;
    long s = 0; for(size_t w = 0; w < Wd; w++) s += __builtin_popcountll(U[w] & cov[o][w]);
    if(!s) continue;
    all[na] = o; ag[na] = s; na++;
    if(nc < 4096 && (cov[o][c >> 6] >> (c & 63) & 1)){ cand[nc] = o; gain[nc] = s * 64 / osz[o]; nc++; } }
  // fractional knapsack over all[] by ratio ag/osz (selection without full sort: repeated max is fine for small na)
  { long got = 0; int left = budget; uint8_t *used = calloc(na ? na : 1, 1);
    while(left > 0 && got < need){ int bi = -1; for(int i = 0; i < na; i++) if(!used[i] && (bi < 0 || ag[i] * osz[all[bi]] > ag[bi] * osz[all[i]])) bi = i;
      if(bi < 0) break;
      used[bi] = 1;
      if(osz[all[bi]] <= left){ got += ag[bi]; left -= osz[all[bi]]; } else { got += (ag[bi] * left + osz[all[bi]] - 1) / osz[all[bi]]; left = 0; } }
    free(used); free(all); free(ag);
    if(got < need) return; }
  for(int i = 1; i < nc; i++){ int o = cand[i]; long g = gain[i]; int j = i; while(j > 0 && gain[j-1] < g){ cand[j] = cand[j-1]; gain[j] = gain[j-1]; j--; } cand[j] = o; gain[j] = g; }
  uint64_t *U2 = malloc(8 * Wd);
  int done = 0;
  for(int i = 0; i < nc && !stopped; i++){
    int o = cand[i];
    for(size_t w = 0; w < Wd; w++) U2[w] = U[w] & ~cov[o][w];
    chosen[depth] = o; dfs(U2, budget - osz[o], depth + 1);
    excl[o] = 1; done = i + 1; }
  for(int i = 0; i < done; i++) excl[cand[i]] = 0;
  free(U2);
}
static int cmp(const void *a, const void *b){ uint32_t x = *(const uint32_t*)a, y = *(const uint32_t*)b;
  return scount[x] < scount[y] ? -1 : scount[x] > scount[y] ? 1 : (x < y ? -1 : x > y); }

int main(int argc, char **argv){
  B = atoi(argv[1]); node_limit = atoll(argv[2]); clock_t t0 = clock(); T0 = t0; if(argc > 3) cpu_limit = atof(argv[3]);
  if(scanf("%d %d", &N, &ng) != 2 || N > MAXN || ng > 7) return 2;
  for(int g = 0; g < ng; g++) for(int i = 0; i < N; i++) if(scanf("%d", &perm[g][i]) != 1) return 2;
  full = (1u << N) - 1;
  for(int n = 0; n <= 32; n++){ binom[n][0] = 1; for(int k = 1; k <= 5; k++) binom[n][k] = n ? binom[n-1][k-1] + binom[n-1][k] : 0; }
  uint32_t nsub = binom[N][5]; orb = malloc(4 * (size_t)nsub); memset(orb, 0xff, 4 * (size_t)nsub);
  osz = malloc(sizeof(int) * nsub); omem = malloc(sizeof(uint32_t*) * nsub);
  uint32_t *queue = malloc(4 * (size_t)nsub); norb = 0;
  for(uint32_t m = 31; m <= full; ){
    if(orb[rank5m(m)] < 0){ size_t h = 0, t = 0; queue[t++] = m; orb[rank5m(m)] = norb;
      while(h < t){ uint32_t x = queue[h++]; for(int g = 0; g < ng; g++){ uint32_t y = app(g, x); uint32_t rk = rank5m(y); if(orb[rk] < 0){ orb[rk] = norb; queue[t++] = y; } } }
      osz[norb] = (int)t; omem[norb] = malloc(4 * t); memcpy(omem[norb], queue, 4 * t); norb++; }
    uint32_t c = m & -m, r = m + c; m = (((r ^ m) >> 2) / c) | r;   // next 5-subset
  }
  // classes of colourings under the group and colour swap
  size_t tot = (size_t)1 << N; uint8_t *seen = calloc(tot / 8 + 1, 1);
  size_t cap = 1 << 16; reps = malloc(4 * cap); ncls = 0;
  size_t qcap = 1 << 16; uint32_t *q = malloc(4 * qcap);
  for(uint32_t c = 0; ; c++){
    if(!(seen[c >> 3] >> (c & 7) & 1)){
      if(ncls == cap){ cap *= 2; reps = realloc(reps, 4 * cap); } reps[ncls++] = c;
      size_t h = 0, t = 0; q[t++] = c; seen[c >> 3] |= 1 << (c & 7);
      while(h < t){ uint32_t x = q[h++];
        for(int g = 0; g <= ng; g++){ uint32_t y = g < ng ? app(g, x) : (full & ~x);
          if(!(seen[y >> 3] >> (y & 7) & 1)){ seen[y >> 3] |= 1 << (y & 7); if(t == qcap){ qcap *= 2; q = realloc(q, 4 * qcap); } q[t++] = y; } } } }
    if(c == full) break; }
  Wd = (ncls + 63) / 64;
  cov = malloc(sizeof(uint64_t*) * norb); for(int o = 0; o < norb; o++) cov[o] = calloc(Wd, 8);
  for(size_t r = 0; r < ncls; r++){ markall(reps[r], r); markall(full & ~reps[r], r); }
  scount = calloc(ncls, 4); order = malloc(4 * ncls);
  for(int o = 0; o < norb; o++) if(osz[o] <= B) for(size_t r = 0; r < ncls; r++) if(cov[o][r >> 6] >> (r & 63) & 1) scount[r]++;
  for(size_t r = 0; r < ncls; r++) order[r] = (uint32_t)r;
  qsort(order, ncls, 4, cmp);
  excl = calloc(norb, 1);
  uint64_t *U = malloc(8 * Wd); memset(U, 0xff, 8 * Wd); if(ncls & 63) U[Wd-1] = (1ULL << (ncls & 63)) - 1;
  dfs(U, B, 0);
  printf("{\"points\": %d, \"budget_edges\": %d, \"orbits_of_5_subsets\": %d, \"colouring_classes\": %zu, \"fewest_orbits_covering_a_class\": %u, "
         "\"nodes\": %lld, \"exhausted\": %s, \"witnesses\": %d, \"best_witness_edges\": %d, \"cpu_s\": %.1f}\n",
         N, B, norb, ncls, scount[order[0]], nodes, stopped ? "false" : "true", witnesses, bestlen < 0 ? -1 : bestcost, (double)(clock()-t0)/CLOCKS_PER_SEC);
  if(bestlen >= 0) for(int j = 0; j < bestlen; j++) for(int t = 0; t < osz[bestsol[j]]; t++){
    uint32_t x = omem[bestsol[j]][t]; int f = 1; for(int i = 0; i < N; i++) if(x >> i & 1){ printf(f ? "%d" : " %d", i); f = 0; } printf("\n"); }
  return 0;
}
