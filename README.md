<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="brep" height="56">
</picture>

GNU grep and find for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

It is checked against GNU grep 3.11 and findutils 4.10 on Debian 13. Early work, for x86-64 only.

## Build

You need Blood 0.0.19, clang 16 or newer, lld and musl-dev.

```sh
./build        # makes dist/linux-x86_64/grep and find
```

Put them in a folder that comes first on `PATH`. The originals have to stay in `/usr/bin`.

## What it answers itself

- **grep:** basic, extended and fixed patterns with `-n -i -v -o -c -l -L -q -r -x -h -H -s -a -I -Z -m -A -B -C -e`, `--include`, `--exclude` and `--exclude-dir`, in the C and C.UTF-8 locales.
- **find:** `-name -iname -path -ipath -type -size -mtime -mmin -maxdepth -mindepth -prune -print -print0 -printf -quit` with `!`, `-o`, `-a` and parentheses.

Everything else, such as `grep -P`, `grep -w` and `find -exec`, goes to the original before anything is read or written. [The full list, and the known differences](docs/how-it-works.md#what-the-originals-still-answer).

GNU's own tests give the same results as with the originals. With `test/suites.sh` that is 67 passed and 59 skipped for grep, most of them for lack of locales, and 507 passed and 2 skipped for findutils. Random calls and patterns, over half a million on this version, gave no difference.

## Numbers

Milliseconds, middle of 5 to 200 runs. "GNU" is the faster of the system's version (grep 3.11, findutils 4.9) and the newest (3.12, 4.11). "Best other" is the fastest of ripgrep 16.0, ugrep 7.8.5 and Blood's bgrep 0.1.9, or of fd 10.5.2 and Blood's bfd 0.1.5, among those that find the same. Bold means faster than all of them.

| | GNU | best other | brep | memory in MB: GNU, other, brep |
|---|---|---|---|---|
| one small file | 1.9 | 2.6 bgrep | **1.1** | 2, 6, 1 |
| one 80 KB file, a\|b | 2.1 | 2.7 bgrep | **1.3** | 3, 6, 2 |
| 80 KB through a pipe | 2.6 | 3.1 bgrep | **2.0** | 2, 6, 1 |
| 40 files | 2.4 | 7.5 bgrep | **1.5** | 2, 6, 1 |
| 24,000 small files | 106 | 45.1 bgrep | 64.8 | 3, 7, 4 |
| 24,000 small files, no fixed text | 166 | 45.1 bgrep | 47.9 | 2, 9, 5 |
| source tree, few hits | 1,289 | 173 bgrep | 283 | 4, 17, 13 |
| part of it, cold | 1,144 | 165 ripgrep | 431 | 3, 7, 6 |
| source tree, few hits, one core | 1,290 | 535 bgrep | 590 | 3, 17, 13 |
| source tree, a\|b | 3,062 | 168 bgrep | 204 | 4, 15, 13 |
| source tree, a\|b, any case | 3,240 | 154 bgrep | **150** | 4, 16, 14 |
| source tree, many hits | 2,227 | 636 bgrep | 1,212 | 3, 19, 15 |
| source tree, no fixed text | 5,080 | 182 bgrep | 485 | 4, 21, 14 |
| source tree, text past ASCII | 1,418 | 166 bgrep | 226 | 4, 18, 13 |
| source tree, Unicode word | 1,662 | 158 bgrep | 206 | 3, 18, 18 |
| source tree, some files | 330 | 63.5 ripgrep | 92.9 | 3, 11, 12 |
| one large file, few hits | 740 | 50.2 bgrep | 86.2 | 2, 7, 3 |
| one large file, many hits | 1,167 | 310 ugrep | 335 | 3, 6, 3 |
| one large file, a\|b | 2,026 | 128 ripgrep | 212 | 3, 1076, 4 |
| one large file, parts of lines | 1,164 | 181 ripgrep | 215 | 2, 1076, 4 |
| find: 40 files | 1.9 | 1.7 bfd | **0.9** | 3, 4, 1 |
| find: 24,000 files by name | 16.4 | 7.0 bfd | 11.8 | 3, 6, 2 |
| find: source tree by name | 94.5 | 14.2 bfd | 37.5 | 3, 7, 9 |
| find: part of it, cold | 49.7 | 18.3 bfd | 19.7 | 3, 5, 1 |
| find: source tree by name, one core | 84.9 | 48.2 bfd | 61.0 | 3, 7, 9 |
| find: source tree, all files | 79.1 | 20.2 bfd | 60.6 | 3, 7, 12 |
| find: source tree, by size | 185 | none with the same answer | **76.1** | 3, , 8 |
| find: two levels | 4.4 | 4.8 bfd | **2.1** | 3, 4, 1 |

brep is faster than GNU in every row here, and the fastest of all in 8 of 28: small jobs, and one that the others can't do. In large trees and files bgrep, ripgrep and bfd are ahead. They print in whatever order they finish, except on one file. brep keeps GNU's order.

The test machine was a virtual one with 16 cores of an AMD EPYC 9555P and 32 GB, shared with others. The tools took turns, and their output was read through a pipe. The source tree is Linux 7.4: 97,000 files, 1.8 GB. Rows with many threads are noisy: between two full runs brep's own times differed by up to 5 times in the worst row, and in the other run GNU find was faster at listing all files (101 against 117 ms). [`test/opponents.sh`](test/opponents.sh) fetches the others and [`test/climb.py`](test/climb.py) measures all of this again.

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
