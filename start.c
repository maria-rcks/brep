/* The first code of the static binary, built for any x86-64. The rest needs AVX2 and its companions,
   so on a processor without them the original runs instead, with every word and variable unchanged. The
   way to the original is here too, for all processors. The build sets TOOL and disables handover for rg. */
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

#ifndef NATIVE_ONLY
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

static int holds(const char *h, long n, const char *text, long size) {
  for (long i = 0; i + size <= n; i++) if (same(h + i, text, size)) return 1;
  return 0;
}
static int has_mark(const char *h, long n) { return holds(h, n, start_mark.who, sizeof "blood-tool"); }

static int in_word(char c) {
  if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')) return 1;
  for (const char *p = "_/.-+@%:,"; *p; p++) if (c == *p) return 1;
  return 0;
}

/* Whether a script leads to one of ours: by the program in its first line, by a path, or by the word
   `brep`, but not in a comment. */
static int leads_to_us(const char *h, long n) {
  char head[1024], word[256];
  long at = 2;
  while (at < n) {
    long k = 0;
    if (h[at] == '\n') {
      at++;
      while (at < n && (h[at] == ' ' || h[at] == '\t')) at++;
      if (at < n && h[at] == '#') while (at < n && h[at] != '\n') at++;
      continue;
    }
    while (at + k < n && k < 255 && in_word(h[at + k])) { word[k] = h[at + k]; k++; }
    word[k] = 0;
    if (k == 4 && same(word, "brep", 4)) return 1;
    if (word[0] == '/' && has_mark(head, head_of(word, head, sizeof head))) return 1;
    at += k ? k : 1;
  }
  return 0;
}

/* The path this program was started by (AT_EXECFN). */
static const char *started_as;

struct file { ul device, number; }; /* struct stat is 144 bytes and begins with these */
static int look(const char *path, struct file *f) {
  ul st[32];
  f->device = f->number = 0;
  if (!path || call3(4, path, st, 0)) return 0;
  f->device = st[0];
  f->number = st[1];
  return 1;
}
static int is(const struct file *a, const struct file *b) { return a->number && a->device == b->device && a->number == b->number; }

/* Becomes the original, or returns when there is none. The original finds everything as the caller left it.

   It must not be one of ours, or they would start each other without end. Ours carry the mark. A copy that
   lost it, is packed or can't be read doesn't show what it is, and is started: if it is this program, it
   runs from the very file that it would start next, and knows that. A script that calls the tool by its
   name calls itself, with or without us. */
static void hand_over(char **argv, char **envp) {
  static const char *const places[] = {"/usr/bin/" TOOL, "/bin/" TOOL};
  struct file me, at[2];
  char h[1024];
  int mine = 2;
  look(started_as, &me);
  for (int i = 1; i >= 0; i--) if (look(places[i], &at[i]) && is(&me, &at[i])) mine = i;
  for (int i = 0; i < 2; i++) {
    if (!at[i].number || is(&me, &at[i]) || (i && is(&at[0], &at[i]))) continue;
    long n = head_of(places[i], h, sizeof h);
    if (has_mark(h, n)) continue;
    if (n >= 64 && same(h, "\177ELF", 4) && *(ul *)(h + 24) == (ul)core_start) continue;
    if (n > 2 && h[0] == '#' && h[1] == '!' && leads_to_us(h, n)) continue;
    /* Two hidden copies could start each other: from the second there is no way back to the first. */
    if (mine < 2 && i < mine && (n < 0 || holds(h, n, "UPX!", 4))) continue;
    call3(59, places[i], argv, envp);
  }
}
void core_hand_over(char **argv) { hand_over(argv, environ); }
#endif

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

/* The top of a stack of our own where the caller allows little, as with `ulimit -s 64`, or 0. The arguments and
   the environment take their part of it too, and long expressions need more than others. The limit itself stays, for whoever is started from here. */
static char *own_stack(void) {
  enum { ROOM = 8 << 20 };
  ul limit[2] = {0, 0};
  if (call3(97, (void *)3, limit, 0) || limit[0] >= (4 << 20)) return 0;
  register long flags __asm__("r10") = 0x4022, fd __asm__("r8") = -1, from __asm__("r9") = 0; /* private, anonymous, no reserve */
  long r;
  __asm__ volatile("syscall" : "=a"(r) : "a"(9L), "D"(0L), "S"((long)ROOM), "d"(3L), "r"(flags), "r"(fd), "r"(from) : "rcx", "r11", "memory");
  return r < 0 && r > -4096 ? 0 : (char *)r + ROOM;
}

/* sp: argc, argv..., 0, envp..., 0, auxv... Returns the stack to go on with, this one or our own with a copy of
   all that at its top, as the kernel would leave it. */
__attribute__((used)) char *core_gate(ul *sp) {
  char **envp = (char **)(sp + 1) + sp[0] + 1;
  ul *aux = (ul *)envp;
  while (*aux) aux++;
  for (aux++; aux[0]; aux += 2) {
#ifndef NATIVE_ONLY
    if (aux[0] == 31) started_as = (const char *)aux[1];
#endif
  }
  if (fast_enough()) {
    char *top = own_stack();
    ul size = (ul)(aux + 2 - sp), *to = (ul *)((ul)(top - size * 8) & ~15ul);
    if (!top || size > (4 << 20) / 8) return (char *)sp;
    for (ul i = 0; i < size; i++) __asm__ volatile("movq %1, %0" : "=m"(to[i]) : "r"(sp[i]));
    return (char *)to;
  }
#ifdef NATIVE_ONLY
  static const char no[] = TOOL ": this processor lacks AVX2\n";
#else
  hand_over((char **)(sp + 1), envp);
  static const char no[] = TOOL ": this processor lacks AVX2, and there is no original to run instead\n";
#endif
  call3(1, (void *)2, no, (void *)(sizeof no - 1));
  call3(231, (void *)127, 0, 0);
  return 0;
}

__asm__(".globl core_start\ncore_start:\n xor %ebp, %ebp\n mov %rsp, %rdi\n mov %rdx, %r12\n and $-16, %rsp\n"
        " call core_gate\n mov %rax, %rsp\n mov %r12, %rdx\n xor %ebp, %ebp\n jmp _start\n");
