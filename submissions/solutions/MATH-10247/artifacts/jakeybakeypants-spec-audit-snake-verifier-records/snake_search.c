/* snake_search.c - local-search helpers for the snake-in-the-box record attempt (MATH-10247).
 *
 *   gcc -O2 -o snake_search snake_search.c
 *
 * Nothing printed by this program is a proof: every sequence it writes is re-checked by
 * verify_snake.py (pure integer arithmetic) before a length is reported anywhere.
 *
 * Modes (all deterministic: node limits and a fixed PRNG seed, no clocks):
 *   window IN OUT W STRIDE NODELIMIT   re-route every window of W edges exactly (snake or coil)
 *   tail   IN OUT TMAX NODELIMIT       drop the last t vertices (t<=TMAX) at either end, regrow exactly (snake)
 *   pivot  IN OUT STEPS SEED TAILT NODELIMIT  random endpoint-pivot walk + extension + periodic tail regrow (snake)
 *   pair   IN OUT W STRIDE NODELIMIT RADIUS   re-route two disjoint windows of W edges at once, for every pair of
 *                                              windows whose midpoints are within Hamming distance RADIUS (snake or coil)
 *   pairtail IN OUT T W STRIDE NODELIMIT RADIUS  the same with one window and the last T vertices (either end, snake)
 *   deep   IN OUT W STRIDE L1 L2 L3         window sweep with escalating node limits on the windows left open
 *   walk   IN OUT ITERS SEED NNEUT WMIN WMAX NEUTLIMIT WS STRIDE LIMIT PW PSTRIDE PLIMIT
 *                                              plateau walk: NNEUT random equal-length re-routes of windows of WMIN..WMAX
 *                                              edges, then exact sweeps (window WS, tails, pairs PW; PW=0 skips pairs)
 *   exact  D                           exhaustive maximum snake length in Q_D (small D only)
 *   beam   D WIDTH SEED OUT            beam search from the empty path (unseeded baseline)
 *
 * IN/OUT format: "D kind n" then n vertices (kind: snake -> n = edges+1, path order;
 * coil -> n = cycle length, cyclic order without repeating the first vertex).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXD 14
#define MAXN (1 << MAXD)

static int D, N;
static int P[MAXN + 2], L;          /* snake: vertices P[0..L]; coil: P[0..L-1] cyclic */
static int is_coil;

static uint8_t inF[MAXN], nF[MAXN], isT[MAXN], onp[MAXN], cnt[MAXN];
static int cur[MAXN], bestpath[MAXN], bestk;
static long long nodes, nodelimit, total_nodes;
static int aborted, availM, window_mode, need;
static int stamp[MAXN], stampc, queue_[MAXN];

static int neutral, neut_count, neut_kold, neut_taken, quiet; static const int *neut_orig;
static uint64_t rng_s;
static uint64_t rng(void) { rng_s ^= rng_s << 13; rng_s ^= rng_s >> 7; rng_s ^= rng_s << 17; return rng_s; }

static void die(const char *m) { fprintf(stderr, "error: %s\n", m); exit(2); }

static void load(const char *fn) {
    FILE *f = fopen(fn, "r"); char kind[16]; int n;
    if (!f) die("cannot open input");
    if (fscanf(f, "%d %15s %d", &D, kind, &n) != 3) die("bad header");
    if (D < 1 || D > MAXD) die("dimension out of range");
    N = 1 << D; is_coil = !strcmp(kind, "coil");
    for (int i = 0; i < n; i++) if (fscanf(f, "%d", &P[i]) != 1) die("short file");
    fclose(f);
    L = is_coil ? n : n - 1;
}

static void save(const char *fn) {
    FILE *f = fopen(fn, "w"); int n = is_coil ? L : L + 1;
    if (!f) die("cannot open output");
    fprintf(f, "%d %s %d\n", D, is_coil ? "coil" : "snake", n);
    for (int i = 0; i < n; i++) fprintf(f, "%d%c", P[i], i + 1 < n ? ' ' : '\n');
    fclose(f);
}

/* internal sanity check (the authoritative check is verify_snake.py) */
static int check_path(void) {
    static int idx[MAXN]; int n = is_coil ? L : L + 1;
    for (int i = 0; i < N; i++) idx[i] = -1;
    for (int i = 0; i < n; i++) { if (P[i] < 0 || P[i] >= N || idx[P[i]] >= 0) return 0; idx[P[i]] = i; }
    for (int i = 0; i < n; i++) for (int b = 0; b < D; b++) {
        int j = idx[P[i] ^ (1 << b)]; if (j < 0) continue;
        int g = j > i ? j - i : i - j; if (is_coil && n - g < g) g = n - g;
        if (g != 1) return 0;
    }
    for (int i = 0; i + 1 < n; i++) { int x = P[i] ^ P[i + 1]; if (!x || (x & (x - 1))) return 0; }
    if (is_coil) { int x = P[0] ^ P[n - 1]; if (!x || (x & (x - 1))) return 0; }
    return 1;
}

