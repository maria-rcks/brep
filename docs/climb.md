# The climb

The goal is every test won against every other program. This is what was tried, so that nobody tries it again. The numbers are medians in ms on the test machine of [numbers.md](numbers.md), old and new in turn in the same run. Only those compare: the machine's load comes and goes, and the same build can take 32 ms in one run and 59 in the next.

At the start, on December 23, brep was the fastest in 8 of 28 tests: small jobs, and one that the others can't do. In every large tree and file bgrep, ripgrep or bfd was ahead, by up to 3 times.

| | What | Result | |
|---|---|---|---|
| 1 | every thread has its own table of open files | grep in 24,000 small files 33.3 to 25.3, processor time down 20 to 33% | kept |
| 2 | find: threads share neither messages, open files nor buffers | by name in the source tree 35.3 to 32.2 | kept |
| 3 | find: a thread walks a whole part of the tree into one output, instead of handing over folder by folder | by name in the source tree 27 to 12 | kept |
| 4 | grep: the same walk, and folders listed without copying names | a rare name in the source tree 94 to 50 | kept |
| 5 | threads after 1 ms instead of 4, first three, then the rest | 24,000 small files 19 to 11 | kept |
| 6 | grep: bgrep's engine from 2 KB on when the pattern has no fixed text | such a pattern in the source tree 330 to 195 | kept |
| 7 | memory management and copying of our own instead of musl's | a common word in the source tree 240 to 140 | kept |
| 8 | held output in blocks that are used again, not in one growing buffer | the same row to 108 | kept |
| 9 | files above 2 MB searched in parts by several threads | a rare word in 1.1 GB 82 to 22, a common one 128 to 38 | kept |
| 10 | threads take the next piece behind the output, not half of what another has left | about the same time, but steadier: 1 in 10 runs took 212, now 149 | kept |

On December 24, in the same way:

| | What | Result | |
|---|---|---|---|
| 11 | `grep -Fxf` tells most lines apart by length and first bytes | quicker from 10 lines on | kept |
| 12 | more than 56 words go to GNU grep | 100 words in one file 1.2 s to 5 ms | kept |
| 13 | files and folders opened by name in their open folder, with no look at folders where nothing is mounted | find on one core 41.8 to 33.3 | kept |
| 14 | grep: one pass for zero bytes and the rarest places of the pattern (`scan.c`) | a pattern without fixed text, 4 cores, 99 to 78 | kept |
| 15 | find: more threads after 0.1 ms instead of 1 and 2 | 24,000 files 3.2 to 2.1 | kept, but not for shallow walks: two levels took 1.45 instead of 1.07 |
| 16 | find: files that fail `-type` or the end of `-name` aren't even listed | by name on one core 38.5 to 35.6 | kept |
| 17 | grep: files loaded ahead while the disk is slow | cold, 4 cores, 167 to 69 | kept |
| 18 | grep: nothing is loaded ahead any more once files come from memory | before, one read from the disk switched it on for good | kept |
| 19 | grep: a line must also hold a second text of the pattern before it is matched | a Unicode word, 4 cores, processor time 328 to 293 | kept |

Then a hunt for faults, which cost some of that again:

| | What | Result | |
|---|---|---|---|
| 20 | grep reads each file until the kernel says it is over, one more call for each | `grep -r` in trees 5 to 8% slower | kept: before, files in `/proc` were cut off without a word |
| 21 | an empty pattern takes every line without a matcher | `grep -C 2 ''` on 2 million lines 153 to 54, GNU 59 | kept |
| 22 | no more threads when all that is left is known and takes less than 4 ms | 40 files on 4 cores 1.64 to 0.89, 400 files 4.5 to 2.4, find two levels 3.5 to 2.4 | kept |

Without gain, and undone:

- after a read error, going on page by page to the bad place: the kernel refuses the pages around it to everybody.
- three places of the pattern compared instead of two: more to do for each block than it saves.
- more searching threads than cores for a cold cache: Blood's pool never starts more than there are cores.
- `close_range` for several files at once, and `io_uring` to open, read and close: the same time or slower.

- find: folders shared only while others wait. A sixth of the `futex` calls went, the time didn't change.
- find: printed folders and their buffers handed back to the reading threads.
- find: no copy of a path for each folder.
- messages between threads in batches.
- bgrep's engine built only when the first large block comes.
- less output held than 128 MB: with 64 MB a common word in the source tree took 112 instead of 90, with 16 MB 230, and the memory hardly fell.

Where it stands: [all tests](numbers.md). Next, the furthest behind first:

- behind bgrep in many small files, in two names, in patterns without fixed text and in words with an umlaut, and behind bfd in finding by name. All on 4 cores, by 10 to 40% in the last run, and level or ahead in others.
- level with both on one core. Nine tenths of the time there are the kernel's, and the programs make nearly the same calls.

With Blood 0.0.30 one row of `-P` got slower, and it stays: `grep -P -c '\{[^{}]*\{[^{}]*\}[^{}]*\}'` over 16 MB of `grep/*.blood`, repeated, takes 8.1 ms of processor time. The same source built with 0.0.28 takes 6.2 ms. GNU grep took 19 ms in an earlier run. On January 1 the cause was looked for in Blood's `regex` package, where a profile had pointed, and it isn't there:

| Same text, same pattern | 0.0.28 | 0.0.30 |
|---|---|---|
| the package alone, `Matcher.find_bytes_at` over 11 MB with 10,600 matches | 132 ms | 132 ms |
| Blood's own `bgrep -j1 -c` | 5.0 ms | 5.2 ms |
| this grep | 6.2 ms | 8.1 ms |
| this grep on 16 MB of Blood's own sources instead | 5.6 ms | 5.7 ms |

So there is no small case to hand on: made-up text with braces at any distance shows nothing either.

Six traps:

- Both hand calls to the original when `LANGUAGE` is set. A profile then shows GNU's program. Run with `env -i LC_ALL=C.UTF-8`.
- A scan that starts over with each block takes forever on one long line: 100 MB took 475 ms instead of 70.
- What the kernel says about one file says nothing about the next. find took a folder that had just been deleted for a sign that all others beside it were gone.
- Walks by whole paths can leave the tree when somebody puts a link in a folder's place. Tests on trees that stand still never show that, nor the fault before. It came back once: threads that took over part of a folder opened it again by its path, and small folders showed that in 1 of 1,100 calls, folders of 1,500 files in most calls of `grep -r`.
- A fuzzer finds only what its alphabet holds. `[0-9]` in en_US also takes `²` and `１`, and no test had such a character.
- Fuzzing small trees never found a mistake that showed in 1 of 5 runs on deep ones. Where threads share work, test large, deep and lopsided trees too.
