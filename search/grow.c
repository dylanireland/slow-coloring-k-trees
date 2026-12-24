/* Reads k-trees in graph6 format and writes every k-tree with one more vertex that arises from one of them by joining a new
   vertex to the k vertices of a clique. The output has isomorphic copies.   ./grow k < in > out   Build: cc -O3 -o grow grow.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned set;
static int n;
static set adj[16];
static char line[256];

static void write_with(set clique) {
    int bits = 6, c = 0;
    putchar(63 + n + 1);
    for (int j = 1; j <= n; j++)
        for (int i = 0; i < j; i++) {
            bits--;
            if ((j < n ? adj[j] : clique) >> i & 1) c |= 1 << bits;
            if (!bits) { putchar(63 + c); bits = 6; c = 0; }
        }
    if (bits < 6) putchar(63 + c);
    putchar('\n');
}

static void cliques(set candidates, set clique, int missing) {
    if (!missing) { write_with(clique); return; }
    for (; candidates; candidates &= candidates - 1) {
        int v = __builtin_ctz(candidates);
        cliques(candidates & (candidates - 1) & adj[v], clique | 1u << v, missing - 1);
    }
}

int main(int argc, char **argv) {
    int k = atoi(argv[1]);
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        const char *p = line;
        int bits = 0, c = 0;
        n = *p++ - 63;
        memset(adj, 0, sizeof adj);
        for (int j = 1; j < n; j++)
            for (int i = 0; i < j; i++) {
                if (!bits) { c = *p++ - 63; bits = 6; }
                if (c >> --bits & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
            }
        cliques((1u << n) - 1, 0, k);
    }
    return 0;
}
