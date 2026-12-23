/* The first code of the static binary, built for any x86-64. The rest needs AVX2 and its companions,
   so on a processor without them the original runs instead, with every word and variable unchanged. */
typedef unsigned long ul;

static long call4(long n, const void *a, const void *b, const void *c, long d) {
  long r;
  register long r10 __asm__("r10") = d;
  __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c), "r"(r10) : "rcx", "r11", "memory");
  return r;
}
static long call3(long n, const void *a, const void *b, const void *c) { return call4(n, a, b, c, 0); }

/* The path this program was started by (AT_EXECFN). */
static const char *started_as;

/* Every tool written in Blood by the same authors carries this near the start of its file, and none
   starts a file that has it in place of an original. */
__attribute__((used, section(".note.blood-tool"), aligned(4))) static const struct { unsigned name, text, kind; char who[12], what[8]; } start_mark = {
    sizeof "blood-tool", sizeof "brep", 1, "blood-tool", "brep"};

/* Whether `path` is no original: missing, this very program under whatever name, one with the mark, or
   a file that can't be read to find out. */
int core_is_ours(const char *path) {
  ul mine[32], other[32]; /* struct stat is 144 bytes and begins with the device and the file number */
  if (call4(262, (void *)-100, path, other, 0)) return 1;
  if (started_as && !call4(262, (void *)-100, started_as, mine, 0) && mine[0] == other[0] && mine[1] == other[1]) return 1;
  long fd = call3(2, path, (void *)0x80000, 0);
  if (fd < 0) return 1;
  char head[1024];
  long have = 0, got;
  while (have < 1024 && (got = call3(0, (void *)fd, head + have, (void *)(1024 - have))) > 0) have += got;
  call3(3, (void *)fd, 0, 0);
  for (long at = 0; at + 10 <= have; at++) {
    int n = 0;
    while (n < 10 && head[at + n] == start_mark.who[n]) n++;
    if (n == 10) return 1;
  }
  return 0;
}

static void cpuid(unsigned leaf, unsigned *b, unsigned *c) {
  unsigned a = leaf, d;
  *c = 0;
  __asm__ volatile("cpuid" : "+a"(a), "=b"(*b), "+c"(*c), "=d"(d));
}

static int fast_enough(void) {
  unsigned b, c, lo, hi;
  cpuid(1, &b, &c);
  /* FMA, MOVBE, OSXSAVE, F16C */
  if ((c & 0x28401000u) != 0x28401000u) return 0;
  __asm__ volatile("xgetbv" : "=a"(lo), "=d"(hi) : "c"(0));
  if ((lo & 6) != 6) return 0;
  cpuid(7, &b, &c);
  /* BMI1, AVX2, BMI2 */
  return (b & 0x128u) == 0x128u;
}

static const char *base(const char *s) {
  const char *r = s;
  for (; *s; s++) if (*s == '/') r = s + 1;
  return r;
}

/* sp: argc, argv..., 0, envp..., 0, auxv... */
__attribute__((used)) void core_gate(ul *sp) {
  char **argv = (char **)(sp + 1), **envp = argv + sp[0] + 1;
  ul *aux = (ul *)envp;
  while (*aux) aux++;
  for (aux++; aux[0]; aux += 2) if (aux[0] == 31) started_as = (const char *)aux[1];
  if (fast_enough()) return;
  /* The path that was run knows the tool even under another name; then what it was called. */
  const char *names[2] = {started_as ? started_as : "", sp[0] ? argv[0] : ""};
  static const char *const dirs[] = {"/usr/bin/", "/bin/", "/usr/sbin/", "/sbin/"};
  for (int i = 0; i < 8; i++) {
    char path[300];
    int n = 0;
    for (const char *p = dirs[i & 3]; *p; p++) path[n++] = *p;
    for (const char *p = base(names[i >> 2]); *p && n < 299; p++) path[n++] = *p;
    path[n] = 0;
    if (!core_is_ours(path)) call3(59, path, argv, envp);
  }
  static const char no[] = "brep: this processor lacks AVX2, and there is no original to run instead\n";
  call3(1, (void *)2, no, (void *)(sizeof no - 1));
  call3(231, (void *)127, 0, 0);
}

__asm__(".globl core_start\ncore_start:\n xor %ebp, %ebp\n mov %rsp, %rdi\n mov %rsp, %rbx\n mov %rdx, %r12\n and $-16, %rsp\n"
        " call core_gate\n mov %rbx, %rsp\n mov %r12, %rdx\n jmp _start\n");
