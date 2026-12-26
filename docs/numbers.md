# Numbers

<!-- count -->
Fastest in 28 of 28 tests, tied in 0, behind in 0.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. "Tied" is less than 5% apart.

The [earlier 56-test run](https://github.com/maria-rcks/brep/blob/cb7618b163a9f531acb6522353d2e9a981e78ac7/docs/numbers.md) included more rivals and a second tree. It had 39 wins, 9 ties and 8 losses, five to bgrep and three to bfd. The smaller field here excludes bgrep.

## Results

The Node.js source tree (58,215 files, 890 MB), 8,000 made-up small files, a 120-file folder, a 223 KB file, and a 375 MB made-up log, on 4 cores.

<!-- first -->
| grep, ms | brep | GNU | ripgrep | git grep | against the best other |
|---|---|---|---|---|---|
| Search one small file | **0.87** | 1.83 | 3.27 | 4.16 | 2.1x faster, GNU |
| Two words in a 220 KB file | **1.21** | 2.31 | 3.52 | 6.87 | 1.9x faster, GNU |
| 220 KB through a pipe | **1.16** | 1.55 | 2.79 |  | 1.3x faster, GNU |
| Search a folder of 120 files | **1.76** | 2.97 | 6.91 | 5.02 | 1.7x faster, GNU |
| Search thousands of small files | **12.3** | 50.1 | 17.4 | 31.8 | 1.4x faster, ripgrep |
| A pattern without any fixed text in them | **13.4** | 98.3 | 21.4 | 39.2 | 1.6x faster, ripgrep |
| A rare name in a whole source tree | **122** | 654 | 168 | 421 | 1.4x faster, ripgrep |
| The same in one folder, not read since the start | **163** | 1,204 | 505 | 539 | 3.1x faster, ripgrep |
| A rare name in the tree, on one core | **261** | 552 | 360 | 520 | 1.4x faster, ripgrep |
| Either of two names in the tree | **101** | 949 | 136 | 955 | 1.4x faster, ripgrep |
| The same, upper or lower case | **91.5** | 993 | 128 | 1,999 | 1.4x faster, ripgrep |
| A common word in the tree | **128** | 1,150 | (391) | (526) | 9.0x faster, GNU |
| A pattern without any fixed text in the tree | **84.1** | 961 | 209 | 2,493 | 2.5x faster, ripgrep |
| A word with an umlaut in the tree | **83.8** | 723 | 124 | 331 | 1.5x faster, ripgrep |
| A pattern for words with an umlaut | **104** | 1,049 | 158 | 1,686 | 1.5x faster, ripgrep |
| Only in header files | **19.7** | 106 | 39.5 | 71.3 | 2.0x faster, ripgrep |
| Search a large log | **22.1** | 213 | 47.1 | 254 | 2.1x faster, ripgrep |
| A common word in a large log | **25.1** | 248 | 50.5 | 313 | 2.0x faster, ripgrep |
| Either of two words in a large log | **18.4** | 475 | 41.3 | 3,446 | 2.2x faster, ripgrep |
| Only the matching parts, from a large log | **26.6** | 301 | 47.0 | 3,263 | 1.8x faster, ripgrep |

| grep, memory in MB | brep | GNU | ripgrep | git grep |
|---|---|---|---|---|
| Search one small file | 1.4 | 2.4 | 6.4 | 5.0 |
| Two words in a 220 KB file | 2.0 | 2.6 | 6.4 | 5.0 |
| 220 KB through a pipe | 1.5 | 2.4 | 6.3 |  |
| Search a folder of 120 files | 1.9 | 2.4 | 6.9 | 5.0 |
| Search thousands of small files | 3.8 | 2.5 | 7.0 | 5.6 |
| A pattern without any fixed text in them | 4.0 | 2.4 | 7.1 | 5.1 |
| A rare name in a whole source tree | 18 | 12 | 22 | 58 |
| The same in one folder, not read since the start | 5.5 | 2.5 | 7.4 | 7.6 |
| A rare name in the tree, on one core | 23 | 12 | 24 | 58 |
| Either of two names in the tree | 22 | 12 | 20 | 58 |
| The same, upper or lower case | 21 | 12 | 20 | 58 |
| A common word in the tree | 111 | 12 | 28 | 88 |
| A pattern without any fixed text in the tree | 20 | 12 | 22 | 58 |
| A word with an umlaut in the tree | 21 | 13 | 20 | 58 |
| A pattern for words with an umlaut | 23 | 13 | 24 | 58 |
| Only in header files | 9.6 | 4.0 | 7.3 | 26 |
| Search a large log | 5.6 | 2.5 | 363 | 362 |
| A common word in a large log | 8.9 | 2.4 | 363 | 367 |
| Either of two words in a large log | 6.4 | 2.6 | 363 | 362 |
| Only the matching parts, from a large log | 7.2 | 2.4 | 363 | 362 |
| the program on disk | 2.2 | 0.2 | 5.3 | 4.1 |

| find, ms | brep | GNU | GNU, newest | bfs | fd | bfd | against the best other |
|---|---|---|---|---|---|---|---|
| Find in a folder of 120 files | **0.40** | 1.14 | 1.12 | 2.01 | 3.43 | 1.08 | 2.7x faster, bfd |
| Find among thousands of files | **1.92** | 5.04 | 5.03 | 5.61 | 8.03 | 2.64 | 1.4x faster, bfd |
| Find files by name in a source tree | **9.49** | 47.5 | 47.2 | 26.6 | 46.6 | 10.0 | 1.1x faster, bfd |
| The same in one folder, not read since the start | **18.5** | 59.7 | 53.1 | 37.6 | 22.2 | 21.4 | 1.2x faster, bfd |
| Find by name on one core | **23.5** | 46.7 | 43.0 | 50.4 | 47.7 | 25.3 | 1.1x faster, bfd |
| List every file of the tree | **12.2** | 50.9 | 49.4 | 28.8 | 53.3 | 13.1 | 1.1x faster, bfd |
| Find large files | **27.3** | 98.3 | 96.7 | 72.5 |  |  | 2.7x faster, bfs |
| List folders two levels deep | **0.79** | 1.69 | 1.69 | 2.44 | 4.15 | 1.35 | 1.7x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | fd | bfd |
|---|---|---|---|---|---|---|
| Find in a folder of 120 files | 0.8 | 2.7 | 2.9 | 3.1 | 4.2 | 4.0 |
| Find among thousands of files | 1.5 | 2.8 | 3.1 | 4.0 | 5.3 | 4.8 |
| Find files by name in a source tree | 6.0 | 4.3 | 4.6 | 8.1 | 12 | 4.8 |
| The same in one folder, not read since the start | 1.7 | 2.7 | 3.1 | 3.5 | 4.8 | 4.7 |
| Find by name on one core | 7.0 | 4.3 | 4.7 | 8.0 | 12 | 5.0 |
| List every file of the tree | 9.2 | 4.2 | 4.5 | 8.1 | 12 | 4.8 |
| Find large files | 5.2 | 4.0 | 4.6 | 15 |  |  |
| List folders two levels deep | 0.8 | 2.4 | 2.9 | 3.0 | 4.8 | 4.2 |
| the program on disk | 0.7 | 0.2 | 0.2 | 0.3 | 4.2 | 2.4 |
<!-- /first -->

<!-- second -->
<!-- /second -->

## How it was measured

On December 26, 2026, on a KVM virtual machine with 4 cores of an AMD Ryzen 9 9950X and 8 GB RAM, Ubuntu 24.04 (Linux 7.0.0-44-generic). All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times (`test/climb.py` with `SECOND=1`). A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache (`drop_caches`) before each run. Every one of the 28 tests verified byte-for-byte output, line order, and exit code against GNU `grep` and `find`.

brep was commit `cb7618b` (native Blood scanning and file traversal), built with Blood 0.0.22.

Against the competitors available on this host: GNU grep 3.11 and GNU findutils 4.9.0 (`/usr/bin`), GNU findutils 4.10.0, ripgrep 14.1.0, `git grep --no-index` 2.43.0, bfd 0.1.5, bfs 3.1.2, and fd 10.5.2. Each was told to search everything, hidden and ignored files too, as grep and find do.

What to know when reading them:

- Competitors not installed on this host were not run: GNU grep 3.12, bgrep, ugrep, ag, krep, sift, frg, uutils find, and fdf. The 16-core Linux kernel 7.4 set was not re-run on this 4-core host.
- Tests with many threads are noisy, so differences below 10% can flip between runs. In particular, finding files by name in the source tree is right at the 5% tie boundary against bfd (9.49 ms vs 10.0 ms), and listing all files or searching on one core is within 8% of bfd (while brep preserves GNU's order and bfd does not).
- An empty field means that the program can't do that test in this form.
- brep pays for its speed in large trees with memory: finished output waits for its turn. With very many matches (`const` in the Node.js tree) that peaked at 111 MB, where GNU grep took 12.5 MB.
- On that same high-match search, ripgrep and `git grep` returned a different line count than GNU grep, so their times are shown in brackets and excluded from winning that row.
- The size on disk doesn't include shared libraries. brep and fd need none.

[`test/opponents.sh`](../test/opponents.sh) fetches the full set of opponents, and this measures it all again and draws the picture:

```sh
export OPP=~/opp/bin TREES=~/trees BIN=$PWD/dist/linux-x86_64
test/climb.py /tmp/first && SECOND=1 test/climb.py /tmp/second && docs/draw.py /tmp/first.json /tmp/second.json
```
