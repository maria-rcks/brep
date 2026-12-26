<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="brep" height="56">
</picture>

GNU `grep` and `find` for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

Also included is a [native subset of ripgrep](docs/guide.md#rg) for searching code, built on the same Blood matching engine as grep. It never hands a call to another program.

**Don't rely on `find -delete`, `-exec`, `-execdir` or `-ok` where there is no original.** There brep runs them itself, and an independent check of that isn't finished.

## How much faster

<!-- picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="Search one small file: brep 0.9 ms, GNU 1.8 ms, ripgrep 3.3 ms, git grep 4.2 ms. Search a folder of 120 files: brep 1.8 ms, GNU 3.0 ms, git grep 5.0 ms, ripgrep 6.9 ms. A rare name in a whole source tree: brep 122 ms, ripgrep 168 ms, git grep 421 ms, GNU 654 ms. Search a large log: brep 22 ms, ripgrep 47 ms, GNU 213 ms, git grep 254 ms. Find in a folder of 120 files: brep 0.4 ms, bfd 1.1 ms, GNU 1.1 ms, bfs 2.0 ms, fd 3.4 ms. Find files by name in a source tree: brep 9.5 ms, bfd 10 ms, bfs 27 ms, fd 47 ms, GNU 47 ms." width="760">
</picture>
<!-- /picture -->

Fastest in 28 of 28 tests, tied in 0, behind in 0. Measured on 4 cores on a Node.js source tree and generated files against GNU grep 3.11, GNU findutils 4.9/4.10, ripgrep 14.1, git grep, bfd, bfs and fd, with exact GNU output and order on every test. Finding files by name in the source tree is close to bfd (9.5 ms vs 10.0 ms, right on the 5% tie line), and high-match searches trade memory for ordered output (111 MB peak). Other tools from earlier runs (bgrep, ugrep, ag, krep, sift, frg, uutils find, fdf) were not installed on this host. [All numbers](docs/numbers.md)

The [earlier 56-test run](https://github.com/maria-rcks/brep/blob/cb7618b163a9f531acb6522353d2e9a981e78ac7/docs/numbers.md) included more rivals and a second tree. It had 39 wins, 9 ties and 8 losses, five to bgrep and three to bfd. The smaller field here excludes bgrep.

## Build

```sh
./build        # needs Blood 0.0.22, clang 16 or newer, lld and musl-dev; makes grep, find and rg
```

Put grep and find in a folder that comes first on `PATH`, and leave the originals in `/usr/bin`.

[In detail](docs/guide.md)

## License

[GPL-3.0-or-later](LICENSE), because parts are written after GNU's source. [ORIGINS.md](ORIGINS.md) says which, [THIRD-PARTY.md](THIRD-PARTY.md) what else is used.