static inline void add_v(int u) {
    onp[u] = 1;
    for (int b = 0; b < D; b++) { int w = u ^ (1 << b); if (cnt[w]++ == 0 && !inF[w] && nF[w] == 0) availM--; }
}
static inline void del_v(int u) {
    onp[u] = 0;
    for (int b = 0; b < D; b++) { int w = u ^ (1 << b); if (--cnt[w] == 0 && !inF[w] && nF[w] == 0) availM++; }
}

/* upper bound on the number of further new vertices after head h: free vertices reachable from h */
static int reach_bound(int h, int *foundT) {
    int qh = 0, qt = 0, c = 0; *foundT = 0; stampc++;
    for (int b = 0; b < D; b++) {
        int u = h ^ (1 << b);
        if (inF[u] || onp[u] || cnt[u] != 1) continue;
        if (nF[u] == 0) { if (stamp[u] != stampc) { stamp[u] = stampc; queue_[qt++] = u; c++; } }
        else if (isT[u]) *foundT = 1;
    }
    while (qh < qt) {
        int x = queue_[qh++];
        for (int b = 0; b < D; b++) {
            int y = x ^ (1 << b);
            if (inF[y] || onp[y] || cnt[y] != 0 || stamp[y] == stampc) continue;
            if (nF[y] == 0) { stamp[y] = stampc; queue_[qt++] = y; c++; }
            else if (isT[y]) *foundT = 1;
        }
    }
    return c;
}

/* h = current head (k-th new vertex).  window_mode: must finish on a vertex of T. */
static void dfs(int h, int k) {
    if (aborted) return;
    if (++nodes > nodelimit) { aborted = 1; return; }
    if (!window_mode && k > bestk) { bestk = k; memcpy(bestpath, cur, k * sizeof(int)); }
    if (k + 1 + availM + window_mode < bestk + need) return;      /* cheap bound */
    int foundT, r = reach_bound(h, &foundT);
    if (window_mode) { if (!foundT) return; if (k + r + 1 < bestk + need) return; }
    else if (k + r < bestk + need) return;
    for (int b = 0; b < D; b++) {
        int u = h ^ (1 << b);
        if (inF[u] || onp[u] || cnt[u] != 1) continue;
        if (nF[u] == 0) {
            cur[k] = u; add_v(u); dfs(u, k + 1); del_v(u);
            if (aborted) return;
        } else if (window_mode && isT[u]) {
            if (k + 1 > bestk) { cur[k] = u; bestk = k + 1; memcpy(bestpath, cur, (k + 1) * sizeof(int)); }
            else if (neutral && k + 1 == bestk && bestk == neut_kold) {
                /* an equally long re-route: keep one uniformly at random (reservoir sampling) */
                cur[k] = u;
                if (memcmp(cur, neut_orig, (k + 1) * sizeof(int)) && rng() % (uint64_t)(++neut_count) == 0) {
                    memcpy(bestpath, cur, (k + 1) * sizeof(int)); neut_taken = 1;
                }
            }
        }
    }
}

/* Fixed vertices are given in fix[0..nfix-1]; a = start stump, b = end stump (-1 for a free end).
 * kold = number of new vertices the current solution has.  Returns the best count (> kold if improved). */
static int regrow(const int *fix, int nfix, int a, int b, int kold, int needv) {
    memset(inF, 0, N); memset(nF, 0, N); memset(isT, 0, N); memset(onp, 0, N); memset(cnt, 0, N);
    for (int i = 0; i < nfix; i++) inF[fix[i]] = 1;
    for (int i = 0; i < nfix; i++) for (int c = 0; c < D; c++) nF[fix[i] ^ (1 << c)]++;
    availM = 0;
    for (int u = 0; u < N; u++) if (!inF[u] && nF[u] == 0) availM++;
    window_mode = b >= 0; need = needv;
    if (window_mode) for (int c = 0; c < D; c++) { int u = b ^ (1 << c); if (!inF[u] && nF[u] == 1) isT[u] = 1; }
    bestk = kold; nodes = 0; aborted = 0;
    for (int c = 0; c < D && !aborted; c++) {
        int s = a ^ (1 << c);
        if (inF[s] || nF[s] != 1) continue;
        cur[0] = s; add_v(s); dfs(s, 1); del_v(s);
    }
    total_nodes += nodes;
    return bestk;
}

