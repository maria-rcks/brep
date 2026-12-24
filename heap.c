/* malloc for programs that run a moment with many threads. musl's has one lock for all of them, and
   hands memory back to the kernel at once, which then interrupts every core to flush its mappings.

   Here each thread keeps the blocks it frees, by size, and takes them again without a lock. A thread
   that frees much more than it takes, as the one that prints does, passes its surplus on in batches.
   Memory for blocks under 1 MiB stays with the program until it ends. */
#define _GNU_SOURCE
#include <errno.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>

#define HEADER 16
#define CLASSES 72
#define LARGEST ((size_t)1 << 20)
#define PIECE ((size_t)1 << 16)        /* what a thread takes at a time for small blocks */
#define REGION ((size_t)1 << 22)       /* what is mapped at a time */
#define FIRST ((size_t)3 << 19)        /* the same at the start: less than a huge page, which the
                                          kernel would clear as a whole for the first byte */
#define SURPLUS ((size_t)1 << 19)      /* free bytes of one size that a thread keeps */

enum { LARGE = 0xFFFF, MOVED = 0xFFFE };

/* Before each block. `extra` is the mapped size of a large block, or for one moved to a rarer
   alignment the address of the block it lies in. */
struct head { uint32_t class, check; uint64_t extra; };
#define CHECK 0x62726570u
_Static_assert(sizeof(struct head) == HEADER, "blocks are aligned to 16");

/* A free block. The first of a batch also has the next batch. */
struct item { struct item *next, *batch; };

static __thread struct { struct item *free[CLASSES]; uint32_t count[CLASSES]; char *at, *end; } mine;
static struct { int lock; struct item *batches; } shared[CLASSES];
static struct { int lock; char *at, *end; size_t next; } region = {.next = FIRST};

static void lock(int *l) {
  while (__atomic_exchange_n(l, 1, __ATOMIC_ACQUIRE))
    while (__atomic_load_n(l, __ATOMIC_RELAXED)) __builtin_ia32_pause();
}
static void unlock(int *l) { __atomic_store_n(l, 0, __ATOMIC_RELEASE); }

/* Sizes count the header. Up to 128 bytes in steps of 16, then four to each doubling. */
static inline unsigned class_of(size_t n) {
  if (n <= 128) return (unsigned)((n + 15) / 16);
  unsigned top = 63 - (unsigned)__builtin_clzll(n - 1);
  return 9 + (top - 7) * 4 + (unsigned)(((n - 1) >> (top - 2)) & 3);
}
static inline size_t size_of(unsigned c) {
  if (c <= 8) return (size_t)c * 16;
  unsigned top = 7 + (c - 9) / 4;
  return ((size_t)1 << top) + ((size_t)((c - 9) % 4) + 1) * ((size_t)1 << (top - 2));
}

