/* Check CPU support before entering the x86-64-v3 binary. */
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
  for (aux++; aux[0]; aux += 2) {}
  if (fast_enough()) {
    char *top = own_stack();
    ul size = (ul)(aux + 2 - sp), *to = (ul *)((ul)(top - size * 8) & ~15ul);
    if (!top || size > (4 << 20) / 8) return (char *)sp;
    for (ul i = 0; i < size; i++) __asm__ volatile("movq %1, %0" : "=m"(to[i]) : "r"(sp[i]));
    return (char *)to;
  }
  static const char no[] = TOOL ": this processor lacks AVX2\n";
  call3(1, (void *)2, no, (void *)(sizeof no - 1));
  call3(231, (void *)127, 0, 0);
  return 0;
}

__asm__(".globl core_start\ncore_start:\n xor %ebp, %ebp\n mov %rsp, %rdi\n mov %rdx, %r12\n and $-16, %rsp\n"
        " call core_gate\n mov %rax, %rsp\n mov %r12, %rdx\n xor %ebp, %ebp\n jmp _start\n");