/* Re-route the window P[i..i+W] (coil: cyclic, the array is rotated so the window starts at 0).
 * neutral_move = 0: accept only a longer re-route; returns the gain.
 * neutral_move = 1: also accept a random equally long re-route; returns the gain, or -1 if such a move was made. */
static int do_window(int i, int W, int neutral_move) {
    static int fix[MAXN], Q[MAXN + 2];
    int n = is_coil ? L : L + 1, nfix = 0, a, b;
    if (is_coil) {
        for (int t = 0; t < n; t++) Q[t] = P[(i + t) % n];
        memcpy(P, Q, n * sizeof(int)); i = 0;
        a = P[0]; b = P[W]; fix[nfix++] = a; for (int t = W; t < n; t++) fix[nfix++] = P[t];
    } else {
        a = P[i]; b = P[i + W];
        for (int t = 0; t <= i; t++) fix[nfix++] = P[t];
        for (int t = i + W; t <= L; t++) fix[nfix++] = P[t];
    }
    neutral = neutral_move; neut_count = 0; neut_taken = 0; neut_kold = W - 1; neut_orig = P + i + 1;
    int k = regrow(fix, nfix, a, b, W - 1, neutral_move ? 0 : 2);
    neutral = 0;
    if (k == W - 1 && !neut_taken) return 0;
    memmove(P + i + 1 + k, P + i + W, (n - i - W) * sizeof(int)); memcpy(P + i + 1, bestpath, k * sizeof(int));
    n += k - (W - 1); L = is_coil ? n : n - 1;
    if (!check_path()) die("internal: splice produced an invalid path");
    return k > W - 1 ? k - (W - 1) : -1;
}

static int cmd_window(int W, int stride, long long limit, const char *out) {
    int improved = 0, closed = 0, hit = 0, tried = 0;
    nodelimit = limit;
    if (W >= (is_coil ? L : L + 1) - 2) return 0;
    for (int i = 0; is_coil ? i < L : i + W <= L; i += stride) {
        tried++;
        /* coil: do_window rotates the array by its argument, so advance by `stride` from the current origin */
        int g = do_window(is_coil ? (tried == 1 ? 0 : stride) : i, W, 0);
        if (aborted) hit++; else closed++;
        if (g > 0) {
            improved += g; save(out);
            printf("IMPROVED window at %d width %d: +%d -> length %d\n", i, W, g, L); fflush(stdout);
        }
    }
    if (!quiet) printf("window W=%d stride=%d limit=%lld: windows=%d closed_exactly=%d hit_limit=%d gain=%d length=%d nodes=%lld\n",
           W, stride, limit, tried, closed, hit, improved, L, total_nodes);
    return improved;
}

/* Escalating sweep: every window at limit L1; the ones that hit it again at L2; the rest at L3.
 * Reports which window positions are still open, i.e. where the neighbourhood was not exhausted.
 * Coil: positions are offsets from the input's first vertex (do_window rotates the array, `rot` tracks it). */
static int cmd_deep(int W, int stride, long long l1, long long l2, long long l3, const char *out) {
    static int hits[MAXN]; int nh = 0, gain = 0, tried = 0, rot = 0;
    long long lim[3] = { l1, l2, l3 };
    for (int i = 0; is_coil ? i < L : i + W <= L; i += stride) hits[nh++] = i;
    tried = nh;
    for (int pass = 0; pass < 3 && nh; pass++) {
        int keep = 0; nodelimit = lim[pass];
        for (int h = 0; h < nh; h++) {
            int i = hits[h], g;
            if (is_coil) { g = do_window(((i - rot) % L + L) % L, W, 0); rot = i % L; }
            else { if (i + W > L) continue; g = do_window(i, W, 0); }
            if (g > 0) { gain += g; save(out); printf("IMPROVED deep window at %d width %d (pass %d): +%d -> length %d\n", i, W, pass, g, L); fflush(stdout); }
            else if (aborted) hits[keep++] = i;
        }
        nh = keep;
        printf("deep pass %d limit=%lld: still_open=%d nodes=%lld\n", pass, lim[pass], nh, total_nodes); fflush(stdout);
    }
    printf("open windows:"); for (int h = 0; h < nh; h++) printf(" %d", hits[h]); printf("\n");
    printf("deep W=%d stride=%d limits=%lld/%lld/%lld: windows=%d closed_exactly=%d hit_limit=%d gain=%d length=%d nodes=%lld\n",
           W, stride, l1, l2, l3, tried, tried - nh, nh, gain, L, total_nodes);
    return gain;
}

/* ---- two segments at once: seg 0 is a window (a0 -> b0); seg 1 is a window or a free tail ---- */
static int seg_a[2], seg_b[2], nseg, Kbest, cur2[2][MAXN], curlen[2], best2[2][MAXN], bestlen2[2];

