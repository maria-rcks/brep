/* Opening files by their name in an open folder, without copying the name to the heap first. */
typedef unsigned long ul;

static long call4(long n, long a, const void *b, long c, long d) {
  long r;
  register long r10 __asm__("r10") = d;
  __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c), "r"(r10) : "rcx", "r11", "memory");
  return r;
}

/* The descriptor, or the negated error. A call that a signal ends is made again. */
int core_open_in(int folder, const char *name, ul size, int flags) {
  char text[4096];
  long r;
  if (size >= sizeof text) return -36; /* ENAMETOOLONG */
  __builtin_memcpy(text, name, size);
  text[size] = 0;
  do r = call4(257, folder, text, flags, 0); while (r == -4);
  return (int)r;
}
/* The same for a folder, but only if nothing is mounted there: then it can't be one of those it lies in.
   -18 (EXDEV) when something is, and other errors also where the kernel doesn't know this call. */
int core_open_near(int folder, const char *name, ul size, int flags) {
  struct { ul flags, mode, resolve; } how = {(ul)flags, 0, 1}; /* RESOLVE_NO_XDEV */
  char text[4096];
  if (size >= sizeof text) return -36;
  __builtin_memcpy(text, name, size);
  text[size] = 0;
  return (int)call4(437, folder, text, (long)&how, sizeof how);
}
/* How many blocks this process had to wait for the disk to read, or 0. */
long core_blocks_read(void) {
  long use[18] = {0}; /* struct rusage: two times, then numbers, of which ru_inblock is the eighth */
  call4(98, 0, use, 0, 0);
  return use[11];
}
/* Lets a moment pass without giving up the core. */
void core_relax(void) { for (int i = 0; i < 8; i++) __builtin_ia32_pause(); }
void core_close(int fd) { call4(3, fd, 0, 0, 0); }
