/* memcpy, memmove and memset with AVX2, in place of musl's plain ones. Most copies here are parts of
   lines, so short ones come first and take two overlapping moves instead of a loop. */
#include <immintrin.h>
#include <stddef.h>
#include <string.h>

#define L16(p) _mm_loadu_si128((const __m128i *)(p))
#define S16(p, v) _mm_storeu_si128((__m128i *)(p), v)
#define L32(p) _mm256_loadu_si256((const __m256i *)(p))
#define S32(p, v) _mm256_storeu_si256((__m256i *)(p), v)

typedef unsigned long long __attribute__((may_alias, aligned(1))) u64;
typedef unsigned __attribute__((may_alias, aligned(1))) u32;
typedef unsigned short __attribute__((may_alias, aligned(1))) u16;

/* Up to 128 bytes: everything is loaded before anything is stored, so overlap doesn't matter. */
static inline __attribute__((always_inline)) void few(unsigned char *d, const unsigned char *s, size_t n) {
  if (n >= 65) {
    __m256i a = L32(s), b = L32(s + 32), c = L32(s + n - 64), e = L32(s + n - 32);
    S32(d, a); S32(d + 32, b); S32(d + n - 64, c); S32(d + n - 32, e);
  } else if (n >= 33) {
    __m256i a = L32(s), b = L32(s + n - 32);
    S32(d, a); S32(d + n - 32, b);
  } else if (n >= 16) {
    __m128i a = L16(s), b = L16(s + n - 16);
    S16(d, a); S16(d + n - 16, b);
  } else if (n >= 8) {
    unsigned long long a = *(u64 *)s, b = *(u64 *)(s + n - 8);
    *(u64 *)d = a; *(u64 *)(d + n - 8) = b;
  } else if (n >= 4) {
    unsigned a = *(u32 *)s, b = *(u32 *)(s + n - 4);
    *(u32 *)d = a; *(u32 *)(d + n - 4) = b;
  } else if (n >= 2) {
    unsigned short a = *(u16 *)s, b = *(u16 *)(s + n - 2);
    *(u16 *)d = a; *(u16 *)(d + n - 2) = b;
  } else if (n) {
    *d = *s;
  }
}

void *memmove(void *dst, const void *src, size_t n) {
  unsigned char *d = dst;
  const unsigned char *s = src;
  if (n <= 128) { few(d, s, n); return dst; }
  if ((size_t)(d - s) >= n) {
    __m256i a = L32(s + n - 128), b = L32(s + n - 96), c = L32(s + n - 64), e = L32(s + n - 32);
    unsigned char *end = d + n;
    /* From the front. The last 128 bytes are loaded already, in case this writes over them. */
    for (; n > 128; n -= 128, d += 128, s += 128) {
      __m256i w = L32(s), x = L32(s + 32), y = L32(s + 64), z = L32(s + 96);
      S32(d, w); S32(d + 32, x); S32(d + 64, y); S32(d + 96, z);
    }
    S32(end - 128, a); S32(end - 96, b); S32(end - 64, c); S32(end - 32, e);
  } else {
    __m256i a = L32(s), b = L32(s + 32), c = L32(s + 64), e = L32(s + 96);
    for (; n > 128; n -= 128) {
      __m256i w = L32(s + n - 32), x = L32(s + n - 64), y = L32(s + n - 96), z = L32(s + n - 128);
      S32(d + n - 32, w); S32(d + n - 64, x); S32(d + n - 96, y); S32(d + n - 128, z);
    }
    S32(d, a); S32(d + 32, b); S32(d + 64, c); S32(d + 96, e);
  }
  return dst;
}

void *memcpy(void *restrict dst, const void *restrict src, size_t n) {
  if (n <= 128) { few(dst, src, n); return dst; }
  return memmove(dst, src, n);
}

void *memset(void *dst, int c, size_t n) {
  unsigned char *d = dst;
  if (n < 32) {
    unsigned long long v = 0x0101010101010101ull * (unsigned char)c;
    if (n >= 16) { S16(d, _mm_set1_epi8((char)c)); S16(d + n - 16, _mm_set1_epi8((char)c)); }
    else if (n >= 8) { *(u64 *)d = v; *(u64 *)(d + n - 8) = v; }
    else if (n >= 4) { *(u32 *)d = (unsigned)v; *(u32 *)(d + n - 4) = (unsigned)v; }
    else if (n >= 2) { *(u16 *)d = (unsigned short)v; *(u16 *)(d + n - 2) = (unsigned short)v; }
    else if (n) *d = (unsigned char)c;
    return dst;
  }
  __m256i v = _mm256_set1_epi8((char)c);
  unsigned char *last = d + n - 32;
  for (; d < last; d += 32) S32(d, v);
  S32(last, v);
  return dst;
}
