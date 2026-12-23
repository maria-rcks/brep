/* The first code of the static binary, built for any x86-64. The rest needs AVX2 and its companions,
   so on a processor without them the original runs instead, with every word and variable unchanged. The
   way to the original is here too, for all processors. The build sets TOOL to "grep" or "find". */
typedef unsigned long ul;

static long call3(long n, const void *a, const void *b, const void *c) {
  long r;
  __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c) : "rcx", "r11", "memory");
  return r;
}

/* Every tool written in Blood by the same authors carries this near the start of its file, and none
   starts a file that has it in place of an original. strip keeps a note that is loaded. */
__attribute__((used, section(".note.blood-tool"), aligned(4))) static const struct { unsigned name, text, kind; char who[12], what[8]; } start_mark = {
    sizeof "blood-tool", sizeof "brep", 1, "blood-tool", "brep"};

extern void core_start(void);
extern char **environ;

static int same(const char *a, const char *b, long n) {
  for (long i = 0; i < n; i++) if (a[i] != b[i]) return 0;
  return 1;
}

/* The first bytes of the file at `path`, or less than 0. */
static long head_of(const char *path, char *into, long size) {
  long fd = call3(2, path, (void *)0x80000, 0), n;
  if (fd < 0) return fd;
  n = call3(0, (void *)fd, into, (void *)size);
  call3(3, (void *)fd, 0, 0);
  return n;
}

static int has_mark(const char *h, long n) {
  for (long i = 0; i + (long)sizeof "blood-tool" <= n; i++) if (same(h + i, start_mark.who, sizeof "blood-tool")) return 1;
  return 0;
}

/* What the file at `path` is: an original, one of ours, which could hand the call back for ever, or a
   script or a file that can't be read, which may be either. */
enum { ORIGINAL, OURS, UNKNOWN, ABSENT };
static int kind_of(const char *path) {
  char h[1024], runs[256];
  long n = head_of(path, h, sizeof h), at = 2, k = 0;
  if (n < 0) return call3(21, path, (void *)1, 0) == 0 ? UNKNOWN : ABSENT;
  if (has_mark(h, n)) return OURS;
  /* A copy of this very build that lost its notes still starts at the same address. */
  if (n >= 64 && same(h, "\177ELF", 4) && *(ul *)(h + 24) == (ul)core_start) return OURS;
  if (n < 3 || h[0] != '#' || h[1] != '!') return ORIGINAL;
  while (at < n && (h[at] == ' ' || h[at] == '\t')) at++;
  while (at < n && k < 255 && h[at] != ' ' && h[at] != '\t' && h[at] != '\n') runs[k++] = h[at++];
  runs[k] = 0;
  n = head_of(runs, h, sizeof h);
  return n > 0 && has_mark(h, n) ? OURS : UNKNOWN;
}

static long number(const char **s) {
  long n = 0;
  while (**s == ' ') (*s)++;
  while (**s >= '0' && **s <= '9') n = n * 10 + *(*s)++ - '0';
  return n;
}
static char *put_number(char *to, long n) {
  char d[20];
  int k = 0;
  do d[k++] = '0' + n % 10; while (n /= 10);
  while (k) *to++ = d[--k];
  return to;
}

/* Becomes the original, or returns when there is none. What may lead back here gets a note in its
   environment: which tool asked, in which process, and how many times in a row. `exec` keeps the
   process, so its own number there means a circle. So does the ninth time in a row, for a script that
   starts us as a child. */
static void hand_over(char **argv, char **envp) {
  static const char *const places[] = {"/usr/bin/" TOOL, "/bin/" TOOL};
  static const char key[] = "BLOOD_TOOLS_ASKED=" TOOL " ";
  const long asked = sizeof "BLOOD_TOOLS_ASKED=" - 1, mine = sizeof key - 1;
  long all = 0, n = 0, times = 0, me = call3(39, 0, 0, 0);
  int circle = 0;
  while (envp[all]) all++;
  char note[100], *vars[all + 2];
  for (long i = 0; i < all; i++) {
    long k = 0;
    while (k < mine && envp[i][k] == key[k]) k++;
    if (k < asked) { vars[n++] = envp[i]; continue; }
    if (k < mine) continue; /* another tool's */
    const char *s = envp[i] + mine;
    long pid = number(&s);
    times = number(&s);
    circle = pid == me || times >= 8;
  }
  char *end = note;
  for (long k = 0; k < mine; k++) *end++ = key[k];
  end = put_number(end, me);
  *end++ = ' ';
  *put_number(end, times + 1) = 0;
  for (int i = 0; i < 2; i++) {
    int kind = kind_of(places[i]);
    if (kind == OURS || kind == ABSENT || (kind == UNKNOWN && circle)) continue;
    vars[n] = kind == UNKNOWN ? note : 0;
    vars[n + 1] = 0;
    call3(59, places[i], argv, vars);
  }
}
void core_hand_over(char **argv) { hand_over(argv, environ); }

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

/* sp: argc, argv..., 0, envp..., 0, auxv... */
__attribute__((used)) void core_gate(ul *sp) {
  if (fast_enough()) return;
  hand_over((char **)(sp + 1), (char **)(sp + 1) + sp[0] + 1);
  static const char no[] = TOOL ": this processor lacks AVX2, and there is no original to run instead\n";
  call3(1, (void *)2, no, (void *)(sizeof no - 1));
  call3(231, (void *)127, 0, 0);
}

__asm__(".globl core_start\ncore_start:\n xor %ebp, %ebp\n mov %rsp, %rdi\n mov %rsp, %rbx\n mov %rdx, %r12\n and $-16, %rsp\n"
        " call core_gate\n mov %rbx, %rsp\n mov %r12, %rdx\n jmp _start\n");
