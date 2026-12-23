/* Starting programs for find's -exec, and deleting. Linked with musl. */
typedef unsigned long ul;
extern int vfork(void) __attribute__((returns_twice));
extern int execve(const char *, char *const *, char *const *), waitpid(int, int *, int), fchdir(int), close(int), unlinkat(int, const char *, int);
extern void _exit(int) __attribute__((noreturn));
extern int *__errno_location(void);
extern char **environ;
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
  while (waitpid(child, &f->status, 0) < 0 && errno == INTR) ;
  f->why = why;
}

/* Deletes `name` in the open folder `folder`. 0, or why not. */
int core_delete(int folder, const char *name, int is_folder) { return unlinkat(folder, name, is_folder ? 0x200 : 0) ? errno : 0; }

/* A file in memory, or -1. */
extern int memfd_create(const char *, unsigned), dup2(int, int), pipe2(int *, int), fcntl(int, int, ...);
enum { MOST_PIPED = 1 << 20 };
extern long write(int, const void *, ul), lseek(int, long, int);
int core_memory(void) { return memfd_create("patterns", 1); }

/* Puts `data`, which was read from the pipe `onto`, back there. As a pipe again when it holds that much,
   because `/dev/stdin` opens a file a second time from its start. Else as the file `memory`. 0 if that
   failed. */
int core_put_back(int memory, int onto, const char *data, long size) {
  int ends[2];
  if (size <= MOST_PIPED && pipe2(ends, 02000000) == 0) {
    if (size <= 65536 || fcntl(ends[0], 1031, MOST_PIPED) >= size) {
      long n = size ? write(ends[1], data, size) : 0;
      close(ends[1]);
      int done = n == size && dup2(ends[0], onto) == onto;
      close(ends[0]);
      close(memory);
      return done;
    }
    close(ends[0]);
    close(ends[1]);
  }
  for (long at = 0; at < size;) {
    long n = write(memory, data + at, size - at);
    if (n <= 0) return 0;
    at += n;
  }
  int done = lseek(memory, 0, 0) == 0 && dup2(memory, onto) == onto;
  close(memory);
  return done;
}
