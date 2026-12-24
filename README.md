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
  <img src="docs/numbers-light.svg" alt="Search one small file: brep 0.6 ms, krep 0.9 ms, GNU 1.4 ms, bgrep 1.5 ms, ripgrep 2.0 ms, ugrep 3.5 ms, git grep 4.1 ms, sift 4.7 ms. Search a folder of 40 files: brep 1.0 ms, GNU 1.7 ms, frg 2.5 ms, krep 2.6 ms, bgrep 4.3 ms, sift 5.5 ms, git grep 5.6 ms, ripgrep 6.1 ms, ugrep 6.5 ms, ag 6.8 ms. A rare name in a whole source tree: brep 72 ms, bgrep 141 ms, ripgrep 198 ms, ugrep 244 ms, sift 407 ms, krep 622 ms, git grep 1.2 s, GNU 1.2 s, frg 1.4 s, ag 1.5 s. Search a large log: brep 15 ms, bgrep 38 ms, ripgrep 110 ms, ugrep 157 ms, krep 255 ms, sift 631 ms, GNU 762 ms, git grep 930 ms. Find in a folder of 40 files: brep 0.7 ms, uutils 1.6 ms, bfd 1.7 ms, GNU 1.8 ms, bfs 4.7 ms, fdf 8.6 ms, fd 9.6 ms. Find files by name in a source tree: brep 11 ms, bfd 16 ms, fdf 18 ms, fd 38 ms, bfs 51 ms, GNU 95 ms, uutils 147 ms." width="760">
</picture>
<!-- /picture -->

Fastest in 47 of 56 tests, tied in 6, behind in 3. It is behind bfd in finding by name on one core and in listing two levels of folders, and behind krep in searching 40 files on 4 cores. brep prints in GNU's order, and those two don't. [All numbers](docs/numbers.md)

## Build

```sh
./build        # needs Blood 0.0.22, clang 16 or newer, lld and musl-dev; makes grep and find
```

Put them in a folder that comes first on `PATH`, and leave the originals in `/usr/bin`.

[In detail](docs/guide.md)

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
