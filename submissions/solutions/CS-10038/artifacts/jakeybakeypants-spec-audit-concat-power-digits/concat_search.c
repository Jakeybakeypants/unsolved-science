/* Pruned exhaustive search for CS-10038.
 * Finds all primitive n (n not divisible by the base B) with n < B^Lmax such that
 * the digits of n together with the digits of n^e (base B) use at most d distinct
 * symbols (or, in allowed-set mode, only symbols from a given set).
 *
 * Method: depth-first over suffixes s of n (length L, read from the low end).
 * If n has more than L digits, its low L digits (with zeros) are digits of n and the
 * low L digits of n^e (= s^e mod B^L) are digits of n^e, so a suffix whose
 * digit set already exceeds the budget can be discarded with all its extensions.
 * For s' = s + a*B^L (L >= 1) digit L of s'^e is (digit L of s^e + e*a*s0^(e-1)) mod B,
 * so each child is tested in O(1); survivors get their powers updated in O(L).
 *
 * usage: concat_search B e d Lmax [allowed_digits] > out
 *   allowed_digits e.g. 0123 switches to allowed-set mode (d ignored).
 * Output lines: "S n_in_base_B ndistinct"  for each solution,
 *               "C L count" survivors per depth, "N nodes" at end.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXL 128
static int B, E, D, LMAX; static unsigned ALLOW = 0; static int allowmode = 0;
static long long survivors[MAXL + 2]; static long long nodes = 0, nsol = 0;
static const char *SYM = "0123456789abcdef";

static int ok(unsigned m) { return allowmode ? ((m & ~ALLOW) == 0) : (__builtin_popcount(m) <= D); }

/* add c * X * B^shift into arr (len n digits), X given as digit array of length xl */
static void addmul(unsigned char *arr, int n, const unsigned char *x, int xl, int c, int shift) {
  int carry = 0, i;
  for (i = 0; i < xl && i + shift < n; i++) {
    int v = arr[i + shift] + c * x[i] + carry; arr[i + shift] = v % B; carry = v / B;
  }
  for (i = xl + shift; carry && i < n; i++) { int v = arr[i] + carry; arr[i] = v % B; carry = v / B; }
  if (carry) { fprintf(stderr, "overflow\n"); exit(2); }
}
static unsigned fullmask(const unsigned char *a, int n) {
  int top = n - 1; unsigned m = 0; while (top > 0 && a[top] == 0) top--;
  for (int i = 0; i <= top; i++) m |= 1u << a[i];
  return m;
}
static void report(const unsigned char *s, int L, unsigned m) {
  char buf[MAXL + 1]; for (int i = 0; i < L; i++) buf[L - 1 - i] = SYM[s[i]]; buf[L] = 0;
  printf("S %s %d\n", buf, __builtin_popcount(m)); nsol++;
}
#define PL (3 * MAXL + 4)
/* s: digits of suffix (length L); p2 = s^2, p3 = s^3 (if E==3), all full length */
static void dfs(int L, unsigned char *s, unsigned char *p2, unsigned char *p3, unsigned mN, unsigned mP) {
  nodes++; survivors[L]++;
  if (L >= LMAX) return;
  const unsigned char *P = (E == 2) ? p2 : p3;
  int s0 = s[0];
  int lin = (E == 2) ? (2 * s0) % B : (3 * ((s0 * s0) % B)) % B;
  for (int a = 0; a < B; a++) {
    int nd = (P[L] + a * lin) % B;
    unsigned cN = mN | (1u << a), cP = mP | (1u << nd);
    if (!ok(cN | cP)) continue;
    unsigned char s2[MAXL], q2[PL], q3[PL];
    memcpy(s2, s, L); s2[L] = a;
    int n2 = 2 * (L + 1) + 1, n3 = 3 * (L + 1) + 1;
    memcpy(q2, p2, n2); /* p2 buffer has zeros above its length */
    if (a) {
      unsigned char aa[2] = {(unsigned char)((a * a) % B), (unsigned char)((a * a) / B)};
      if (E == 3) {
        memcpy(q3, p3, n3);
        /* s'^3 = s^3 + 3a s^2 X + 3a^2 s X^2 + a^3 X^3 */
        addmul(q3, n3, p2, 2 * L, 3 * a, L);
        addmul(q3, n3, s, L, 3 * a * a, 2 * L);
        int a3 = a * a * a; unsigned char ac[4]; int t = a3;
        for (int i = 0; i < 4; i++) { ac[i] = t % B; t /= B; }
        addmul(q3, n3, ac, 4, 1, 3 * L);
      }
      addmul(q2, n2, s, L, 2 * a, L);
      addmul(q2, n2, aa, 2, 1, 2 * L);
    } else if (E == 3) memcpy(q3, p3, n3);
    memset(q2 + n2, 0, PL - n2); if (E == 3) memset(q3 + n3, 0, PL - n3);
    if (a) { /* s' has nonzero top digit: candidate n = s' */
      unsigned m = cN | fullmask(E == 2 ? q2 : q3, E == 2 ? n2 : n3);
      if (ok(m)) report(s2, L + 1, m);
    }
    dfs(L + 1, s2, q2, q3, cN, cP);
  }
}
int main(int argc, char **argv) {
  if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
  B = atoi(argv[1]); E = atoi(argv[2]); D = atoi(argv[3]); LMAX = atoi(argv[4]);
  if (B < 2 || B > 16 || (E != 2 && E != 3) || LMAX < 1 || LMAX > MAXL) return 1;
  if (argc > 5) { allowmode = 1; for (char *c = argv[5]; *c; c++) ALLOW |= 1u << (strchr(SYM, *c) - SYM); }
  /* depth 1, done directly (the O(1) digit rule needs L >= 1) */
  for (int a = 1; a < B; a++) {
    unsigned char s[MAXL] = {0}, p2[PL] = {0}, p3[PL] = {0};
    s[0] = a; int t = a * a; for (int i = 0; t; i++) { p2[i] = t % B; t /= B; }
    t = a * a * a; for (int i = 0; t; i++) { p3[i] = t % B; t /= B; }
    const unsigned char *P = E == 2 ? p2 : p3;
    unsigned mN = 1u << a, mP = 1u << P[0];
    if (a % B == 0) continue;
    if (!ok(mN | mP)) continue;
    unsigned m = mN | fullmask(P, 8); if (ok(m)) report(s, 1, m);
    dfs(1, s, p2, p3, mN, mP);
  }
  for (int L = 1; L <= LMAX; L++) printf("C %d %lld\n", L, survivors[L]);
  printf("N %lld\nT %lld\n", nodes, nsol);
  return 0;
}
