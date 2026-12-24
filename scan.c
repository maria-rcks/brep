/* Tells whether a block holds nothing for grep to look at more closely: no zero byte, and no place where
   a match could be. Newlines are counted on the way. So most files are read once instead of three times.

   Every match holds one of up to eight shapes: a row of places, each with the set of bytes that may stand
   there. Two rare places of a lone shape, or three neighbouring ones of several, are compared 32 bytes at a
   time, and only where all fit the whole shape is. */
#include <immintrin.h>
#include <stdint.h>

enum { SHAPES = 8, PLACES = 32, NEAR = 3 };

struct probe { uint32_t at, plain; uint8_t byte, fold, low[16], high[16]; };
struct plan {
  uint32_t shapes, len[SHAPES], from[SHAPES];
  uint8_t set[SHAPES][PLACES][32];
  struct probe probe[NEAR];
};
uint64_t core_plan_size(void) { return sizeof(struct plan); }

static inline int in(const uint8_t *set, uint8_t b) { return set[b >> 3] >> (b & 7) & 1; }

/* Adds a shape of `len` places. `sets` has 32 bytes for each. */
void core_plan_add(struct plan *p, const uint8_t *sets, uint64_t len) {
  uint32_t s = p->shapes++;
  p->len[s] = (uint32_t)(len < PLACES ? len : PLACES);
  for (uint32_t i = 0; i < p->len[s]; i++) for (int k = 0; k < 32; k++) p->set[s][i][k] = sets[i * 32 + k];
}

static uint32_t common(const uint8_t *set, const uint16_t *often) {
  uint32_t n = 0;
  for (int b = 0; b < 256; b++) if (in(set, (uint8_t)b)) n += often[b];
  return n;
}

/* A probe for one set. `low` and `high` have a common bit for each byte in it. With more than eight
   different rows some share a bit, and then other bytes pass too. */
static void aim(struct probe *q, const uint8_t *set, uint32_t at) {
  uint16_t row[16], kinds[8];
  int first = -1, count = 0, used = 0;
  *q = (struct probe){.at = at};
  for (int b = 0; b < 256; b++) if (in(set, (uint8_t)b)) { if (first < 0) first = b; count++; }
  if (count == 1 || (count == 2 && !(first & 0x20) && in(set, (uint8_t)(first | 0x20)))) {
    q->plain = 1;
    q->fold = count == 2 ? 0x20 : 0;
    q->byte = (uint8_t)(first | q->fold);
    return;
  }
  for (int h = 0; h < 16; h++) {
    row[h] = 0;
    for (int l = 0; l < 16; l++) if (in(set, (uint8_t)(h * 16 + l))) row[h] |= (uint16_t)(1u << l);
    if (!row[h]) continue;
    int k = 0;
    while (k < used && kinds[k] != row[h]) k++;
    if (k == used) { if (used < 8) kinds[used++] = row[h]; else k = 7; }
    q->high[h] |= (uint8_t)(1u << k);
    for (int l = 0; l < 16; l++) if (row[h] >> l & 1) q->low[l] |= (uint8_t)(1u << k);
  }
}

