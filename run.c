/* Starting programs for find's -exec, and deleting. Linked with musl. */
typedef unsigned long ul;
extern int vfork(void) __attribute__((returns_twice));
extern int execve(const char *, char *const *, char *const *), waitpid(int, int *, int), fchdir(int), close(int), unlinkat(int, const char *, int);
extern void _exit(int) __attribute__((noreturn));
extern int *__errno_location(void);
extern char **environ;
extern void (*signal(int, void (*)(int)))(int);
#define errno (*__errno_location())
enum { NOENT = 2, INTR = 4, NOEXEC = 8, ACCES = 13, NODEV = 19, NOTDIR = 20, NAMETOOLONG = 36, STALE = 116, TIMEDOUT = 110 };

struct fate { int status, why; };

static ul size(const char *s) { ul n = 0; while (s[n]) n++; return n; }

/* execve, or the shell for a script without a first line that names one. Returns why it failed. */
static int start(const char *path, char **argv, char **shell) {
  execve(path, argv, environ);
  if (errno != NOEXEC) return errno;
  shell[0] = "/bin/sh";
  shell[1] = (char *)path;
  execve(shell[0], shell, environ);
  return errno;
}

/* As execvp of the GNU C library. `room` holds any folder of PATH with the name behind it. */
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

/* Runs `argv` in the open folder `folder`, or here if that is negative, and waits for it. `why` is
   negative when the folder can't be entered. */
void core_run(char **argv, int folder, int no_input, struct fate *f) {
  const char *folders = "/bin:/usr/bin";
  for (char **e = environ; *e; e++) if ((*e)[0] == 'P' && (*e)[1] == 'A' && (*e)[2] == 'T' && (*e)[3] == 'H' && (*e)[4] == '=') { folders = *e + 5; break; }
  ul count = 0;
  while (argv[count]) count++;
  char room[size(folders) + size(argv[0]) + 3], *shell[count + 2];
  for (ul i = 1; i <= count; i++) shell[i + 1] = argv[i];
  volatile int why = 0;
  /* A caller that ignores the end of its children would hide from us how the program ended. */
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
  if (got < 0) f->status = 1 << 8; /* unknown is no success */
  f->why = why;
}

/* A second number for the open folder `fd`, for whoever needs it longer than the walk does. Less than 0
   when there is none to be had. */
extern int fcntl(int, int, ...);
int core_copy_number(int fd) { return fcntl(fd, 1030 /* F_DUPFD_CLOEXEC */, 3); }

/* Deletes `name` in the open folder `folder`. 0, or why not. */
int core_delete(int folder, const char *name, int is_folder) { return unlinkat(folder, name, is_folder ? 0x200 : 0) ? errno : 0; }

/* A file in memory, or -1. */
extern int memfd_create(const char *, unsigned), dup2(int, int);
extern long write(int, const void *, ul), lseek(int, long, int);
int core_memory(void) { return memfd_create("patterns", 1); }

/* Gives the number `onto`, a pipe that `data` was read from, to the file `memory` with the same content, for
   whoever reads it next. Read on by its number it continues at the start, or `at_end`. `/dev/stdin` and
   `/dev/fd/N` open it anew, and so from its start in any case. 0 if that failed. */
int core_put_back(int memory, int onto, const char *data, long size, int at_end) {
  /* A limit on the size of files would end us by this signal. */
  void (*was)(int) = signal(25, (void (*)(int))1);
  long at = 0;
  while (at < size) {
    long n = write(memory, data + at, size - at);
    if (n < 0 && errno == INTR) continue;
    if (n <= 0) break;
    at += n;
  }
  signal(25, was);
  int done = at == size && lseek(memory, 0, at_end ? 2 : 0) >= 0 && dup2(memory, onto) == onto;
  if (memory != onto) close(memory);
  return done;
}

/* Whether standard output is a pipe that nobody reads any more. If that would end a program that writes,
   it ends this one. */
struct ask { int fd; short events, revents; };
extern int poll(struct ask *, ul, int), raise(int);
int core_reader_gone(void) {
  struct ask a = {1, 0, 0};
  if (poll(&a, 1, 0) != 1 || !(a.revents & 8)) return 0;
  raise(13);
  return 1;
}

/* Asks for `-ok`. Whether the question could be written. */
int core_ask(const char *text, long size) {
  for (long at = 0; at < size;) {
    long n = write(2, text + at, size - at);
    if (n < 0 && errno == INTR) continue;
    if (n <= 0) return 0;
    at += n;
  }
  return 1;
}

/* The runtime waits for ever when its first thread can't be started. So this is asked before it needs one,
   and if it fails after all, that ends the process with a message. */
typedef unsigned long thread;
/* The linker's --wrap sends every call of pthread_create here, and __real_ is the C library's. */
extern int __real_pthread_create(thread *, const void *, void *(*)(void *), void *), pthread_join(thread, void **), usleep(unsigned);
static int running;
int __wrap_pthread_create(thread *t, const void *how, void *(*run)(void *), void *with) {
  int why = __real_pthread_create(t, how, run, with);
  for (int i = 0; why && !running && i < 50; i++) {
    usleep(10000);
    why = __real_pthread_create(t, how, run, with);
  }
  if (!why) { running = 1; return 0; }
  if (running) return why;
  static const char no[] = TOOL ": can't start a thread\n";
  core_ask(no, sizeof no - 1);
  _exit(FAILED);
}
static void *nothing(void *p) { return p; }
int core_can_start(void) {
  thread t;
  if (__real_pthread_create(&t, 0, nothing, 0)) return 0;
  pthread_join(t, 0);
  return 1;
}
