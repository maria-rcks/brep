# brep in detail

GNU grep and find for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

## How much faster

Fastest in 42 of 56 tests, tied in 9, behind in 5. It is behind GNU's programs in listing two levels of folders and in searching 40 files on 4 cores, behind bgrep in a pattern for words with an umlaut on 4 cores, and behind bfd and fd in two searches by name in the smaller tree: on one core, and from a cold disk. brep always prints in GNU's order, and bgrep, bfd and fd don't.

[All tests](numbers.md)

## Build

You need Blood 0.0.22, clang 16 or newer, lld and musl-dev.

```sh
./build        # makes dist/linux-x86_64/grep and find
```

Put them in a folder that comes first on `PATH`. The originals have to stay in `/usr/bin`. It runs on x86-64 and is checked against GNU grep 3.11 and findutils 4.10 on Debian 13. Early work.

## What it answers itself

- **grep:** basic, extended and fixed patterns with `-n -i -v -o -c -l -L -q -r -x -h -H -s -a -I -Z -m -A -B -C -e -f`, `--color`, `--include`, `--exclude` and `--exclude-dir`, in the C, C.UTF-8 and en_US.UTF-8 locales.
- **find:** `-name -iname -path -ipath -type -size -mtime -mmin -maxdepth -mindepth -prune -print -print0 -printf -quit` with `!`, `-o`, `-a` and parentheses.

Everything else, such as `grep -P`, `grep -w` and `find -exec`, goes to the original before anything is read or written. Without an original, brep says so and ends with 127. [The full list, and the known differences](how-it-works.md#what-the-originals-still-answer).

**Don't rely on `find -delete`, `-exec`, `-execdir` or `-ok` where there is no original yet.** There brep runs them itself, which is new, and an independent check isn't finished. With the original in `/usr/bin`, that one gets these calls.

GNU's own tests give the same results as with the originals. With `test/suites.sh` that is 92 passed and 33 skipped for grep, most of them for lack of other locales, and 507 passed and 2 skipped for findutils. Random calls and patterns, over half a million on this version, gave no difference.
