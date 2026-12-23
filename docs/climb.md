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

Without gain, and undone:

- find: folders shared only while others wait. A sixth of the `futex` calls went, the time didn't change.
- find: printed folders and their buffers handed back to the reading threads.
- find: no copy of a path for each folder.
- messages between threads in batches.
- bgrep's engine built only when the first large block comes.
- less output held than 128 MB: with 64 MB a common word in the source tree took 112 instead of 90, with 16 MB 230, and the memory hardly fell.

Where it stands: [all tests](numbers.md). Next, the furthest behind first:

- the cold test on 4 cores, 262 ms against ugrep's 95. Not looked into yet.
- find in large trees against bfd, by 1.1 to 1.3 times.
- grep in trees on 1 and 4 cores against bgrep, mostly by less than 1.2 times: each file costs too much work.

Two traps:

- Both hand calls to the original when `LANGUAGE` is set. A profile then shows GNU's program. Run with `env -i LC_ALL=C.UTF-8`.
- Fuzzing small trees never found a mistake that showed in 1 of 5 runs on deep ones. Where threads share work, test large, deep and lopsided trees too.
