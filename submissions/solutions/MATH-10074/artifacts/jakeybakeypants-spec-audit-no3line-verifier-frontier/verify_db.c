/* Bulk exact checker for coded no-three-in-line configurations (MATH-10074).
 * Independent of verify_no3.py: a second implementation of the same claim.
 * Reads one coded configuration per line from stdin (Flammenkamp's format:
 * symmetry sign, then two column characters per row, top row first) and
 * checks: every character valid, column < n, the two columns of a row
 * differ, and no three of the 2n points are collinear.
 * Collinearity test: for each point p and each later point q the direction
 * q-p is reduced by gcd and sign-normalised; a direction seen twice from the
 * same p means three points in a line. Integers only.
 * Output: one line "n class valid invalid" per (n, symmetry sign), then a
 * total line. Exit 0 iff every line is a valid configuration.
 * Build: cc -O2 -o verify_db verify_db.c
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define MAXN 90
static const char ALPHA[] =
 "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
 "#$%&@?!()[]<>{}=*+|-/~^_:;,.";
static const char SIGNS[] = ".:/-ocx+*";
static int G[MAXN + 1][MAXN + 1];
static int stamp[2 * MAXN + 1][2 * MAXN + 1];
static int igcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }

int main(void) {
    static char line[4096];
    static long ok[MAXN + 1][9], bad[MAXN + 1][9];
    int col[256], px[2 * MAXN], py[2 * MAXN];
    long total = 0, totalbad = 0;
    int cur = 0;
    memset(col, -1, sizeof col);
    for (int i = 0; ALPHA[i]; i++) col[(unsigned char)ALPHA[i]] = i;
    for (int a = 0; a <= MAXN; a++) for (int b = 0; b <= MAXN; b++) G[a][b] = igcd(a, b);
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strcspn(line, "\r\n \t");
        if (len == 0) continue;
        line[len] = 0;
        total++;
        const char *s = strchr(SIGNS, line[0]);
        int valid = (s != NULL && line[0] != 0 && len >= 3 && (len - 1) % 2 == 0);
        int n = valid ? (int)((len - 1) / 2) : 0;
        if (n > MAXN) valid = 0;
        if (valid) {
            for (int r = 0; r < n && valid; r++) {
                int a = col[(unsigned char)line[1 + 2 * r]];
                int b = col[(unsigned char)line[2 + 2 * r]];
                if (a < 0 || b < 0 || a >= n || b >= n || a == b) valid = 0;
                px[2 * r] = a; py[2 * r] = r; px[2 * r + 1] = b; py[2 * r + 1] = r;
            }
        }
        if (valid) {
            int m = 2 * n;
            for (int i = 0; i < m && valid; i++) {
                cur++;
                for (int j = i + 1; j < m; j++) {
                    int dx = px[j] - px[i], dy = py[j] - py[i];
                    int g = G[abs(dx)][abs(dy)];
                    dx /= g; dy /= g;
                    if (dx < 0 || (dx == 0 && dy < 0)) { dx = -dx; dy = -dy; }
                    if (stamp[dx][dy + MAXN] == cur) { valid = 0; break; }
                    stamp[dx][dy + MAXN] = cur;
                }
            }
        }
        if (valid) ok[n][s - SIGNS]++;
        else { totalbad++; if (n <= MAXN && s) bad[n][s - SIGNS]++; fprintf(stderr, "INVALID line %ld\n", total); }
    }
    for (int n = 0; n <= MAXN; n++) for (int c = 0; c < 9; c++)
        if (ok[n][c] || bad[n][c]) printf("%d %c %ld %ld\n", n, SIGNS[c], ok[n][c], bad[n][c]);
    printf("total %ld invalid %ld\n", total, totalbad);
    return totalbad ? 1 : 0;
}
