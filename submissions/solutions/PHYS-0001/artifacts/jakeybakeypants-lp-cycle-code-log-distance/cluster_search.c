/* Reused from the PHYS-0001 submission jakeybakeypants-m3-weight6-rate-barrier (same author handle).
 * The search routine search() is unchanged. Changes for this submission: larger array limits, and a new
 * main() that loops over every root and over increasing weight W with a time limit (see main()).
 * Original header follows; its input format is replaced by the one documented at main().
 *
 * Exhaustive "connected cluster" search for low-weight logical operators of a CSS code.
 *
 * Build: cc -O3 -o cluster_search cluster_search.c   (m3_evidence.py does this itself)
 * Usage: cluster_search problem.txt [stop_at_first=0] [use_cover_bound=1]
 *
 * Input (text file): n mc k W root nforb jobs jobid splitdepth
 *                    mc lines: deg q_1 ... q_deg        (checks the operator must satisfy)
 *                    k  lines: deg q_1 ... q_deg        (test vectors: x in the kernel is a
 *                                                        stabilizer iff it has even overlap with all)
 *                    1  line : nforb qubits that are excluded from the start
 * Searches every x with: root in supp(x), |x| <= W, all checks even, grown from the root by
 * repeatedly picking one violated check and branching on which of its unused qubits joins x.
 * Qubits tried earlier at a branch point are excluded in later siblings, so no support is
 * visited twice. A branch stops at the first zero syndrome: a minimum-weight logical has no
 * proper nonempty sub-support with zero syndrome (it would split into two lighter kernel
 * vectors, one of them a logical), so every minimum-weight logical through the root is reached.
 * Output: one JSON line with node count, number of zero-syndrome supports, and the lightest
 * logical found (or null: then no logical of weight <= W contains the root).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 16384
#define MAXDEG 16
#define MAXK 4096
static int n, mc, k, W, root, jobs, jobid, splitdepth;
static int cdeg[MAXN], cq[MAXN][MAXDEG];
static int qdeg[MAXN], qc[MAXN][MAXDEG];
static int maxqdeg;
static uint64_t tv[MAXK][MAXN / 64];   /* test vectors as bitsets */
static int ktest;
static unsigned char inY[MAXN], synd[MAXN];
static int forb[MAXN];
static int unsat[MAXN], upos[MAXN], nunsat;
static int stack[MAXN], size;
static uint64_t nodes, zero_syndrome, logicals_found, split_counter;
static int best = -1; static int bestsupp[MAXN];
static int stop_at_first, use_cover_bound = 1;
static int cov[MAXN], touched[MAXN];

static inline void flip_check(int c) {
    if (synd[c]) { int p = upos[c], last = unsat[--nunsat]; unsat[p] = last; upos[last] = p; synd[c] = 0; }
    else { synd[c] = 1; upos[c] = nunsat; unsat[nunsat++] = c; }
}
static inline void toggle(int q) { for (int i = 0; i < qdeg[q]; i++) flip_check(qc[q][i]); }

static int is_logical(void) {
    for (int t = 0; t < ktest; t++) {
        int par = 0;
        for (int i = 0; i < size; i++) { int q = stack[i]; par ^= (int)((tv[t][q >> 6] >> (q & 63)) & 1); }
        if (par) return 1;
    }
    return 0;
}

#include <time.h>
static double tlimit; static int timed_out; static clock_t t_start;
static void search(int depth) {
    nodes++;
    if (timed_out) return;
    if ((nodes & 0xFFFFF) == 0 && tlimit > 0 && (double)(clock() - t_start) / CLOCKS_PER_SEC > tlimit) { timed_out = 1; return; }
    if (nunsat == 0) {
        zero_syndrome++;
        if (is_logical()) {
            logicals_found++;
            if (best < 0 || size < best) { best = size; memcpy(bestsupp, stack, sizeof(int) * size); }
        }
        return;
    }
    if (stop_at_first && best >= 0) return;
    if (size >= W) return;
    if (nunsat > maxqdeg * (W - size)) return;
    /* pick the violated check with the fewest usable qubits (ties: lowest index, so the
       search tree does not depend on the pruning); count, for every usable qubit,
       how many violated checks it touches (cov) */
    int bc = -1, bn = 1 << 30, ntouched = 0, dead = 0;
    for (int i = 0; i < nunsat; i++) {
        int c = unsat[i], a = 0;
        for (int j = 0; j < cdeg[c]; j++) {
            int q = cq[c][j];
            if (!inY[q] && !forb[q]) { a++; if (cov[q]++ == 0) touched[ntouched++] = q; }
        }
        if (a == 0) dead = 1;
        if (a < bn || (a == bn && c < bc)) { bn = a; bc = c; }
    }
    /* every violated check needs at least one more qubit, and r more qubits touch at most the
       sum of the r largest cov values: a lower bound on the qubits still needed */
    int hist[MAXDEG + 1]; for (int v = 0; v <= maxqdeg; v++) hist[v] = 0;
    for (int i = 0; i < ntouched; i++) { hist[cov[touched[i]]]++; cov[touched[i]] = 0; }
    if (dead) return;
    if (use_cover_bound) {
        int need = nunsat, r = 0;
        for (int v = maxqdeg; v >= 1 && need > 0; v--) {
            int take = (need + v - 1) / v; if (take > hist[v]) take = hist[v];
            r += take; need -= take * v;
        }
        if (need > 0 || r > W - size) return;
    }
    if (depth == splitdepth) { if ((int)(split_counter++ % (uint64_t)jobs) != jobid) return; }
    int tried[MAXDEG], nt = 0;
    for (int j = 0; j < cdeg[bc]; j++) {
        int q = cq[bc][j];
        if (inY[q] || forb[q]) continue;
        inY[q] = 1; stack[size++] = q; toggle(q);
        search(depth + 1);
        toggle(q); size--; inY[q] = 0;
        forb[q]++; tried[nt++] = q;
    }
    for (int i = 0; i < nt; i++) forb[tried[i]]--;
}

