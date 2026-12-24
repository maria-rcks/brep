/* Has the original look at some lines, for grep/asked.blood. In a file of its own, so that only grep holds it. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

extern void core_hand_over(char **argv); /* from start.c: becomes the original, or returns */
enum { MISSING = 113 };

/* Runs the original with the `size` bytes at `data` as its standard input. The number of an open file with what it
   prints, from the start. -2 when there is no original, and -1 when it can't be started or says that something is
   wrong. */
int core_ask_original(char **argv, const char *data, long size) {
  int in = memfd_create("lines", MFD_CLOEXEC), out = in < 0 ? -1 : memfd_create("answer", MFD_CLOEXEC), status = -1;
  if (out < 0) { if (in >= 0) close(in); return -1; }
  long at = 0;
  while (at < size) {
    long n = write(in, data + at, size - at);
    if (n < 0 && errno == EINTR) continue;
    if (n <= 0) break;
    at += n;
  }
  if (at == size && lseek(in, 0, SEEK_SET) == 0) {
    /* A caller that ignores the end of its children would hide from us how this one ended. */
    signal(SIGCHLD, SIG_DFL);
    int child = vfork();
    if (child == 0) {
      int null = open("/dev/null", O_RDWR);
      if (dup2(in, 0) != 0 || dup2(out, 1) != 1 || dup2(null, 2) != 2) _exit(2);
      core_hand_over(argv);
      _exit(MISSING);
    }
    while (child > 0 && waitpid(child, &status, 0) < 0 && errno == EINTR) ;
    if (child < 0) status = -1;
  }
  close(in);
  if (status != -1 && WIFEXITED(status) && WEXITSTATUS(status) < 2 && lseek(out, 0, SEEK_SET) == 0) return out;
  close(out);
  return status != -1 && WIFEXITED(status) && WEXITSTATUS(status) == MISSING ? -2 : -1;
}

int core_has_original(void) {
  char *argv[] = {"grep", "-q", "", 0};
  int fd = core_ask_original(argv, "\n", 1);
  if (fd >= 0) close(fd);
  return fd != -2;
}
