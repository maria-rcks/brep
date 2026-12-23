# How it works

Both programs read the command line first. Anything they don't cover, they hand to the original in `/usr/bin` before a byte is read or written, so the answer is always the original's. `BLOOD_TOOLS_OFF=1` hands over everything.

| Folder | Contents |
|---|---|
| `grep/` | GNU grep's command line, patterns and output on the matching engine of Blood's bgrep |
| `find/` | GNU find's read-only expressions, reading folders on several threads |
| `lib/` | output in order, opening and listing folders, name patterns, becoming the original |
| `test/` | fuzzers, hard cases and measurements, see [its README](../test/README.md) |

## grep

1. `args.blood` reads the command line, `pattern.blood` the pattern, into a tree, by GNU's rules.
2. `needles.blood` finds text that every match must hold, one for each alternative. Lines without any are skipped at the speed of a plain search.
3. `match.blood` picks a matcher for each block of text. Single words are searched for directly. `lazy.blood`, an automaton built while reading, takes small inputs, because it needs no preparation. bgrep's engine takes large ones. `exact.blood` follows glibc to the letter where the others would differ: broken UTF-8, and characters whose case or class glibc sees its own way (`tables.blood`).
4. `file.blood` reads and prints like GNU grep, down to the 96 KiB pieces in which it looks for NUL bytes.
5. `tree.blood` walks folders in GNU's order and prints in it too, whichever thread finishes first. Threads start only after 4 ms of work, and only as many as there are idle cores.

## What the originals still answer

- **grep:** `-P`, `-w`, `-b`, `-z`, `-f`, `-R`, `-y`, `-T`, `-U`, `-d`, `-D`, `--line-buffered`, `--color` other than `never`, `--label`, back-references, `\B`, `\<` and `\>` in UTF-8, `` \` ``, `\'`, rare classes such as `[[:upper:]]` and `[[.x.]]`, ranges past ASCII, `-i` with letters past ASCII or a backslash before a letter, `*` with nothing before it, anchors in a group that repeats, `{0}`, several patterns with word edges under `-o` or `-x`, `-o -v` with `-m` and context, and every pattern GNU grep rejects.
- **find:** `-exec`, `-delete`, `-ls`, `-newer`, `-newermt`, `-perm`, `-links`, `-user`, `-regex`, `-L`, dates in `-printf`, and tests that follow an action.
- **both:** other locales than C and C.UTF-8, output to a terminal, `--help`, `--version`, and any error in the command line.

## Known differences

- grep, a file whose first NUL byte comes after 96 KiB, with context lines: which lines are printed before `binary file matches` can differ. In GNU grep it depends on where `malloc` put a buffer.
- find, a folder that may be read but not searched (mode `r--`), met after something was printed: other `Permission denied` messages.
- After the reader of a pipe is gone, as in `grep -r x . | head -1`, how many error messages still appear varies from run to run. GNU grep differs from itself there too.
