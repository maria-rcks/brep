/* Asks the kernel to load files that will be searched soon. When a tree isn't in memory yet, the searching
   threads would wait for the disk most of the time, and there are only as many as there are cores.

   These threads do nothing else: no output, no answer and no error depends on them, and a name that finds
   no room in the queue is left out. */
#define _GNU_SOURCE
#include <fcntl.h>
#include <pthread.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>

#define THREADS 24
#define SLOTS 4096u
#define LONGEST 254
#define MOST (8l << 20) /* of one file at a time */

extern int __pthread_create(pthread_t *, const pthread_attr_t *, void *(*)(void *), void *);

struct slot { char folder, path[LONGEST + 1]; };
static struct slot queue[SLOTS];
static unsigned first, last; /* the next to take, and the next to fill */
static int busy, news, begun;

static void lock(void) {
  while (__atomic_exchange_n(&busy, 1, __ATOMIC_ACQUIRE))
    while (__atomic_load_n(&busy, __ATOMIC_RELAXED)) __builtin_ia32_pause();
}
static void unlock(void) { __atomic_store_n(&busy, 0, __ATOMIC_RELEASE); }

static void *warm(void *unused) {
  (void)unused;
  char room[8192];
  struct slot s;
  syscall(SYS_unshare, 0x400); /* a table of open files of its own */
  for (;;) {
    int seen = __atomic_load_n(&news, __ATOMIC_ACQUIRE), have;
    lock();
    if ((have = first != last)) s = queue[first++ % SLOTS];
    unlock();
    if (!have) {
      syscall(SYS_futex, &news, 128 /* wait, private */, seen, 0, 0, 0);
      continue;
    }
    long fd = syscall(SYS_openat, AT_FDCWD, s.path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_NOCTTY | O_CLOEXEC | (s.folder ? O_DIRECTORY : 0), 0);
    if (fd < 0) continue;
    if (s.folder) while (syscall(SYS_getdents64, fd, room, sizeof room) > 0) ;
    else syscall(SYS_fadvise64, fd, 0l, MOST, POSIX_FADV_WILLNEED);
    syscall(SYS_close, fd);
  }
  return 0;
}

/* Adds the file or folder `path`. The caller wakes the threads with core_warm_go when it has added all. */
void core_warm_add(const char *path, unsigned long size, int folder) {
  if (size > LONGEST) return;
  lock();
  if (last - first < SLOTS) {
    struct slot *s = &queue[last % SLOTS];
    s->folder = (char)folder;
    memcpy(s->path, path, size);
    s->path[size] = 0;
    last++;
  }
  unlock();
}

int core_warm_begun(void) { return __atomic_load_n(&begun, __ATOMIC_RELAXED); }

void core_warm_go(void) {
  if (!__atomic_exchange_n(&begun, 1, __ATOMIC_ACQ_REL)) {
    pthread_attr_t how;
    pthread_t t;
    pthread_attr_init(&how);
    pthread_attr_setdetachstate(&how, PTHREAD_CREATE_DETACHED);
    pthread_attr_setstacksize(&how, 65536);
    for (int i = 0; i < THREADS; i++) if (__pthread_create(&t, &how, warm, 0)) break;
  }
  __atomic_add_fetch(&news, 1, __ATOMIC_RELEASE);
  syscall(SYS_futex, &news, 129 /* wake, private */, THREADS, 0, 0, 0);
}