static int reach_bound2(int h, int s, int *foundT) {
    int qh = 0, qt = 0, c = 0; *foundT = 0; stampc++;
    for (int b = 0; b < D; b++) {
        int u = h ^ (1 << b);
        if (inF[u] || onp[u] || cnt[u] != 1) continue;
        if (nF[u] == 0) { if (stamp[u] != stampc) { stamp[u] = stampc; queue_[qt++] = u; c++; } }
        else if (isT[u] == s + 1) *foundT = 1;
    }
    while (qh < qt) {
        int x = queue_[qh++];
        for (int b = 0; b < D; b++) {
            int y = x ^ (1 << b);
            if (inF[y] || onp[y] || cnt[y] != 0 || stamp[y] == stampc) continue;
            if (nF[y] == 0) { stamp[y] = stampc; queue_[qt++] = y; c++; }
            else if (isT[y] == s + 1) *foundT = 1;
        }
    }
    return c;
}

static void record2(void) {
    for (int s = 0; s < nseg; s++) { bestlen2[s] = curlen[s]; memcpy(best2[s], cur2[s], curlen[s] * sizeof(int)); }
}

static void dfs2(int s, int h, int k, int K) {
    if (aborted) return;
    if (++nodes > nodelimit) { aborted = 1; return; }
    int last = s == nseg - 1, freeend = seg_b[s] < 0;
    if (freeend && K > Kbest) { Kbest = K; curlen[s] = k; record2(); }
    /* every unfinished window still needs its closing vertex; an unstarted segment its first vertex */
    int extra = (freeend ? 0 : 1) + (last ? 0 : 1 + (seg_b[1] < 0 ? 0 : 1));
    if (K + 1 + availM + extra < Kbest + need) return;
    int foundT, r = reach_bound2(h, s, &foundT);
    if (!freeend && !foundT) return;
    if (last && K + r + (freeend ? 0 : 1) < Kbest + need) return;
    for (int b = 0; b < D; b++) {
        int u = h ^ (1 << b);
        if (inF[u] || onp[u] || cnt[u] != 1) continue;
        if (nF[u] == 0) {
            cur2[s][k] = u; add_v(u); dfs2(s, u, k + 1, K + 1); del_v(u);
            if (aborted) return;
        } else if (!freeend && isT[u] == s + 1) {
            cur2[s][k] = u; curlen[s] = k + 1;
            if (last) { if (K + 1 > Kbest) { Kbest = K + 1; record2(); } }
            else {
                add_v(u);
                for (int c = 0; c < D && !aborted; c++) {
                    int s1 = seg_a[1] ^ (1 << c);
                    if (inF[s1] || onp[s1] || nF[s1] != 1 || cnt[s1] != 0) continue;
                    cur2[1][0] = s1; add_v(s1); dfs2(1, s1, 1, K + 2); del_v(s1);
                }
                if (seg_b[1] < 0 && K + 1 > Kbest) { Kbest = K + 1; curlen[1] = 0; record2(); }   /* empty tail */
                del_v(u);
                if (aborted) return;
            }
        }
    }
}

static int regrow2(const int *fix, int nfix, int kold, int needv) {
    memset(inF, 0, N); memset(nF, 0, N); memset(isT, 0, N); memset(onp, 0, N); memset(cnt, 0, N);
    for (int i = 0; i < nfix; i++) inF[fix[i]] = 1;
    for (int i = 0; i < nfix; i++) for (int c = 0; c < D; c++) nF[fix[i] ^ (1 << c)]++;
    availM = 0;
    for (int u = 0; u < N; u++) if (!inF[u] && nF[u] == 0) availM++;
    for (int s = 0; s < nseg; s++) if (seg_b[s] >= 0)
        for (int c = 0; c < D; c++) { int u = seg_b[s] ^ (1 << c); if (!inF[u] && nF[u] == 1) isT[u] = s + 1; }
    need = needv; Kbest = kold; nodes = 0; aborted = 0;
    for (int c = 0; c < D && !aborted; c++) {
        int s = seg_a[0] ^ (1 << c);
        if (inF[s] || nF[s] != 1) continue;
        cur2[0][0] = s; add_v(s); dfs2(0, s, 1, 1); del_v(s);
    }
    total_nodes += nodes;
    return Kbest;
}

