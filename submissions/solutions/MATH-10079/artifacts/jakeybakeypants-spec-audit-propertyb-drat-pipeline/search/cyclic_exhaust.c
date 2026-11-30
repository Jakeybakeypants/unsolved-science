// Exhaustive search over 5-uniform hypergraphs on Z_v that are invariant under rotation
// i -> i+1 (unions of orbits of 5-subsets) and have at most 50 edges.
// Adding an orbit never creates a proper colouring, so it is enough to test every union of
// r = floor(max_edges/v) full orbits, plus the short orbit {0, v/5, 2v/5, 3v/5, 4v/5}+i when 5
// divides v and it still fits.
// A colouring and its rotations/complement are proper together, so only one representative
// per class is kept.  For each orbit a bitset over representatives says "this orbit has no
// monochromatic edge here"; a union is a witness exactly when the AND of its bitsets is 0.
//
// Build: gcc -O2 -o cyclic_exhaust cyclic_exhaust.c      Run: ./cyclic_exhaust v [max_edges=50]
// Output: one JSON line; any witness is printed as edge lines after it (and must then go
// through property_b_certify.py before it means anything).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static int v; static uint32_t full;
static inline uint32_t rot(uint32_t x){ return ((x << 1) | (x >> (v-1))) & full; }
static uint64_t binom[33][6];
static inline uint32_t rank5(const int *a){ // a sorted ascending
  return binom[a[0]][1] + binom[a[1]][2] + binom[a[2]][3] + binom[a[3]][4] + binom[a[4]][5]; }
static int32_t *orb; static int norb; static uint32_t *base; static int *osize;
static uint64_t **P; static size_t W; static uint32_t *reps; static size_t nrep;

