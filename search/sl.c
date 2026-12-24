/* Slow-coloring numbers of many small graphs. Reads graphs in graph6 format, one per line, from standard input.

   For every set U of uncolored vertices it computes
     s[U]  = max over nonempty M in U of |M| + min over nonempty independent I in M of s[U-I]    (value of the game)
     cs[U] = |U| + min over nonempty independent I in U of cs[U-I]                               (chromatic sum)

   ./sl value       prints the value and the chromatic sum of every graph
   ./sl range       prints the smallest and the largest value over all graphs
   ./sl claw        takes the claw-free graphs and compares the value with the chromatic sum
   ./sl degen K     takes the K-degenerate graphs and prints the smallest and the largest value

   At most 16 vertices. Build: cc -O3 -o sl sl.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned set;
static int n;
static set adj[16];
static char line[256];
static unsigned char s[1 << 16], cs[1 << 16], reply[1 << 16], independent[1 << 16];

static int first(set x) { return __builtin_ctz(x); }
static int size(set x) { return __builtin_popcount(x); }

static int read_graph(void) {
    if (!fgets(line, sizeof line, stdin)) return 0;
    line[strcspn(line, "\r\n")] = 0;
    const char *p = line;
    int bits = 0, c = 0;
    n = *p++ - 63;
    if (n < 1 || n > 16) { fprintf(stderr, "graph too large\n"); exit(1); }
    memset(adj, 0, sizeof adj);
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            if (!bits) { c = *p++ - 63; bits = 6; }
            if (c >> --bits & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
        }
    return 1;
}

static int has_claw(void) {
    for (int v = 0; v < n; v++)
        for (set x = adj[v]; x; x &= x - 1) {
            int a = first(x);
            set later = adj[v] & ~adj[a] & ~((2u << a) - 1);
            for (set y = later; y; y &= y - 1) {
                int b = first(y);
                if (later & ~adj[b] & ~((2u << b) - 1)) return 1;
            }
        }
    return 0;
}

static int is_degenerate(int k) {
    set left = (1u << n) - 1;
    while (left) {
        int removed = 0;
        for (set x = left; x; x &= x - 1)
            if (size(adj[first(x)] & left) <= k) { left &= ~(1u << first(x)); removed = 1; }
        if (!removed) return 0;
    }
    return 1;
}

static int solve(int with_sum) {
    set all = (1u << n) - 1;
    independent[0] = 1;
    s[0] = cs[0] = 0;
    reply[0] = 255;
    for (set S = 1; S <= all; S++) independent[S] = independent[S & (S - 1)] && !(adj[first(S)] & S);
    for (set U = 1; U <= all; U++) {
        int best = 0;
        set M = 0;
        while ((M = (M - U) & U)) {          /* the nonempty subsets of U in increasing order */
            int r = independent[M] ? s[U ^ M] : 255;
            for (set x = M; x; x &= x - 1) {
                int q = reply[M ^ (x & -x)];
                if (q < r) r = q;
            }
            reply[M] = r;                    /* least s[U-I] over nonempty independent I in M */
            if (r + size(M) > best) best = r + size(M);
        }
        s[U] = best;
        if (with_sum) {
            int c = 255;
            for (M = U; M; M = (M - 1) & U)
                if (independent[M] && cs[U ^ M] < c) c = cs[U ^ M];
            cs[U] = c + size(U);
        }
    }
    return s[all];
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "value";
    int k = argc > 2 ? atoi(argv[2]) : 0, low = 999, high = -1, vertices = 0;
    long seen = 0, used = 0, different = 0;
    while (read_graph()) {
        seen++;
        vertices = n;
        if (!strcmp(mode, "value")) {
            int v = solve(1);
            printf("%s %d %d\n", line, v, cs[(1u << n) - 1]);
            continue;
        }
        if (!strcmp(mode, "claw")) {
            if (has_claw()) continue;
            used++;
            if (solve(1) != cs[(1u << n) - 1]) { different++; printf("DIFFERENT %s\n", line); }
            continue;
        }
        if (!strcmp(mode, "degen") && !is_degenerate(k)) continue;
        used++;
        int v = solve(0);
        if (v < low) low = v;
        if (v > high) high = v;
    }
    if (!strcmp(mode, "claw"))
        printf("n = %d: %ld graphs read, %ld claw-free, value different from the chromatic sum: %ld\n", vertices, seen, used, different);
    else if (strcmp(mode, "value"))
        printf("n = %d: %ld graphs read, %ld used, smallest value %d, largest value %d\n", vertices, seen, used, low, high);
    return 0;
}