/* windows [i,i+W] and [j,j+W] with i+W+1 < j; tailT >= 0: second segment is the tail P[L-tailT+1..L] */
static int try_pair(int i, int j, int W, int tailT, const char *out) {
    static int fix[MAXN];
    int n = is_coil ? L : L + 1, nfix = 0, kold, jend = tailT >= 0 ? L - tailT : j;
    for (int t = 0; t <= i; t++) fix[nfix++] = P[t];
    for (int t = i + W; t <= jend; t++) fix[nfix++] = P[t];
    if (tailT < 0) for (int t = j + W; t < n; t++) fix[nfix++] = P[t];
    nseg = 2; seg_a[0] = P[i]; seg_b[0] = P[i + W];
    if (tailT >= 0) { seg_a[1] = P[L - tailT]; seg_b[1] = -1; kold = W - 1 + tailT; }
    else { seg_a[1] = P[j]; seg_b[1] = P[j + W]; kold = 2 * (W - 1); }
    int K = regrow2(fix, nfix, kold, tailT >= 0 ? 1 : 2);
    if (K <= kold) return 0;
    /* splice the later segment first so the earlier indices stay valid */
    if (tailT >= 0) { memcpy(P + L - tailT + 1, best2[1], bestlen2[1] * sizeof(int)); L = L - tailT + bestlen2[1]; n = L + 1; }
    else {
        memmove(P + j + 1 + bestlen2[1], P + j + W, (n - j - W) * sizeof(int));
        memcpy(P + j + 1, best2[1], bestlen2[1] * sizeof(int)); n += bestlen2[1] - (W - 1);
    }
    memmove(P + i + 1 + bestlen2[0], P + i + W, (n - i - W) * sizeof(int));
    memcpy(P + i + 1, best2[0], bestlen2[0] * sizeof(int)); n += bestlen2[0] - (W - 1);
    L = is_coil ? n : n - 1;
    if (!check_path()) die("internal: pair splice produced an invalid path");
    save(out);
    printf("IMPROVED pair windows at %d and %d width %d%s: +%d -> length %d\n", i, tailT >= 0 ? L : j, W,
           tailT >= 0 ? " (tail)" : "", K - kold, L); fflush(stdout);
    return K - kold;
}

static int cmd_pair(int W, int stride, long long limit, int radius, const char *out) {
    static int seen[MAXN]; int tried = 0, closed = 0, hit = 0, gain = 0;
    nodelimit = limit;
    int n = is_coil ? L : L + 1;
    for (int i = 0; i + W < n; i += stride) {
        int m = P[i + W / 2];
        for (int t = 0; t < n; t++) seen[t] = 0;
        for (int jj = i + W + W / 2 + 2; jj < n; jj++) {
            if (__builtin_popcount(P[jj] ^ m) > radius) continue;
            int j = jj - W / 2; if (j + W > n - 1) j = n - 1 - W;
            j -= (j - i) % stride;                      /* snap to the stride grid */
            if (j <= i + W + 1 || seen[j]) continue;
            seen[j] = 1; tried++;
            int g = try_pair(i, j, W, -1, out);
            if (aborted) hit++; else closed++;
            if (g) { gain += g; n = is_coil ? L : L + 1; break; }
        }
    }
    if (!quiet) printf("pair W=%d stride=%d limit=%lld radius=%d: pairs=%d closed_exactly=%d hit_limit=%d gain=%d length=%d nodes=%lld\n",
           W, stride, limit, radius, tried, closed, hit, gain, L, total_nodes);
    return gain;
}

static void reverse_path(void);
static int cmd_pairtail(int T, int W, int stride, long long limit, int radius, const char *out) {
    int tried = 0, closed = 0, hit = 0, gain = 0;
    nodelimit = limit;
    for (int end = 0; end < 2; end++) {
        for (int i = 0; i + W + 1 < L - T; i += stride) {
            int near = 0;
            for (int t = L - T; t <= L && !near; t++) for (int x = i + 1; x < i + W && !near; x++)
                if (__builtin_popcount(P[t] ^ P[x]) <= radius) near = 1;
            if (!near) continue;
            tried++;
            int g = try_pair(i, -1, W, T, out);
            if (aborted) hit++; else closed++;
            gain += g;
        }
        reverse_path();
    }
    printf("pairtail T=%d W=%d stride=%d limit=%lld radius=%d: pairs=%d closed_exactly=%d hit_limit=%d gain=%d length=%d nodes=%lld\n",
           T, W, stride, limit, radius, tried, closed, hit, gain, L, total_nodes);
    return gain;
}

static void reverse_path(void) { for (int i = 0, j = L; i < j; i++, j--) { int t = P[i]; P[i] = P[j]; P[j] = t; } }

