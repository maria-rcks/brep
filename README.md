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
  <img src="docs/numbers-light.svg" alt="Search one small file: brep 1.1 ms, krep 1.5 ms, GNU 1.9 ms, bgrep 2.4 ms, ripgrep 3.4 ms, ugrep 5.2 ms, git grep 9.0 ms, sift 14 ms. Search a folder of 40 files: brep 1.4 ms, GNU 2.1 ms, frg 3.3 ms, krep 4.3 ms, bgrep 6.3 ms, ugrep 9.6 ms, git grep 10 ms, ripgrep 10 ms, ag 11 ms, sift 11 ms. A rare name in a whole source tree: brep 80 ms, bgrep 176 ms, ripgrep 215 ms, ugrep 243 ms, sift 515 ms, krep 787 ms, GNU 1.3 s, git grep 1.5 s, ag 1.7 s, frg 2.0 s. Search a large log: brep 39 ms, bgrep 91 ms, ripgrep 109 ms, ugrep 226 ms, krep 252 ms, GNU 845 ms, sift 866 ms, git grep 1.4 s. Find in a folder of 40 files: brep 0.8 ms, bfd 1.7 ms, GNU 1.9 ms, uutils 1.9 ms, bfs 5.3 ms, fdf 8.6 ms, fd 8.6 ms. Find files by name in a source tree: brep 12 ms, bfd 14 ms, fdf 15 ms, fd 32 ms, bfs 65 ms, GNU 111 ms, uutils 192 ms." width="760">
</picture>
<!-- /picture -->

Fastest in 39 of 56 tests, tied in 9, behind in 8. It is behind bgrep in five searches and behind bfd in three, all of them in the smaller tree on 4 cores. brep prints in GNU's order, and those two don't. [All numbers](docs/numbers.md)

## Build

```sh
./build        # needs Blood 0.0.22, clang 16 or newer, lld and musl-dev; makes grep and find
```

Put them in a folder that comes first on `PATH`, and leave the originals in `/usr/bin`.

[In detail](docs/guide.md)

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