/* Fresh memory, zeroed by the kernel. */
static char *fresh(size_t n) { /* a multiple of 64, and less than FIRST */
  lock(&region.lock);
  if ((size_t)(region.end - region.at) < n) {
    size_t size = region.next;
    char *p = mmap(0, size, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (p == MAP_FAILED) { unlock(&region.lock); return 0; }
    /* So that behind its header a block lies at a multiple of 64, where the kernel copies faster to. */
    region.at = p + 64 - HEADER;
    region.end = p + size;
    region.next = REGION;
  }
  char *p = region.at;
  region.at += n;
  unlock(&region.lock);
  return p;
}

static __attribute__((noinline)) struct head *refill(unsigned c) {
  if (__atomic_load_n(&shared[c].batches, __ATOMIC_RELAXED)) {
    lock(&shared[c].lock);
    struct item *b = shared[c].batches;
    if (b) shared[c].batches = b->batch;
    unlock(&shared[c].lock);
    if (b) {
      unsigned n = 0;
      mine.free[c] = b->next;
      for (struct item *i = b->next; i; i = i->next) n++;
      mine.count[c] = n;
      return (struct head *)((char *)b - HEADER);
    }
  }
  size_t n = size_of(c);
  if ((size_t)(mine.end - mine.at) < n) {
    if (n > PIECE / 4) return (struct head *)fresh(n);
    char *p = fresh(PIECE);
    if (!p) return 0;
    mine.at = p;
    mine.end = p + PIECE;
  }
  char *p = mine.at;
  mine.at += n;
  return (struct head *)p;
}

/* The runtime reserves many gigabytes at once for some work. They must not end up in a core dump. */
void *mmap(void *at, size_t n, int prot, int flags, int fd, off_t from) {
  long p = syscall(SYS_mmap, at, n, prot, flags, fd, from);
  if (p == -1) return MAP_FAILED;
  if (n >> 30 && prot == PROT_NONE) syscall(SYS_madvise, p, n, MADV_DONTDUMP);
  return (void *)p;
}

static __attribute__((noinline, noreturn, cold)) void exhausted(void) {
  static const char no[] = TOOL ": memory exhausted\n";
  if (write(2, no, sizeof no - 1)) {}
  _exit(FAILED);
}

static void *large(size_t n) {
  if (n > PTRDIFF_MAX - 8192) return 0;
  size_t all = (n + HEADER + 4095) & ~(size_t)4095;
  struct head *h = mmap(0, all, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (h == MAP_FAILED) return 0;
  *h = (struct head){LARGE, CHECK, all};
  return h + 1;
}

void *malloc(size_t n) {
  struct head *h;
  if (n > LARGEST - HEADER) {
    void *p = large(n);
    if (!p) exhausted();
    return p;
  }
  /* Even an empty block needs room for a struct item once it is free. */
  unsigned c = class_of((n < sizeof(struct item) ? sizeof(struct item) : n) + HEADER);
  struct item *i = mine.free[c];
  if (i) {
    mine.free[c] = i->next;
    mine.count[c]--;
    h = (struct head *)i - 1;
  } else if (!(h = refill(c))) exhausted();
  *h = (struct head){c, CHECK, 0};
  return h + 1;
}

static inline struct head *head_of(void *p) {
  struct head *h = (struct head *)p - 1;
  /* Not one of ours, or written over. */
  if (h->check != CHECK) __builtin_trap();
  return h->class == MOVED ? (struct head *)(uintptr_t)h->extra - 1 : h;
}

void free(void *p) {
  if (!p) return;
  struct head *h = head_of(p);
  if (h->class == LARGE) {
    int e = errno;
    munmap(h, h->extra);
    errno = e;
    return;
  }
  unsigned c = h->class;
  if (c >= CLASSES) __builtin_trap();
  /* A second free of the same block then stops the program. */
  h->check = 0;
  struct item *i = (struct item *)(h + 1);
  i->next = mine.free[c];
  mine.free[c] = i;
  if (++mine.count[c] < 4 || mine.count[c] * size_of(c) < SURPLUS) return;
  lock(&shared[c].lock);
  i->batch = shared[c].batches;
  shared[c].batches = i;
  unlock(&shared[c].lock);
  mine.free[c] = 0;
  mine.count[c] = 0;
}

/* How much fits in the block at `p`. */
size_t malloc_usable_size(void *p) {
  if (!p) return 0;
  struct head *h = head_of(p);
  char *end = (char *)h + (h->class == LARGE ? h->extra : size_of(h->class));
  return (size_t)(end - (char *)p);
}

void *realloc(void *p, size_t n) {
  if (!p) return malloc(n);
  if (!n) { free(p); return 0; }
  struct head *h = (struct head *)p - 1;
  size_t have = malloc_usable_size(p);
  if (h->class == LARGE && n > LARGEST - HEADER) {
    if (n > PTRDIFF_MAX - 8192) { errno = ENOMEM; return 0; }
    size_t all = (n + HEADER + 4095) & ~(size_t)4095;
    if (all == h->extra) return p;
    h = mremap(h, h->extra, all, MREMAP_MAYMOVE);
    if (h == MAP_FAILED) exhausted();
    h->extra = all;
    return h + 1;
  }
  /* Stays where it is unless it grows out of the block or would waste most of it. */
  if (n <= have && (have <= 256 || n > have / 4)) return p;
  void *q = malloc(n);
  if (!q) return 0;
  memcpy(q, p, n < have ? n : have);
  free(p);
  return q;
}

void *calloc(size_t a, size_t b) {
  size_t n;
  if (__builtin_mul_overflow(a, b, &n)) { errno = ENOMEM; return 0; }
  void *p = malloc(n);
  if (p && ((struct head *)p - 1)->class != LARGE) memset(p, 0, n);
  return p;
}

void *aligned_alloc(size_t to, size_t n) {
  if (to & (to - 1)) { errno = EINVAL; return 0; }
  if (to <= 16) return malloc(n);
  if (n > PTRDIFF_MAX - to - 8192) { errno = ENOMEM; return 0; }
  char *p = malloc(n + to);
  if (!p) return 0;
  char *q = (char *)(((uintptr_t)p + to - 1) & ~(uintptr_t)(to - 1));
  /* Both are multiples of 16, so a header fits in between. */
  if (q != p) *((struct head *)q - 1) = (struct head){MOVED, CHECK, (uintptr_t)p};
  return q;
}
void *memalign(size_t to, size_t n) { return aligned_alloc(to, n); }
int posix_memalign(void **out, size_t to, size_t n) {
  if (to < sizeof(void *) || (to & (to - 1))) return EINVAL;
  int e = errno;
  void *p = aligned_alloc(to, n);
  errno = e;
  if (!p) return ENOMEM;
  *out = p;
  return 0;
}
