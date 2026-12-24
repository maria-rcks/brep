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
  <img src="docs/numbers-light.svg" alt="Search one small file: brep 0.6 ms, krep 0.9 ms, GNU 1.4 ms, bgrep 1.6 ms, ripgrep 1.9 ms, ugrep 3.2 ms, git grep 5.0 ms, sift 6.7 ms. Search a folder of 40 files: brep 1.1 ms, GNU 2.1 ms, frg 3.1 ms, krep 3.9 ms, bgrep 7.3 ms, ugrep 8.8 ms, git grep 9.1 ms, ag 11 ms, ripgrep 11 ms, sift 14 ms. A rare name in a whole source tree: brep 89 ms, bgrep 172 ms, ripgrep 287 ms, ugrep 326 ms, sift 707 ms, GNU 1.2 s, git grep 1.6 s, frg 1.6 s, krep 1.8 s, ag 1.8 s. Search a large log: brep 24 ms, bgrep 57 ms, ripgrep 80 ms, ugrep 150 ms, krep 237 ms, sift 640 ms, GNU 714 ms, git grep 941 ms. Find in a folder of 40 files: brep 0.5 ms, bfd 1.2 ms, uutils 1.2 ms, GNU 1.3 ms, bfs 2.9 ms, fdf 4.2 ms, fd 5.2 ms. Find files by name in a source tree: brep 14 ms, bfd 21 ms, fdf 24 ms, bfs 81 ms, fd 82 ms, GNU 96 ms, uutils 151 ms." width="760">
</picture>
<!-- /picture -->

Fastest in 45 of 56 tests, tied in 7, behind in 4. It is behind bgrep in two searches on 4 cores, and behind GNU in two very small ones on a busy machine. brep prints in GNU's order, and those two don't. [All numbers](docs/numbers.md)

## Build

```sh
./build        # needs Blood 0.0.22, clang 16 or newer, lld and musl-dev; makes grep and find
```

Put them in a folder that comes first on `PATH`, and leave the originals in `/usr/bin`.

[In detail](docs/guide.md)

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