/* returns gain; examines both ends, t = 1..tmax */
static int cmd_tail(int tmax, long long limit, const char *out, int quiet) {
    int improved = 0, closed = 0, hit = 0;
    nodelimit = limit;
    for (int end = 0; end < 2; end++) {
        for (int t = 1; t <= tmax && t < L; t++) {
            int i = L - t;
            int k = regrow(P, i + 1, P[i], -1, t, 1);
            if (aborted) hit++; else closed++;
            if (k > t) {
                memcpy(P + i + 1, bestpath, k * sizeof(int)); L = i + k;
                if (!check_path()) die("internal: tail regrow produced an invalid path");
                improved += k - t; if (out) save(out);
                printf("IMPROVED tail (end %d) t=%d: +%d -> length %d\n", end, t, k - t, L); fflush(stdout);
            }
        }
        reverse_path();
    }
    if (!quiet) printf("tail tmax=%d limit=%lld: closed_exactly=%d hit_limit=%d gain=%d length=%d nodes=%lld\n",
                       tmax, limit, closed, hit, improved, L, total_nodes);
    return improved;
}

/* Endpoint pivot (Taylor, arXiv:2609.27483, Prop. 1): if an unused vertex v has exactly two path
 * neighbours p_j and the end p_L, then p_0..p_j, v, p_L, p_{L-1}, .., p_{j+2} is an induced path of
 * the same length.  We walk randomly over such moves and test for a free extension after each. */
static int cmd_pivot(long long steps, uint64_t seed, int tailt, long long limit, const char *out) {
    static int idx[MAXN], np[MAXN], cand[2 * MAXD], cend[2 * MAXD], tmp[MAXN + 2];
    int gain = 0; long long moves = 0, stuck = 0;
    rng_s = seed * 0x9E3779B97F4A7C15ULL + 1;
    for (long long s = 0; s < steps; s++) {
        for (int i = 0; i < N; i++) { idx[i] = -1; np[i] = 0; }
        for (int i = 0; i <= L; i++) idx[P[i]] = i;
        for (int i = 0; i <= L; i++) for (int b = 0; b < D; b++) np[P[i] ^ (1 << b)]++;
        int nc = 0, ext = -1, extend_end = 0;
        for (int end = 0; end < 2 && ext < 0; end++) {
            int e = end ? P[0] : P[L];
            for (int b = 0; b < D; b++) {
                int v = e ^ (1 << b);
                if (idx[v] >= 0) continue;
                if (np[v] == 1) { ext = v; extend_end = end; break; }
                if (np[v] == 2) { cand[nc] = v; cend[nc] = end; nc++; }
            }
        }
        if (ext >= 0) {
            if (extend_end) reverse_path();
            P[++L] = ext; gain++;
            if (!check_path()) die("internal: extension invalid");
            save(out); printf("IMPROVED pivot-walk extension at step %lld -> length %d\n", s, L); fflush(stdout);
            continue;
        }
        if (!nc) { stuck++; break; }
        int c = (int)(rng() % (uint64_t)nc), v = cand[c];
        if (cend[c]) { reverse_path(); for (int i = 0; i <= L; i++) idx[P[i]] = i; }
        int j = -1;
        for (int b = 0; b < D; b++) { int w = v ^ (1 << b); if (idx[w] >= 0 && idx[w] != L) j = idx[w]; }
        if (j < 0 || j > L - 2) die("internal: pivot index");
        int m = 0;
        for (int i = 0; i <= j; i++) tmp[m++] = P[i];
        tmp[m++] = v;
        for (int i = L; i >= j + 2; i--) tmp[m++] = P[i];
        memcpy(P, tmp, m * sizeof(int));
        moves++;
        if (tailt > 0 && (s % 64) == 63) {
            int g = cmd_tail(tailt, limit, out, 1);
            if (g) { gain += g; }
        }
    }
    if (!check_path()) die("internal: pivot walk left an invalid path");
    printf("pivot steps=%lld seed=%llu: moves=%lld stuck=%lld gain=%d length=%d nodes=%lld\n",
           steps, (unsigned long long)seed, moves, stuck, gain, L, total_nodes);
    return gain;
}

/* Plateau walk: random equal-length window re-routes (diversification), then exact sweeps
 * (single windows, tails, pairs of windows) looking for a strictly longer snake/coil. */
