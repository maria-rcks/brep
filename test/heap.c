/* heap SECONDS SEED: random malloc, realloc, calloc, aligned_alloc and free on eight threads, which also
   free each other's blocks. Every block is filled with its own pattern and checked before it goes.
   Build with: musl-gcc -static -O1 -march=x86-64-v3 -fno-builtin -I$(gcc -print-file-name=include) heap.c ../heap.c ../copy.c */
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <malloc.h>
#define SLOTS 4096
struct block { unsigned char *p; size_t n; unsigned char tag; };
static struct block slots[SLOTS];
static atomic_flag locks[SLOTS];
static atomic_ulong calls;
static double until;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static void bad(const char *s) { fprintf(stderr, "heap: %s\n", s); abort(); }
static void check(struct block *b, size_t n) { for (size_t i = 0; i < n; i++) if (b->p[i] != b->tag) bad("a block was written over"); }
static void *run(void *a) {
  uint64_t r = (uintptr_t)a * 0x9E3779B97F4A7C15u + 1; unsigned long k = 0;
#define R() (r ^= r << 13, r ^= r >> 7, r ^= r << 17)
  for (; k % 4096 || now() < until; k++) {
    int i = R() % SLOTS; while (atomic_flag_test_and_set(&locks[i])) ;
    struct block *b = &slots[i]; unsigned w = R() % 100;
    size_t n = w < 10 ? R() % 3 : w < 60 ? R() % 200 : w < 90 ? R() % 9000 : w < 99 ? R() % 300000 : R() % 3000000; unsigned char tag = R();
    if (b->p && R() % 3 == 0) {
      size_t keep = n < b->n ? n : b->n; if (!n) n = keep = 1; if (!b->n) keep = 0;
      unsigned char *q = realloc(b->p, n); if (!q) bad("realloc"); b->p = q; check(b, keep);
    } else {
      if (b->p) { check(b, b->n); free(b->p); }
      unsigned how = R() % 10; size_t to = (size_t)16 << R() % 9;
      if (how == 0) { b->p = calloc(1, n); for (size_t j = 0; j < n; j++) if (b->p[j]) bad("calloc isn't zero"); }
      else if (how == 1) { b->p = aligned_alloc(to, n); if ((uintptr_t)b->p % to) bad("alignment"); }
      else b->p = malloc(n);
      if (!b->p) bad("no memory"); if ((uintptr_t)b->p % 16) bad("alignment"); if (malloc_usable_size(b->p) < n) bad("size");
    }
    b->n = n; b->tag = tag; memset(b->p, tag, n);
    atomic_flag_clear(&locks[i]);
  }
  atomic_fetch_add(&calls, k); return 0;
}
/* memmove against a plain one, at every length and overlap that matters. */
static void moves(void) {
  static unsigned char a[2048], b[2048], t[2048];
  for (int n = 0; n < 600; n++) for (int d = -140; d <= 140; d += n < 70 ? 1 : 7) {
    for (int i = 0; i < 2048; i++) a[i] = b[i] = (unsigned char)(i * 7 + n);
    memmove(a + 700 + d, a + 700, n);
    for (int i = 0; i < n; i++) t[i] = b[700 + i];
    for (int i = 0; i < n; i++) b[700 + d + i] = t[i];
    for (int i = 0; i < 2048; i++) if (a[i] != b[i]) bad("memmove");
    memset(a + 300, n, n); for (int i = 0; i < 2048; i++) if (a[i] != (i >= 300 && i < 300 + n ? (unsigned char)n : b[i])) bad("memset");
  }
}
int main(int c, char **v) {
  moves(); until = now() + atof(v[1]); pthread_t t[8];
  for (long i = 0; i < 8; i++) pthread_create(&t[i], 0, run, (void *)(atol(v[2]) * 8 + i + 1));
  for (int i = 0; i < 8; i++) pthread_join(t[i], 0);
  printf("heap: %lu calls, all right\n", calls); return c < 3;
}
