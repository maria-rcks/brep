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
/* Opens what `name` leads to from an open folder, through any number of folders but never through a link:
   somebody may put one in the place of a folder at any time. Where the kernel or a container refuses the
   call for that, it goes one name at a time. */
int core_open_below(int folder, const char *name, ul size, int flags) {
  static int refused;
  char text[4096];
  int at = folder;
  for (;;) {
    int slow = __atomic_load_n(&refused, __ATOMIC_RELAXED);
    while (size && *name == '/') name++, size--;
    ul n = size;
    if (slow) { for (n = 0; n < size && name[n] != '/'; ) n++; }
    else if (n >= sizeof text) { for (n = sizeof text - 1; n && name[n] != '/'; ) n--; }
    long r = -36;
    if (n && n < sizeof text) {
      struct { ul flags, mode, resolve; } how = {0x20000 | (ul)(n == size ? flags : 0x290000), 0, 4}; /* O_NOFOLLOW, O_PATH | O_DIRECTORY | O_CLOEXEC, RESOLVE_NO_SYMLINKS */
      __builtin_memcpy(text, name, n);
      text[n] = 0;
      do r = slow ? call4(257, at, text, (long)how.flags, 0) : call4(437, at, text, (long)&how, sizeof how); while (r == -4);
      if (!slow && (r == -38 || r == -1)) { __atomic_store_n(&refused, 1, __ATOMIC_RELAXED); continue; }
    }
    if (at != folder) call4(3, at, 0, 0, 0);
    if (r < 0 || n == size) return (int)r;
    at = (int)r;
    name += n;
    size -= n;
  }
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