/* Usage: cluster_search problem.txt [time_limit_seconds=0 (none)] [Wmin=1]
 * Input: "n mc k Wmax", then mc lines "deg q_1 .. q_deg" (checks the operator must satisfy), then
 * k lines "deg q_1 .. q_deg" (test vectors: a kernel vector is a stabilizer iff it has even overlap with all).
 * For W = Wmin, Wmin+1, ..., Wmax: for every root r = 0..n-1, search all supports of weight <= W that
 * contain r and none of 0..r-1. Every nonempty support has a smallest qubit, so this covers all supports.
 * Stops at the first W with a logical, or at the time limit (completed_W = last W fully searched with no
 * logical found). A reported min_logical_weight is always a real logical operator (an upper bound); it is
 * the exact minimum when timed_out is false and Wmin = 1 (all smaller W were completed with none). */
int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: cluster_search problem.txt [time_limit] [Wmin]\n"); return 2; }
    FILE *f = fopen(argv[1], "r"); if (!f) { perror("open"); return 2; }
    tlimit = argc > 2 ? atof(argv[2]) : 0;
    int Wmin = argc > 3 ? atoi(argv[3]) : 1, Wmax;
    if (fscanf(f, "%d %d %d %d", &n, &mc, &k, &Wmax) != 4) return 2;
    if (n > MAXN || mc > MAXN || k > MAXK) { fprintf(stderr, "too large\n"); return 2; }
    for (int c = 0; c < mc; c++) {
        if (fscanf(f, "%d", &cdeg[c]) != 1 || cdeg[c] > MAXDEG) return 2;
        for (int j = 0; j < cdeg[c]; j++) {
            int q; if (fscanf(f, "%d", &q) != 1) return 2;
            cq[c][j] = q; if (qdeg[q] >= MAXDEG) return 2; qc[q][qdeg[q]++] = c;
        }
    }
    for (int q = 0; q < n; q++) if (qdeg[q] > maxqdeg) maxqdeg = qdeg[q];
    ktest = k;
    for (int t = 0; t < k; t++) {
        int d; if (fscanf(f, "%d", &d) != 1) return 2;
        for (int j = 0; j < d; j++) { int q; if (fscanf(f, "%d", &q) != 1) return 2; tv[t][q >> 6] |= 1ULL << (q & 63); }
    }
    fclose(f);
    jobs = 1; jobid = 0; splitdepth = -1; stop_at_first = 0; use_cover_bound = 1;
    t_start = clock();
    int completed = Wmin - 1;
    for (W = Wmin; W <= Wmax && best < 0 && !timed_out; W++) {
        memset(forb, 0, sizeof(int) * n);
        for (root = 0; root < n && !timed_out; root++) {
            size = 0; nunsat = 0;
            inY[root] = 1; stack[size++] = root; toggle(root); search(0);
            toggle(root); inY[root] = 0; size = 0;
            forb[root]++;
        }
        if (!timed_out) completed = W;
    }
    printf("{\"n\": %d, \"Wmin\": %d, \"Wmax\": %d, \"completed_W\": %d, \"timed_out\": %s, \"nodes\": %llu, \"zero_syndrome_supports\": %llu, \"min_logical_weight\": ",
           n, Wmin, Wmax, completed, timed_out ? "true" : "false", (unsigned long long)nodes, (unsigned long long)zero_syndrome);
    if (best < 0) printf("null, \"support\": null}\n");
    else { printf("%d, \"support\": [", best); for (int i = 0; i < best; i++) printf("%s%d", i ? ", " : "", bestsupp[i]); printf("]}\n"); }
    return 0;
}
