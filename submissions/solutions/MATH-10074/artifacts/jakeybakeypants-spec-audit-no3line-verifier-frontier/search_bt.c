/* Randomised backtracking search for 2n-point no-three-in-line
 * configurations (MATH-10074), restricted to Flammenkamp's symmetry classes
 *   even n: rot4 (quarter-turn symmetric),
 *   odd  n: rct4 (quarter-turn symmetric except on the long diagonals,
 *                 where only the half turn is required).
 * A "block" is a set of points chosen together (a quarter-turn orbit, or a
 * half-turn pair on a long diagonal for odd n).
 * Search: pick the row class with the least slack, branch on its available
 * blocks in random order ("in", then "out"); choosing a block forbids every
 * block that has a point on a line through two chosen points, and every
 * block that would overfill a row; fail as soon as some row cannot reach two
 * points. Restarts with a growing node limit.
 * Usage: search_bt N SEED MAX_NODES MAX_CPU_SECONDS [FIRST_NODE_LIMIT]
 *   The search stops after MAX_NODES search nodes in total (deterministic
 *   for a given seed) or MAX_CPU_SECONDS of CPU time, whichever is first.
 *   FIRST_NODE_LIMIT (default 20000) is the node limit of the first restart;
 *   it grows by a quarter at every restart. FIRST_NODE_LIMIT = 0 means: no
 *   restarts, enumerate the whole class and print "COUNT n number".
 * Output: "SOLUTION n x y x y ..." or, when none was found,
 *   "PARTIAL n k x y ..." (the largest partial placement met, k points).
 *   Neither line is a claim: verify_no3.py decides.
 *   SIGTERM or SIGINT stops the search the same way as a limit.
 *   With NO3_PROGRESS set in the environment, every new largest partial
 *   placement and a heartbeat every 200 restarts go to stderr.
 * Exit 0 if a configuration was printed (or the enumeration finished),
 * 3 if a limit was hit, 4 if the class was exhausted without a solution.
 * Build: cc -O2 -o search_bt search_bt.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <signal.h>
#define MAXN 100
#define MAXB (MAXN * MAXN / 4 + MAXN)
#define MAXC (MAXN / 2 + 1)

static int n, m, nb, nc;
static int bx[MAXB][4], by[MAXB][4], bnp[MAXB];
static int blk[MAXN][MAXN];
static int bcls[MAXB][3], bw[MAXB][3], bnc[MAXB];      /* row classes a block touches */
static int *clist[MAXC], clen[MAXC];
static int state[MAXB];                                 /* 0 free, 1 chosen, 2 forbidden */
static int need[MAXC], avail[MAXC];
static int cx[2 * MAXN + 8], cy[2 * MAXN + 8], K;
static int trail[4 * MAXB], tlen;                       /* forbidden blocks, in order */
static int failed;
static long long nodes, node_limit;
static int G[MAXN + 1][MAXN + 1];
static unsigned long long rng;
static clock_t t_end, t_start;
static int progress;
static int timeup;
static long long max_total, total_nodes;
static int enumerate_all;
static long long found;                                 /* configurations counted when enumerating */
static int best_k, best_x[2 * MAXN + 8], best_y[2 * MAXN + 8];   /* largest partial placement */

static volatile sig_atomic_t stop_requested;
static void on_term(int sig) { (void)sig; stop_requested = 1; }

static unsigned rnd(void) {
    rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17;
    return (unsigned)(rng >> 16);
}
static int igcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }

static void forbid(int b) {
    state[b] = 2;
    trail[tlen++] = b;
    for (int i = 0; i < bnc[b]; i++) {
        int r = bcls[b][i];
        avail[r] -= bw[b][i];
        if (avail[r] < need[r]) failed = 1;
    }
}
static void undo_to(int mark) {
    while (tlen > mark) {
        int b = trail[--tlen];
        state[b] = 0;
        for (int i = 0; i < bnc[b]; i++) avail[bcls[b][i]] += bw[b][i];
    }
}
/* walk the whole grid line through (px,py),(qx,qy); forbid free blocks on it */
static void walk(int px, int py, int qx, int qy) {
    int dx = qx - px, dy = qy - py;
    int g = G[abs(dx)][abs(dy)];
    dx /= g; dy /= g;
    int x = px, y = py;
    while (x - dx >= 0 && x - dx < n && y - dy >= 0 && y - dy < n) { x -= dx; y -= dy; }
    for (; x >= 0 && x < n && y >= 0 && y < n; x += dx, y += dy) {
        if ((x == px && y == py) || (x == qx && y == qy)) continue;
        int b = blk[x][y];
        if (b < 0) continue;
        if (state[b] == 0) forbid(b);
        else if (state[b] == 1) failed = 1;             /* a third chosen point */
    }
}
/* returns 1 on success; on failure the caller must unchoose and undo */
static int choose(int b) {
    state[b] = 1;
    int K0 = K;
    for (int i = 0; i < bnc[b]; i++) {
        int r = bcls[b][i];
        if (bw[b][i] > need[r]) failed = 1;
        need[r] -= bw[b][i];
        avail[r] -= bw[b][i];
    }
    for (int i = 0; i < bnp[b]; i++) { cx[K] = bx[b][i]; cy[K] = by[b][i]; K++; }
    if (failed) return 0;
    for (int i = K0; i < K && !failed; i++)
        for (int j = 0; j < i && !failed; j++)
            walk(cx[i], cy[i], cx[j], cy[j]);
    if (failed) return 0;
    for (int i = 0; i < bnc[b] && !failed; i++) {
        int r = bcls[b][i];
        if (need[r] >= 2) continue;
        for (int k = 0; k < clen[r] && !failed; k++) {
            int c = clist[r][k];
            if (state[c] != 0) continue;
            if (need[r] == 0) forbid(c);
            else {                                      /* need 1: no block that adds 2 */
                for (int t = 0; t < bnc[c]; t++)
                    if (bcls[c][t] == r && bw[c][t] > 1) { forbid(c); break; }
            }
        }
    }
    return !failed;
}
static void unchoose(int b) {
    state[b] = 0;
    for (int i = 0; i < bnc[b]; i++) {
        need[bcls[b][i]] += bw[b][i];
        avail[bcls[b][i]] += bw[b][i];
    }
    K -= bnp[b];
}
static int solve(void) {
    if (++nodes > node_limit) return -1;
    if (total_nodes + nodes > max_total) { timeup = 1; return -1; }
    if ((nodes & 1023) == 0 && (stop_requested || clock() > t_end)) { timeup = 1; return -1; }
    int best = -1, bestslack = 1 << 30, ties = 0;
    for (int r = 0; r < nc; r++) {
        if (need[r] == 0) continue;
        int slack = (avail[r] - need[r]) * 2 / need[r];
        if (slack < bestslack) { bestslack = slack; best = r; ties = 1; }
        else if (slack == bestslack && rnd() % (++ties) == 0) best = r;
    }
    if (K > best_k) {
        best_k = K; memcpy(best_x, cx, sizeof(int) * K); memcpy(best_y, cy, sizeof(int) * K);
        if (progress) {                                 /* survives a killed run */
            fprintf(stderr, "PROGRESS nodes=%lld cpu=%.1f PARTIAL %d %d", total_nodes + nodes,
                    (double)(clock() - t_start) / CLOCKS_PER_SEC, n, K);
            for (int i = 0; i < K; i++) fprintf(stderr, " %d %d", cx[i], cy[i]);
            fprintf(stderr, "\n"); fflush(stderr);
        }
    }
    if (best < 0) {                                     /* every row holds two points */
        if (!enumerate_all) return 1;
        found++;
        return 0;
    }
    int cand[MAXN * 2 + 8], nk = 0;
    for (int k = 0; k < clen[best]; k++)
        if (state[clist[best][k]] == 0) cand[nk++] = clist[best][k];
    for (int i = nk - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = cand[i]; cand[i] = cand[j]; cand[j] = t; }
    int mark = tlen;
    for (int i = 0; i < nk; i++) {
        int b = cand[i];
        if (state[b] != 0) continue;                    /* forbidden as an earlier sibling */
        int inner = tlen;
        failed = 0;
        if (choose(b)) {
            int r = solve();
            if (r != 0) return r;                       /* solution or limit: keep the state */
        }
        unchoose(b);
        undo_to(inner);
        failed = 0;
        forbid(b);                                      /* "out" branch */
        if (failed) break;
    }
    failed = 0;
    undo_to(mark);
    return 0;
}