static void mark(uint32_t cls, size_t r){ // every 5-subset of cls is monochromatic in rep r
  int idx[32], k = 0; for(int i = 0; i < v; i++) if(cls >> i & 1) idx[k++] = i;
  int a[5];
  for(int i0 = 0; i0 < k; i0++) for(int i1 = i0+1; i1 < k; i1++) for(int i2 = i1+1; i2 < k; i2++)
  for(int i3 = i2+1; i3 < k; i3++) for(int i4 = i3+1; i4 < k; i4++){
    a[0]=idx[i0]; a[1]=idx[i1]; a[2]=idx[i2]; a[3]=idx[i3]; a[4]=idx[i4];
    int o = orb[rank5(a)]; P[o][r >> 6] &= ~(1ULL << (r & 63)); }
}
int main(int argc, char **argv){
  v = atoi(argv[1]); full = (v == 32) ? ~0u : ((1u << v) - 1); clock_t t0 = clock();
  for(int n = 0; n <= 32; n++){ binom[n][0] = 1; for(int k = 1; k <= 5; k++) binom[n][k] = n ? binom[n-1][k-1] + binom[n-1][k] : 0; }
  // orbits of 5-subsets
  uint32_t nsub = binom[v][5]; orb = malloc(4 * (size_t)nsub); memset(orb, 0xff, 4 * (size_t)nsub);
  base = malloc(4 * (size_t)nsub); osize = malloc(sizeof(int) * (size_t)nsub); norb = 0;
  int a[5];
  for(a[4] = 4; a[4] < v; a[4]++) for(a[3] = 3; a[3] < a[4]; a[3]++) for(a[2] = 2; a[2] < a[3]; a[2]++)
  for(a[1] = 1; a[1] < a[2]; a[1]++) for(a[0] = 0; a[0] < a[1]; a[0]++){
    uint32_t rk = rank5(a); if(orb[rk] >= 0) continue;
    uint32_t m = 0; for(int i = 0; i < 5; i++) m |= 1u << a[i];
    uint32_t x = m; int sz = 0;
    do { int b[5], k = 0; for(int i = 0; i < v; i++) if(x >> i & 1) b[k++] = i; orb[rank5(b)] = norb; sz++; x = rot(x); } while(x != m);
    base[norb] = m; osize[norb] = sz; norb++; }
  // colouring representatives: vertex v-1 has colour 0, minimal among rotations of c and of its complement
  size_t cap = 1024; reps = malloc(4 * cap); nrep = 0;
  for(uint32_t c = 0; c < (1u << (v-1)); c++){
    uint32_t x = c, y = full & ~c; int ok = 1;
    for(int i = 0; i < v && ok; i++){ if(x < c || y < c) ok = 0; x = rot(x); y = rot(y); }
    if(ok){ if(nrep == cap){ cap *= 2; reps = realloc(reps, 4 * cap); } reps[nrep++] = c; } }
  W = (nrep + 63) / 64;
  P = malloc(sizeof(uint64_t*) * norb);
  for(int o = 0; o < norb; o++){ P[o] = malloc(8 * W); memset(P[o], 0xff, 8 * W); if(nrep & 63) P[o][W-1] = (1ULL << (nrep & 63)) - 1; }
  for(size_t r = 0; r < nrep; r++){ mark(reps[r], r); mark(full & ~reps[r], r); }
  // full orbits F[], optional short orbit
  int *F = malloc(sizeof(int) * norb), nf = 0, shortorb = -1;
  for(int o = 0; o < norb; o++){ if(osize[o] == v) F[nf++] = o; else shortorb = o; }
  int maxe = argc > 2 ? atoi(argv[2]) : 50;
  int r = maxe / v; int useshort = (shortorb >= 0 && r * v + osize[shortorb] <= maxe);
  uint64_t **lv = malloc(sizeof(uint64_t*) * (r + 2));
  for(int d = 0; d <= r; d++) lv[d] = malloc(8 * W);
  if(useshort) memcpy(lv[0], P[shortorb], 8 * W); else { memset(lv[0], 0xff, 8 * W); if(nrep & 63) lv[0][W-1] = (1ULL << (nrep & 63)) - 1; }
  unsigned long long tested = 0, witnesses = 0; long best = -1; int bw[64], sel[64];
  // depth-first over r-subsets of the full orbits; lv[d] = AND of the first d chosen bitsets
  int d = 0; sel[0] = -1;
  while(d >= 0){
    sel[d]++;
    if(sel[d] > nf - (r - d)){ d--; continue; }
    const uint64_t *q = P[F[sel[d]]], *p = lv[d];
    if(d == r - 1){
      long s = 0; for(size_t w = 0; w < W; w++) s += __builtin_popcountll(p[w] & q[w]);
      tested++; if(best < 0 || s < best){ best = s; memcpy(bw, sel, sizeof(int) * r); } if(!s) witnesses++;
    } else {
      uint64_t *o = lv[d+1]; for(size_t w = 0; w < W; w++) o[w] = p[w] & q[w];
      d++; sel[d] = sel[d-1];
    }
  }
  int edges = r * v + (useshort ? osize[shortorb] : 0);
  printf("{\"v\": %d, \"max_edges\": %d, \"orbits_of_5_subsets\": %d, \"full_orbits\": %d, \"short_orbit_used\": %s, \"full_orbits_per_union\": %d, \"edges_per_union\": %d, "
         "\"colouring_classes\": %zu, \"unions_tested\": %llu, \"witnesses\": %llu, \"fewest_surviving_colouring_classes\": %ld, \"cpu_s\": %.1f}\n",
         v, maxe, norb, nf, useshort ? "true" : "false", r, edges, nrep, tested, witnesses, best, (double)(clock()-t0)/CLOCKS_PER_SEC);
  if(best == 0){ // print the first-found best union as an edge list
    for(int j = -1; j < r; j++){ int o = j < 0 ? (useshort ? shortorb : -1) : F[bw[j]]; if(o < 0) continue;
      uint32_t x = base[o]; for(int t = 0; t < osize[o]; t++){ int f = 1; for(int i = 0; i < v; i++) if(x >> i & 1){ printf(f ? "%d" : " %d", i); f = 0; } printf("\n"); x = rot(x); } } }
  return 0;
}