/* Chooses the probes, once all shapes are there. `often` says how common each byte is. */
void core_plan_ready(struct plan *p, const uint16_t *often) {
  if (p->shapes == 1) {
    /* The rarest places. Of two that are equally rare the later one, as neighbours often come together. */
    uint32_t len = p->len[0], n[PLACES], best[NEAR], taken = 0;
    for (uint32_t i = 0; i < len; i++) n[i] = common(p->set[0][i], often);
    for (int k = 0; k < NEAR; k++) {
      best[k] = best[0];
      uint32_t least = ~0u;
      for (uint32_t i = 0; i < len; i++) if (!(taken >> i & 1) && n[i] <= least) { least = n[i]; best[k] = i; }
      taken |= 1u << best[k];
    }
    /* The first is read at whole multiples of 32, and the second behind it. */
    if (best[0] > best[1]) { uint32_t t = best[0]; best[0] = best[1]; best[1] = t; }
    for (int k = 0; k < NEAR; k++) aim(&p->probe[k], p->set[0][best[k]], best[k]);
    return;
  }
  for (int k = 0; k < NEAR; k++) p->probe[k] = (struct probe){.at = (uint32_t)k};
  for (uint32_t s = 0; s < p->shapes; s++) {
    uint32_t len = p->len[s];
    double least = 1e300;
    for (uint32_t i = 0; i == 0 || i + NEAR <= len; i++) {
      double all = 1;
      for (uint32_t k = 0; k < NEAR && i + k < len; k++) all *= common(p->set[s][i + k], often) + 1;
      if (all < least) { least = all; p->from[s] = i; }
    }
    for (uint32_t k = 0; k < NEAR; k++) for (int b = 0; b < 256; b++) {
      if (p->from[s] + k < len && !in(p->set[s][p->from[s] + k], (uint8_t)b)) continue;
      p->probe[k].low[b & 15] |= (uint8_t)(1u << s);
      p->probe[k].high[b >> 4] |= (uint8_t)(1u << s);
    }
  }
}

static int fits(const struct plan *p, uint32_t s, const uint8_t *d, int64_t n, int64_t at) {
  uint32_t len = p->len[s];
  if (at < 0 || at + len > n) return 0;
  for (uint32_t i = 0; i < len; i++) if (!in(p->set[s][i], d[at + i])) return 0;
  return 1;
}
/* Whether a shape fits for one of the places in `m`, from `at` on. `d` is the whole block. */
static __attribute__((noinline)) int any_fits(const struct plan *p, const uint8_t *d, int64_t n, int64_t at, uint32_t m) {
  for (; m; m &= m - 1) {
    int64_t i = at + __builtin_ctz(m);
    if (p->shapes == 1) {
      /* The third probe first: it is likely to tell. */
      int64_t from = i - p->probe[0].at, third = from + p->probe[2].at;
      if (third >= 0 && third < n && in(p->set[0][p->probe[2].at], d[third]) && fits(p, 0, d, n, from)) return 1;
      continue;
    }
    for (uint32_t s = 0; s < p->shapes; s++) if (fits(p, s, d, n, i - p->from[s])) return 1;
  }
  return 0;
}

#define V __m256i
#define INLINE static inline __attribute__((always_inline))
struct ready { V byte, fold, low, high; uint32_t at; };
INLINE struct ready load(const struct probe *q) {
  return (struct ready){_mm256_set1_epi8((char)q->byte), _mm256_set1_epi8((char)q->fold),
                        _mm256_broadcastsi128_si256(_mm_loadu_si128((const __m128i *)q->low)),
                        _mm256_broadcastsi128_si256(_mm_loadu_si128((const __m128i *)q->high)), q->at};
}
INLINE V look(V x, const struct ready *q) {
  const V nibble = _mm256_set1_epi8(15);
  return _mm256_and_si256(_mm256_shuffle_epi8(q->low, _mm256_and_si256(x, nibble)),
                          _mm256_shuffle_epi8(q->high, _mm256_and_si256(_mm256_srli_epi16(x, 4), nibble)));
}
/* How a probe is compared: with one byte, with one in either case, or by its table. */
enum { ONE, CASES, TABLE };
/* Not zero where the probe fits: all ones, or for a table any bit. */
INLINE V fit(V x, const struct ready *q, int kind) {
  if (kind == TABLE) return _mm256_cmpgt_epi8(_mm256_min_epu8(look(x, q), _mm256_set1_epi8(1)), _mm256_setzero_si256());
  return _mm256_cmpeq_epi8(kind == CASES ? _mm256_or_si256(x, q->fold) : x, q->byte);
}

/* 1 if there is nothing in the `n` bytes at `d`, and 0 if there may be. `d` is a multiple of 32, and its
   first `skip` bytes, less than 32, don't count. The byte at `d` is the one at `from` in the `size` bytes
   at `all`. Reads up to PLACES bytes past the last whole 128. */