static void add_block(int npts, int *xs, int *ys) {
    int b = nb++;
    bnp[b] = npts;
    for (int i = 0; i < npts; i++) { bx[b][i] = xs[i]; by[b][i] = ys[i]; blk[xs[i]][ys[i]] = b; }
    bnc[b] = 0;
    for (int r = 0; r < nc; r++) {
        int w = 0;
        for (int i = 0; i < npts; i++) if (ys[i] == r) w++;
        if (w) { bcls[b][bnc[b]] = r; bw[b][bnc[b]] = w; bnc[b]++; }
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: search_bt N SEED MAX_NODES MAX_CPU_SECONDS [FIRST_NODE_LIMIT]\n"); return 2; }
    n = atoi(argv[1]);
    unsigned long long seed = strtoull(argv[2], 0, 10);
    max_total = atoll(argv[3]);
    double maxsec = atof(argv[4]);
    long long first_limit = argc > 5 ? atoll(argv[5]) : 20000;
    enumerate_all = (first_limit == 0);
    if (enumerate_all) first_limit = (long long)4e18;
    if (n < 2 || n > MAXN) return 2;
    m = n / 2;
    nc = (n + 1) / 2;
    for (int a = 0; a <= MAXN; a++) for (int b = 0; b <= MAXN; b++) G[a][b] = igcd(a, b);
    memset(blk, -1, sizeof blk);
    for (int x = 0; x < m; x++)
        for (int y = 0; y < nc; y++) {
            int xs[4], ys[4];
            xs[0] = x; ys[0] = y;
            for (int i = 1; i < 4; i++) { xs[i] = n - 1 - ys[i - 1]; ys[i] = xs[i - 1]; }
            if ((n & 1) && x == y) {
                int px[2] = { xs[0], xs[2] }, py[2] = { ys[0], ys[2] };
                int qx[2] = { xs[1], xs[3] }, qy[2] = { ys[1], ys[3] };
                add_block(2, px, py);
                add_block(2, qx, qy);
            } else add_block(4, xs, ys);
        }
    for (int r = 0; r < nc; r++) {
        clen[r] = 0;
        for (int b = 0; b < nb; b++) for (int i = 0; i < bnc[b]; i++) if (bcls[b][i] == r) clen[r]++;
        clist[r] = malloc(sizeof(int) * (clen[r] + 1));
        clen[r] = 0;
        for (int b = 0; b < nb; b++) for (int i = 0; i < bnc[b]; i++) if (bcls[b][i] == r) clist[r][clen[r]++] = b;
    }
    signal(SIGTERM, on_term);                           /* stop cleanly, still print the partial */
    signal(SIGINT, on_term);
    clock_t t0 = clock();
    t_start = t0;
    progress = getenv("NO3_PROGRESS") != NULL;
    t_end = t0 + (clock_t)(maxsec * CLOCKS_PER_SEC);
    int restarts = 0, res = 0;
    node_limit = first_limit;
    for (;;) {
        rng = (seed + 1) * 0x9E3779B97F4A7C15ULL + (unsigned long long)restarts * 0xD1B54A32D192ED03ULL + 1;
        for (int i = 0; i < 8; i++) rnd();
        memset(state, 0, sizeof(int) * nb);
        K = 0; tlen = 0; failed = 0; nodes = 0;
        for (int r = 0; r < nc; r++) {
            need[r] = 2; avail[r] = 0;
            for (int k = 0; k < clen[r]; k++) {
                int b = clist[r][k];
                for (int i = 0; i < bnc[b]; i++) if (bcls[b][i] == r) avail[r] += bw[b][i];
            }
        }
        res = solve();
        total_nodes += nodes;
        restarts++;
        if (res == 1 || res == 0 || timeup) break;
        if (progress && restarts % 200 == 0) {
            fprintf(stderr, "HEARTBEAT restarts=%d nodes=%lld cpu=%.1f best=%d\n", restarts, total_nodes,
                    (double)(clock() - t0) / CLOCKS_PER_SEC, best_k);
            fflush(stderr);
        }
        node_limit += node_limit / 4;                   /* limit hit: restart, longer */
    }
    double cpu = (double)(clock() - t0) / CLOCKS_PER_SEC;
    fprintf(stderr, "n=%d class=%s seed=%llu restarts=%d nodes=%lld cpu=%.2f result=%s\n",
            n, (n & 1) ? "rct4" : "rot4", seed, restarts, total_nodes, cpu,
            res == 1 ? "found" : (res == 0 ? "exhausted" : "timeout"));
    if (enumerate_all) { printf("COUNT %d %lld\n", n, found); return res == 0 ? 0 : 3; }
    if (res != 1) {
        printf("PARTIAL %d %d", n, best_k);
        for (int i = 0; i < best_k; i++) printf(" %d %d", best_x[i], best_y[i]);
        printf("\n");
    }
    if (res == 1) {
        printf("SOLUTION %d", n);
        for (int i = 0; i < K; i++) printf(" %d %d", cx[i], cy[i]);
        printf("\n");
        return 0;
    }
    return res == 0 ? 4 : 3;
}
