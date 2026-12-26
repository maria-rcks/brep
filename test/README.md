# Testing grep, find and rg

Run these on a VM, never on a machine people work on. `setup.sh` turns a fresh Ubuntu VM into one with Blood 0.0.22 and a Debian 13 root in `/srv/deb`, which holds the original tools at the versions to match, with `wrap.c` in front of them to count calls handed over.

| File | What it does |
|---|---|
| `rg.py` | compare the native rg to ripgrep on a small source tree, stdin and error cases |
| `fuzz.py` | random calls to both programs, comparing output, errors and exit code |
| `large.py` | random large files, which threads search in parts: borders, long lines, zero bytes, broken text |
| `put-back.sh` | `-f` with large lists, slow, shared and repeated pipes, and no room to keep what was read |
| `pattern-files.py` | `-f` with files, standard input and pipes, also for calls that go to the original after ours read them |
| `wrong.py` | broken patterns, options and expressions, without an original: messages, codes, and no file lost |
| `sets.py` | random `[...]` for grep and for find -name |
| `locked.py` | find in folders that may be read but not entered: which tests look at a file |
| `patterns.py` | random patterns on many short lines at once, for what GNU grep and glibc read in their own way |
| `grep-hard.sh`, `find-hard.sh` | huge folders, paths over 4096 bytes, holes, closed pipes, full disks, signals, shared input |
| `failed-output.sh` | what both say, and in which order, when standard output is full, closed or a pipe nobody reads |
| `locales.py` | every mix of locale variables a login may set, installed or not |
| `terminal.py` | colour, and input and output on a terminal, with names that it can't show |
| `changes.py` | `-exec`, `-ok`, `-delete` and `-depth` on made-up trees: output, exit code and everything that is left |
| `loops.sh` | folders mounted below themselves: every walk, `-delete` and `-exec`, and a file system that doesn't say what a file is |
| `early.sh` | how soon output comes, and how much is walked when the reader leaves |
| `edges.sh` | ignored signals, questions that can not be asked, overlong paths, moved folders, ranges, threads that do not start, a folder that is gone when it is looked at |
| `stops.sh` | find is stopped while it deletes: what is left, and what the record says |
| `failing.sh` | one call to the kernel fails while find deletes |
| `swapped.py` | `-delete`, and then only looking, while somebody swaps folders for links, moves and deletes them |
| `few-files.sh` | few open files allowed, in a container where all threads share them |
| `many-patterns.sh` | 2 to 500 patterns, in a file and in a folder: same answers, and not much slower |
| `slow.sh` | endless lines, growing files, late zero bytes, files in `/proc`, a disk with a bad block and little memory: same answers, and not much slower |
| `archive.py` | a damaged archive of locales |
| `original.sh` | ours in the place of the original, or without one: a clear message, and never a loop |
| `stream.py` | when output appears on slow input, and odd kinds of standard input |
| `suites.sh` | fetches GNU's own test suites and runs them on the originals and on ours |
| `climb.py`, `opponents.sh` | times every kind of call beside GNU, ripgrep, ugrep, fd and Blood's bgrep and bfd, which the second one fetches |
| `heap.c` | the allocator and the copying in `heap.c` and `copy.c`, on many threads |
| `time.sh`, `time.c` | times ours beside the originals, in turn, reading their output through a pipe |

Two builds need fuzzing, because small inputs never reach the engine or the threads in the normal one. For the second, set `SMALL`, `TINY` and `TINY_BARE` in `grep/match.blood` and `ALONE_NS` in `find/walk.blood` and `grep/tree.blood` to 0, in `grep/parts.blood` `SPLIT_FROM` to 65536 and `LEAST` and `READ` to 98304, and `FILE_PIECE` in `lib/tree.blood` to 98304.

Never time grep with its output going to `/dev/null`: GNU grep notices and stops at the first match.