static void cmd_walk(int iters, uint64_t seed, int nneut, int wmin, int wmax, long long neutlimit,
                     int WS, int stride, long long limit, int PW, int pstride, long long plimit, const char *out) {
    long long moved = 0, tried = 0; int gain = 0, L0 = L;
    rng_s = seed * 0x9E3779B97F4A7C15ULL + 1; quiet = 1;
    for (int it = 0; it < iters; it++) {
        for (int m = 0; m < nneut; m++) {
            int w = wmin + (int)(rng() % (uint64_t)(wmax - wmin + 1));
            int span = is_coil ? L : L - w + 1;
            if (span <= 0 || w >= L - 2) continue;
            int i = (int)(rng() % (uint64_t)span);
            nodelimit = neutlimit; tried++;
            int g = do_window(i, w, 1);
            if (g < 0) moved++;
            if (g > 0) { gain += g; save(out); printf("IMPROVED walk (neutral step) iter %d: +%d -> length %d\n", it, g, L); fflush(stdout); }
        }
        int before = L;
        cmd_window(WS, stride, limit, out);
        if (!is_coil) cmd_tail(24, limit, out, 1);
        if (PW > 0) cmd_pair(PW, pstride, plimit, 2, out);
        if (L > before) { gain += L - before; save(out); printf("IMPROVED walk sweep iter %d -> length %d\n", it, L); fflush(stdout); }
    }
    quiet = 0;
    printf("walk iters=%d seed=%llu neutral=%d w=%d..%d sweep W=%d/%d pair W=%d/%d: neutral_tried=%lld neutral_moved=%lld gain=%d length=%d (from %d) nodes=%lld\n",
           iters, (unsigned long long)seed, nneut, wmin, wmax, WS, stride, PW, pstride, tried, moved, gain, L, L0, total_nodes);
}

/* ---- exhaustive maximum for small D (canonical coordinate order, start at 0) ---- */
static int ex_best; static long long ex_nodes;
static void ex_dfs(int h, int k, int maxc) {
    ex_nodes++;
    if (k > ex_best) ex_best = k;
    for (int b = 0; b <= maxc && b < D; b++) {
        int u = h ^ (1 << b);
        if (onp[u] || cnt[u] != 1) continue;
        onp[u] = 1; for (int c = 0; c < D; c++) cnt[u ^ (1 << c)]++;
        ex_dfs(u, k + 1, b == maxc ? maxc + 1 : maxc);
        onp[u] = 0; for (int c = 0; c < D; c++) cnt[u ^ (1 << c)]--;
    }
}
static void cmd_exact(void) {
    memset(onp, 0, N); memset(cnt, 0, N); ex_best = 0; ex_nodes = 0;
    onp[0] = 1; for (int c = 0; c < D; c++) cnt[1 << c]++;
    ex_dfs(0, 0, 0);
    printf("exact D=%d max_snake_length=%d nodes=%lld\n", D, ex_best, ex_nodes);
}

/* ---- beam search from scratch (unseeded baseline) ---- */
static float *keys;
static int cmp_idx_score(const void *x, const void *y) {
    float a = keys[*(const int *)x], b = keys[*(const int *)y];
    return a < b ? 1 : a > b ? -1 : 0;
}
static void cmd_beam(int width, uint64_t seed, const char *out) {
    int words = N >= 64 ? N / 64 : 1;
    int maxdepth = N / 2 + 2;
    int **par = malloc(sizeof(int *) * maxdepth); int **hd = malloc(sizeof(int *) * maxdepth);
    /* blk = vertices that may no longer be visited: on the path, or adjacent to a path vertex other than the head */
    uint64_t *blkA = calloc((size_t)width * words, 8), *blkB = calloc((size_t)width * words, 8);
    int *headA = malloc(sizeof(int) * width), *headB = malloc(sizeof(int) * width);
    int *maxA = malloc(sizeof(int) * width), *maxB = malloc(sizeof(int) * width);
    int ncand_max = width * D;
    int *cpar = malloc(sizeof(int) * ncand_max), *cbit = malloc(sizeof(int) * ncand_max), *order = malloc(sizeof(int) * ncand_max);
    keys = malloc(sizeof(float) * ncand_max);
    if (!blkA || !blkB || !cpar || !cbit || !order || !keys) die("out of memory");
    rng_s = seed * 0x9E3779B97F4A7C15ULL + 1;
    headA[0] = 0; maxA[0] = 0; blkA[0] |= 1ULL;
    int na = 1, depth = 0;
    par[0] = malloc(sizeof(int)); hd[0] = malloc(sizeof(int)); par[0][0] = -1; hd[0][0] = 0;
    uint64_t t[MAXN / 64];
    for (;;) {
        int nc = 0;
        for (int i = 0; i < na; i++) {
            const uint64_t *sb = blkA + (size_t)i * words; int h = headA[i];
            for (int b = 0; b <= maxA[i] && b < D; b++) {
                int u = h ^ (1 << b);
                if (sb[u >> 6] >> (u & 63) & 1) continue;
                /* score: vertices still free once the old head's and the new head's neighbourhoods are closed */
                int freec = 0, onward = 0;
                memcpy(t, sb, words * sizeof(uint64_t));
                for (int c = 0; c < D; c++) { int w = h ^ (1 << c); t[w >> 6] |= 1ULL << (w & 63); }
                for (int c = 0; c < D; c++) { int w = u ^ (1 << c); if (!(t[w >> 6] >> (w & 63) & 1)) { onward++; t[w >> 6] |= 1ULL << (w & 63); } }
                for (int w = 0; w < words; w++) freec += __builtin_popcountll(~t[w]);
                if (N < 64) freec -= 64 - N;
                cpar[nc] = i; cbit[nc] = b; order[nc] = nc;
                keys[nc] = (float)freec + (onward ? 0.0f : -1000.0f) + (float)(rng() % 1000) / 1000.0f;
                nc++;
            }
        }
        if (!nc) break;
        qsort(order, nc, sizeof(int), cmp_idx_score);
        int nb = nc < width ? nc : width;
        depth++;
        par[depth] = malloc(sizeof(int) * nb); hd[depth] = malloc(sizeof(int) * nb);
        for (int r = 0; r < nb; r++) {
            int ci = order[r], pi = cpar[ci], h = headA[pi];
            uint64_t *nbk = blkB + (size_t)r * words;
            memcpy(nbk, blkA + (size_t)pi * words, words * sizeof(uint64_t));
            for (int c = 0; c < D; c++) { int w = h ^ (1 << c); nbk[w >> 6] |= 1ULL << (w & 63); }
            headB[r] = h ^ (1 << cbit[ci]); maxB[r] = cbit[ci] == maxA[pi] ? maxA[pi] + 1 : maxA[pi];
            nbk[headB[r] >> 6] |= 1ULL << (headB[r] & 63);
            par[depth][r] = pi; hd[depth][r] = headB[r];
        }
        uint64_t *tb = blkA; blkA = blkB; blkB = tb;
        int *ti = headA; headA = headB; headB = ti; ti = maxA; maxA = maxB; maxB = ti;
        na = nb;
    }
    /* reconstruct the first survivor at the deepest level */
    L = depth; is_coil = 0;
    int r = 0;
    for (int dd = depth; dd >= 0; dd--) { P[dd] = hd[dd][r]; r = par[dd][r]; }
    if (!check_path()) die("internal: beam produced an invalid path");
    save(out);
    printf("beam D=%d width=%d seed=%llu length=%d\n", D, width, (unsigned long long)seed, L);
}

