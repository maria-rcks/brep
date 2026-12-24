<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="brep" height="56">
</picture>

GNU `grep` and `find` for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

**Don't rely on `find -delete`, `-exec`, `-execdir` or `-ok` where there is no original.** There brep runs them itself, and an independent check of that isn't finished.

## How much faster

<!-- picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="Search one small file: brep 0.3 ms, krep 0.4 ms, GNU 0.6 ms, bgrep 0.8 ms, ripgrep 1.2 ms, git grep 1.5 ms, ugrep 1.8 ms, sift 2.4 ms. Search a folder of 40 files: brep 0.4 ms, GNU 0.7 ms, krep 0.8 ms, frg 1.3 ms, bgrep 1.5 ms, git grep 1.8 ms, sift 2.4 ms, ugrep 2.5 ms, ag 2.6 ms, ripgrep 3.1 ms. A rare name in a whole source tree: brep 45 ms, bgrep 178 ms, sift 186 ms, ripgrep 200 ms, ugrep 208 ms, krep 260 ms, git grep 680 ms, GNU 963 ms, frg 1.0 s, ag 1.2 s. Search a large log: brep 16 ms, bgrep 31 ms, ripgrep 89 ms, ugrep 120 ms, krep 194 ms, sift 515 ms, GNU 630 ms, git grep 697 ms. Find in a folder of 40 files: brep 0.2 ms, bfd 0.6 ms, uutils 0.7 ms, GNU 0.7 ms, bfs 1.6 ms, fdf 2.1 ms, fd 2.9 ms. Find files by name in a source tree: brep 7.0 ms, bfd 11 ms, fdf 12 ms, fd 20 ms, bfs 32 ms, GNU 64 ms, uutils 109 ms." width="760">
</picture>
<!-- /picture -->

Fastest in 50 of 56 tests, tied in 6, behind in 0. The ties are with bfd and bgrep, in large trees on one core or four. brep prints in GNU's order, and those two don't. [All numbers](docs/numbers.md)

## Build

```sh
./build        # needs Blood 0.0.22, clang 16 or newer, lld and musl-dev; makes grep and find
```

Put them in a folder that comes first on `PATH`, and leave the originals in `/usr/bin`.

[In detail](docs/guide.md)

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
