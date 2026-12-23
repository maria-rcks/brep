<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="brep" height="56">
</picture>

GNU grep and find for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

It is checked against GNU grep 3.11 and findutils 4.10 on Debian 13. Early work, for x86-64 only.

## Build

You need Blood 0.0.20, clang 16 or newer, lld and musl-dev.

```sh
./build        # makes dist/linux-x86_64/grep and find
```

Put them in a folder that comes first on `PATH`. The originals have to stay in `/usr/bin`.

## What it answers itself

- **grep:** basic, extended and fixed patterns with `-n -i -v -o -c -l -L -q -r -x -h -H -s -a -I -Z -m -A -B -C -e`, `--include`, `--exclude` and `--exclude-dir`, in the C and C.UTF-8 locales.
- **find:** `-name -iname -path -ipath -type -size -mtime -mmin -maxdepth -mindepth -prune -print -print0 -printf -quit` with `!`, `-o`, `-a` and parentheses.

Everything else, such as `grep -P`, `grep -w` and `find -exec`, goes to the original before anything is read or written. [The full list, and the known differences](docs/how-it-works.md#what-the-originals-still-answer).

GNU's own tests give the same results as with the originals. With `test/suites.sh` that is 67 passed and 59 skipped for grep, most of them for lack of locales, and 507 passed and 2 skipped for findutils. Random calls and patterns, over half a million on this version, gave no difference.

## Against GNU

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="grep in one small file: 1.1 ms, GNU 1.9. In 24,000 small files: 65, GNU 106. In the Linux source: 0.28 s, GNU 1.3. For a|b there: 0.20 s, GNU 3.1. find in 40 files: 0.9 ms, GNU 1.9. find by name in the Linux source: 38, GNU 95." width="760">
</picture>

For small jobs brep is the fastest of all tools measured. In large trees and files ripgrep, bgrep and bfd are ahead; they print in whatever order they finish, and brep keeps GNU's order. [All 28 rows, with the other tools](docs/numbers.md).

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
