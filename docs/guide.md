# brep in detail

GNU grep and find for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

## How much faster

Fastest in 39 of 56 tests, tied in 9, behind in 8. It is behind bgrep in five searches and behind bfd in three, all of them in the smaller tree on 4 cores. brep prints in GNU's order, and those two don't.

[All tests](numbers.md)

## Known faults

- With `-f -` or `-f <(...)`, `/dev/stdin` as a file to search shows the patterns, and a folder as standard input gives no error.
- `-f -` on a non-blocking pipe that is still open can take the patterns that have arrived for all of them.

## Build

You need Blood 0.0.22, clang 16 or newer, lld and musl-dev.

```sh
./build        # makes dist/linux-x86_64/grep and find
```

Put them in a folder that comes first on `PATH`. The originals have to stay in `/usr/bin`. It runs on x86-64 and is checked against GNU grep 3.11 and findutils 4.10 on Debian 13. Early work.

## What it answers itself

- **grep:** basic, extended and fixed patterns with `-n -i -v -o -c -l -L -q -r -x -h -H -s -a -I -Z -m -A -B -C -e -f`, `--color`, `--include`, `--exclude`, `--exclude-from` with a regular file of supported globs, and `--exclude-dir`, in the C, C.UTF-8 and en_US.UTF-8 locales.
- **find:** `-name -iname -path -ipath -type -size -mtime -mmin -maxdepth -mindepth -prune -print -print0 -printf -quit` with `!`, `-o`, `-a` and parentheses.

For `--exclude-from` on standard input or a pipe, grep gives the original the first chance to read it. Without an original, brep reads the list itself.

Other requests such as `grep -P`, `grep -w` and `find -exec` go to the original. Without an original, brep may report an unsupported call or a usage error. [The full list, and the known differences](how-it-works.md#what-the-originals-still-answer).

**Don't rely on `find -delete`, `-exec`, `-execdir` or `-ok` where there is no original yet.** There brep runs them itself, which is new, and an independent check isn't finished. With the original in `/usr/bin`, that one gets these calls.

GNU's own tests give the same results as with the originals. With `test/suites.sh` that is 92 passed and 33 skipped for grep, most of them for lack of other locales, and 507 passed and 2 skipped for findutils. Random calls and patterns, over half a million on this version, gave no difference.