INLINE int run(const struct plan *p, const uint8_t *d, uint64_t n, unsigned skip, const uint8_t *all, int64_t from, int64_t size, uint64_t *lines, int several, int k0, int k1, int counting) {
  static const uint8_t ones[64] __attribute__((aligned(32))) = {[0 ... 31] = 1};
  const struct ready a = load(&p->probe[0]), b = load(&p->probe[1]), c = load(&p->probe[2]);
  const uint32_t gap = b.at - a.at;
  const V none = _mm256_setzero_si256(), newline = _mm256_set1_epi8('\n');
  /* In place of what doesn't count: neither zero nor a newline. */
  V blank = _mm256_loadu_si256((const V *)(ones + 32 - skip)), sum = none;
  for (uint64_t at = 0; at < n; at += 128) {
    V hit[4], low = _mm256_set1_epi8(-1), some = none, count = none;
    for (int k = 0; k < 4; k++) {
      const uint8_t *q = d + at + 32 * k;
      V x = _mm256_load_si256((const V *)q);
      if (k == 0) { x = _mm256_blendv_epi8(x, blank, _mm256_cmpgt_epi8(blank, none)); blank = none; }
      if (several) {
        hit[k] = _mm256_and_si256(look(x, &a), _mm256_and_si256(look(_mm256_loadu_si256((const V *)(q + 1)), &b), look(_mm256_loadu_si256((const V *)(q + 2)), &c)));
        hit[k] = _mm256_xor_si256(_mm256_cmpeq_epi8(hit[k], none), _mm256_set1_epi8(-1));
      } else hit[k] = _mm256_and_si256(fit(x, &a, k0), fit(_mm256_loadu_si256((const V *)(q + gap)), &b, k1));
      some = _mm256_or_si256(some, hit[k]);
      low = _mm256_min_epu8(low, x);
      if (counting) count = _mm256_sub_epi8(count, _mm256_cmpeq_epi8(x, newline));
    }
    if (_mm256_movemask_epi8(_mm256_or_si256(some, _mm256_cmpeq_epi8(low, none)))) {
      if (_mm256_movemask_epi8(_mm256_cmpeq_epi8(low, none))) return 0;
      for (int k = 0; k < 4; k++) {
        uint32_t m = (uint32_t)_mm256_movemask_epi8(hit[k]);
        if (m && any_fits(p, all, size, from + (int64_t)at + 32 * k, m)) return 0;
      }
    }
    if (counting) sum = _mm256_add_epi64(sum, _mm256_sad_epu8(count, none));
  }
  if (counting) {
    uint64_t t[4];
    _mm256_storeu_si256((V *)t, sum);
    *lines += t[0] + t[1] + t[2] + t[3];
  }
  return 1;
}

static __attribute__((noinline)) int pick(const struct plan *p, const uint8_t *d, uint64_t n, unsigned skip, const uint8_t *all, int64_t from, int64_t size, uint64_t *lines) {
#define RUN(several, a, b, counting) return run(p, d, n, skip, all, from, size, lines, several, a, b, counting)
#define KINDS(counting) do { \
    if (p->shapes > 1) RUN(1, 0, 0, counting); \
    if (p->probe[0].plain && p->probe[1].plain) { if (p->probe[0].fold | p->probe[1].fold) RUN(0, CASES, CASES, counting); RUN(0, ONE, ONE, counting); } \
    if (p->probe[0].plain) RUN(0, CASES, TABLE, counting); \
    if (p->probe[1].plain) RUN(0, TABLE, CASES, counting); \
    RUN(0, TABLE, TABLE, counting); \
  } while (0)
  if (lines) KINDS(1);
  KINDS(0);
}

/* Whether there is nothing in the `size` bytes at `d`. Then their newlines are in `lines`, if that isn't
   null. */
