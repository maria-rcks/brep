/* Finds the lines that may be in a table of whole lines, for grep -F -x: those whose length and first
   eight bytes occur in it. Newlines are found 32 bytes at a time. */
#include <immintrin.h>
#include <stdint.h>

/* `filter` begins with a byte for each length, the last for all from 255 on, and then has a bit for each
   value of `mix`, 2 to the power of 64 - `shift`. */
enum { LENGTHS = 256 };

static inline uint64_t head(const uint8_t *p, uint64_t n) {
  uint64_t v = *(const uint64_t *)p;
  return n < 8 ? v & ((1ull << (n * 8)) - 1) : v;
}
static inline uint32_t mix(uint64_t v, unsigned shift) { return (uint32_t)((v * 0x9E3779B97F4A7C15ull) >> shift); }

/* Adds a line to the filter. Eight bytes can be read from `p` on. */
void core_filter_add(uint8_t *filter, const uint8_t *p, uint64_t n, unsigned shift) {
  uint32_t b = mix(head(p, n), shift);
  filter[n < 255 ? n : 255] = 1;
  filter[LENGTHS + (b >> 3)] |= (uint8_t)(1u << (b & 7));
}

/* The next such line of `d` that begins at `span[0]` or later. Its place goes into `span`, without the
   newline, or `n` twice when there is none. Each line ends with a newline. */
struct span { uint64_t from, to; };
void core_filter_next(const uint8_t *filter, const uint8_t *d, uint64_t n, unsigned shift, struct span *span) {
  uint64_t from = span->from, at = from;
  const __m256i newline = _mm256_set1_epi8('\n');
#define TEST(end) do { \
    uint64_t e = (end), len = e - from; \
    if (filter[len < 255 ? len : 255]) { \
      uint32_t b = from + 8 <= n ? mix(head(d + from, len), shift) : 0; \
      if (from + 8 > n || (filter[LENGTHS + (b >> 3)] >> (b & 7) & 1)) { span->from = from; span->to = e; return; } \
    } \
    from = e + 1; \
  } while (0)
  for (; at + 32 <= n; at += 32) {
    uint32_t m = (uint32_t)_mm256_movemask_epi8(_mm256_cmpeq_epi8(_mm256_loadu_si256((const __m256i *)(d + at)), newline));
    for (; m; m &= m - 1) TEST(at + (uint64_t)__builtin_ctz(m));
  }
  for (; at < n; at++) if (d[at] == '\n') TEST(at);
  span->from = span->to = n;
}