int main(int argc, char **argv) {
    if (argc < 2) die("usage: see the header comment");
    if (!strcmp(argv[1], "exact") && argc == 3) { D = atoi(argv[2]); if (D < 1 || D > 7) die("exact: 1<=D<=7"); N = 1 << D; cmd_exact(); return 0; }
    if (!strcmp(argv[1], "beam") && argc == 6) { D = atoi(argv[2]); if (D < 1 || D > MAXD) die("D"); N = 1 << D; cmd_beam(atoi(argv[3]), strtoull(argv[4], 0, 10), argv[5]); return 0; }
    if (argc < 4) die("usage: see the header comment");
    load(argv[2]);
    if (!check_path()) die("input is not a valid snake/coil");
    printf("loaded D=%d %s length=%d\n", D, is_coil ? "coil" : "snake", L);
    if (!strcmp(argv[1], "window") && argc == 7) cmd_window(atoi(argv[4]), atoi(argv[5]), atoll(argv[6]), argv[3]);
    else if (!strcmp(argv[1], "tail") && argc == 6 && !is_coil) cmd_tail(atoi(argv[4]), atoll(argv[5]), argv[3], 0);
    else if (!strcmp(argv[1], "pivot") && argc == 8 && !is_coil) cmd_pivot(atoll(argv[4]), strtoull(argv[5], 0, 10), atoi(argv[6]), atoll(argv[7]), argv[3]);
    else if (!strcmp(argv[1], "pair") && argc == 8) cmd_pair(atoi(argv[4]), atoi(argv[5]), atoll(argv[6]), atoi(argv[7]), argv[3]);
    else if (!strcmp(argv[1], "pairtail") && argc == 9 && !is_coil) cmd_pairtail(atoi(argv[4]), atoi(argv[5]), atoi(argv[6]), atoll(argv[7]), atoi(argv[8]), argv[3]);
    else if (!strcmp(argv[1], "deep") && argc == 9)
        cmd_deep(atoi(argv[4]), atoi(argv[5]), atoll(argv[6]), atoll(argv[7]), atoll(argv[8]), argv[3]);
    else if (!strcmp(argv[1], "walk") && argc == 16)
        cmd_walk(atoi(argv[4]), strtoull(argv[5], 0, 10), atoi(argv[6]), atoi(argv[7]), atoi(argv[8]), atoll(argv[9]),
                 atoi(argv[10]), atoi(argv[11]), atoll(argv[12]), atoi(argv[13]), atoi(argv[14]), atoll(argv[15]), argv[3]);
    else die("bad mode / arguments");
    save(argv[3]);
    return 0;
}