int core_nothing_in(const struct plan *p, const uint8_t *d, uint64_t size, uint64_t *lines) {
  uint8_t rest[128 + 128 + 2 * PLACES] __attribute__((aligned(32)));
  /* Whole blocks from the multiple of 32 at or before `d`. No page ends in between. */
  unsigned skip = (unsigned)((uintptr_t)d & 31);
  uint64_t n = size + skip, body = n > 128 + PLACES ? (n - PLACES) / 128 * 128 : 0, left = n - body;
  const uint8_t *start = d - skip;
  if (lines) *lines = 0;
  if (body && !pick(p, start, body, skip, d, -(int64_t)skip, (int64_t)size, lines)) return 0;
  /* The end lies in a buffer with ones behind it. */
  for (uint64_t i = 0; i < sizeof rest; i += 32) _mm256_store_si256((V *)(rest + i), _mm256_set1_epi8(1));
  if (body) skip = 0;
  __builtin_memcpy(rest + skip, start + body + skip, left - skip);
  return pick(p, rest, left, 0, d, (int64_t)body - (start == d ? 0 : (int64_t)(d - start)), (int64_t)size, lines);
}
int core_nothing(const struct plan *p, const uint8_t *d, uint64_t n) { return core_nothing_in(p, d, n, 0); }

/* Whether `d` holds a letter whose other case takes more or fewer bytes in UTF-8, as `\304\261` does. glibc's
   regex loses its place at those when it ignores case. The list is that of glibc 2.41. */
static int is_uneven(uint8_t b, uint8_t x, uint8_t y) {
  switch (b) {
    case 0xC4: return x == 0xB0 || x == 0xB1;
    case 0xC5: return x == 0xBF;
    case 0xC6: return x == 0x9B;
    case 0xC8: return x == 0xBA || x >= 0xBE;
    case 0xC9: case 0xCA: return x >= 0x80;
    case 0xE1: return (x == 0xB2 && y >= 0x80 && y <= 0x8F) || (x == 0xBA && y == 0x9E) || (x == 0xBE && y == 0xBE);
    case 0xE2: return (x == 0x84 && (y == 0xA6 || y == 0xAA || y == 0xAB)) || (x == 0xB1 && y >= 0xA0);
    case 0xEA: return (x == 0x9E || x == 0x9F) && y >= 0x80;
  }
  return 0;
}
/* Not zero where a byte may begin such a letter. */
INLINE V begins(V x) {
  static const uint8_t low[16] = {0, 2, 2, 0, 1, 1, 1, 0, 1, 1, 3}, high[16] = {[0xC] = 1, [0xE] = 2};
  const V nibble = _mm256_set1_epi8(15);
  V a = _mm256_shuffle_epi8(_mm256_broadcastsi128_si256(_mm_loadu_si128((const __m128i *)low)), _mm256_and_si256(x, nibble));
  V b = _mm256_shuffle_epi8(_mm256_broadcastsi128_si256(_mm_loadu_si128((const __m128i *)high)), _mm256_and_si256(_mm256_srli_epi16(x, 4), nibble));
  return _mm256_and_si256(a, b);
}
int core_has_uneven(const uint8_t *d, uint64_t n) {
  const V none = _mm256_setzero_si256();
  uint64_t at = 0;
  for (; at + 130 <= n; at += 128) {
    V a[4], any = none;
    /* Mostly there is nothing but ASCII. */
    for (int k = 0; k < 4; k++) { a[k] = _mm256_loadu_si256((const V *)(d + at + 32 * k)); any = _mm256_or_si256(any, a[k]); }
    if (!_mm256_movemask_epi8(any)) continue;
    for (int k = 0; k < 4; k++) {
      uint32_t m = ~(uint32_t)_mm256_movemask_epi8(_mm256_cmpeq_epi8(begins(a[k]), none));
      for (; m; m &= m - 1) {
        const uint8_t *p = d + at + 32 * k + __builtin_ctz(m);
        if (is_uneven(p[0], p[1], p[2])) return 1;
      }
    }
  }
  for (; at < n; at++) if (d[at] >= 0xC4 && is_uneven(d[at], at + 1 < n ? d[at + 1] : 0, at + 2 < n ? d[at + 2] : 0)) return 1;
  return 0;
}
