/* Starting programs for find's -exec (using vfork for zero extra fds and no page-table copy),
   and the --wrap=pthread_create retry hook for the runtime. Linked with musl. */
typedef unsigned long ul;
extern int vfork(void) __attribute__((returns_twice));
extern int execve(const char *, char *const *, char *const *), waitpid(int, int *, int), fchdir(int), close(int);
extern void _exit(int) __attribute__((noreturn));
extern int *__errno_location(void);
extern char **environ;
extern void (*signal(int, void (*)(int)))(int);
#define errno (*__errno_location())
enum { NOENT = 2, INTR = 4, NOEXEC = 8, ACCES = 13, NODEV = 19, NOTDIR = 20, NAMETOOLONG = 36, STALE = 116, TIMEDOUT = 110 };

struct fate { int status, why; };

static ul size(const char *s) { ul n = 0; while (s[n]) n++; return n; }

static int start(const char *path, char **argv, char **shell) {
  execve(path, argv, environ);
  if (errno != NOEXEC) return errno;
  shell[0] = "/bin/sh";
  shell[1] = (char *)path;
  execve(shell[0], shell, environ);
  return errno;
}

static int search(char **argv, char **shell, const char *folders, char *room) {
  const char *name = argv[0];
  int denied = 0, why = NOENT;
  if (!*name) return NOENT;
  for (const char *p = name; *p; p++) if (*p == '/') return start(name, argv, shell);
  for (const char *p = folders;; p++) {
    ul n = 0;
    while (*p && *p != ':') room[n++] = *p++;
    if (n) room[n++] = '/';
    for (ul i = 0; (room[n + i] = name[i]); i++) ;
    why = start(room, argv, shell);
    if (why == ACCES) denied = 1;
    else if (why != NOENT && why != NOTDIR && why != NODEV && why != STALE && why != TIMEDOUT && why != NAMETOOLONG) return why;
    if (!*p) return denied ? ACCES : why;
  }
}

void core_run(char **argv, int folder, int no_input, struct fate *f) {
  const char *folders = "/bin:/usr/bin";
  for (char **e = environ; *e; e++) if ((*e)[0] == 'P' && (*e)[1] == 'A' && (*e)[2] == 'T' && (*e)[3] == 'H' && (*e)[4] == '=') { folders = *e + 5; break; }
  ul count = 0;
  while (argv[count]) count++;
  char room[size(folders) + size(argv[0]) + 3], *shell[count + 2];
  for (ul i = 1; i <= count; i++) shell[i + 1] = argv[i];
  volatile int why = 0;
  signal(17, (void (*)(int))0);
  int child = vfork();
  if (child == 0) {
    if (folder >= 0 && fchdir(folder)) why = -errno;
    else {
      if (no_input) close(0);
      why = search(argv, shell, folders, room);
    }
    _exit(1);
  }
  f->status = 0;
  if (child < 0) { f->why = errno; return; }
  int got;
  while ((got = waitpid(child, &f->status, 0)) < 0 && errno == INTR) ;
  if (got < 0) f->status = 1 << 8;
  f->why = why;
}

/* What this was started as, for messages. */
extern char *program_invocation_name;
ul core_name(char *out, ul size) {
  ul n = 0;
  for (const char *p = program_invocation_name; p && p[n] && n < size; n++) out[n] = p[n];
  return n;
}

extern int __real_pthread_create(unsigned long *, const void *, void *(*)(void *), void *), pthread_join(unsigned long, void **), usleep(unsigned);
extern long write(int, const void *, ul);
static int running;
int __wrap_pthread_create(unsigned long *t, const void *how, void *(*run)(void *), void *with) {
  int why = __real_pthread_create(t, how, run, with);
  for (int i = 0; why && !running && i < 50; i++) {
    usleep(10000);
    why = __real_pthread_create(t, how, run, with);
  }
  if (!why) { running = 1; return 0; }
  if (running) return why;
  static const char no[] = TOOL ": can't start a thread\n";
  if (write(2, no, sizeof no - 1)) {}
  _exit(FAILED);
}
static void *nothing(void *p) { return p; }
int core_can_start(void) {
  unsigned long t;
  if (__real_pthread_create(&t, 0, nothing, 0)) return 0;
  pthread_join(t, 0);
  return 1;
}

/* Blood's FFI uses fixed signatures. The format parser supplies one
   conversion, with literal width and precision and no positional arguments. */
extern int snprintf(char *, ul, const char *, ...);
int core_format(char *out, ul size, const char *format, const char *value, ul number, double ratio) {
  switch (format[__builtin_strlen(format)-1]) {
    case 'o': return snprintf(out, size, format, (unsigned)number);
    case 'd': return snprintf(out, size, format, (int)number);
    case 'g': return snprintf(out, size, format, ratio);
    default: return snprintf(out, size, format, value);
  }
}

extern double strtod(const char *, char **);
/* A number as C has it. Too large a one is no number, as for gnulib's xstrtod. */
int core_real(const char *text, double *into) {
  char *end;
  errno = 0;
  *into = strtod(text, &end);
  return end == text || *end || (*into != 0 && errno == 34);
}
