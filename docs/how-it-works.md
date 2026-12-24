# How it works

Both programs read the command line first. Anything they don't cover, they hand to the original in `/usr/bin` before a byte is read or written, so the answer is always the original's. `BLOOD_TOOLS_OFF=1` hands over everything.

| Folder | Contents |
|---|---|
| `grep/` | GNU grep's command line, patterns and output on the matching engine of Blood's bgrep |
| `find/` | GNU find's read-only expressions, reading folders on several threads |
| `lib/` | the walk on several threads, output in order, opening and listing folders, name patterns, becoming the original |
| `heap.c`, `copy.c`, `start.c` | memory for many threads, copying with AVX2, and the check for a processor that has it |
| `test/` | fuzzers, hard cases and measurements, see [its README](../test/README.md) |

## grep

1. `args.blood` reads the command line, `pattern.blood` the pattern, into a tree, by GNU's rules.
2. `needles.blood` finds text that every match must hold, one for each alternative. Lines without any are skipped at the speed of a plain search.
3. `match.blood` picks a matcher for each block of text. Single words are searched for directly. `lazy.blood`, an automaton built while reading, takes small inputs, because it needs no preparation. bgrep's engine takes large ones. `exact.blood` follows glibc to the letter where the others would differ: broken UTF-8, and characters whose case or class glibc sees its own way (`tables.blood`).
   `lines.blood` looks whole lines up in a table, for `-F -x` with eight patterns or more, as in `grep -Fxf list file`.
4. `file.blood` reads and prints like GNU grep, down to the 96 KiB pieces in which it looks for NUL bytes.
5. `tree.blood` searches folders with the walk below. `parts.blood` searches files above 2 MB in parts on several threads, cut where GNU grep would begin a new read. A part doesn't know how many lines came before it, so its line numbers are filled in when it is printed.

## Many threads, one order

Both print in GNU's order, whichever thread finishes first (`lib/tree.blood`, `lib/out.blood`).

- One thread begins alone. After about a millisecond three more join, and two milliseconds later the rest: for grep all idle cores, for find half of them, because more only wait for the kernel.
- What nobody has begun lies in one place. Each thread takes the next piece from its front, a few folders or part of a file, and when nothing is left there, a thread puts down what it has beyond its next files. So all threads work close behind the printing.
- The pieces form a chain in the order of their output. Whoever has the first unfinished one writes directly. The others hold their output, together up to 128 MB, which only a slow reader or very many matches reach.
- Each thread has its own table of open files, because the kernel locks a shared one for every open and close.
- With less than 2 GB of address space (`ulimit -v`) one thread does it all.

`heap.c` replaces musl's `malloc`, which has one lock for all threads.

## Terminals

- **grep:** `--color` and `GREP_COLORS` as GNU grep reads them (`paint.blood`). On a terminal, and with `--line-buffered`, each line is written at once.
- **find:** on a terminal a question mark stands for each character that it can't show (`lib/printable.blood`), but not with `-print0`. When input is a terminal, it warns about options in the wrong place.

## What changes files

`-exec`, `-execdir`, `-ok`, `-okdir` and `-delete` are new here. While they are, an original that is there gets these calls, and brep answers them only where there is none.

They have a walk of their own, `find/serial.blood`, as `-depth` does: one thread, one file after the other. It holds the folders on its way open and opens, looks at and deletes files only relative to them, never by a path. So it can't be led out of its tree by a link that takes a folder's place. It keeps up to 100 folders open, always with the last two among them. A program that waits for more files has a number of its own for its folder, and before it runs, and before each deletion, find makes sure that the folder is the one it read. `run.c` starts the programs.

When the output can't be written any more, because the reader is gone or the disk is full, find ends before it changes the next file. GNU find goes on to the end on a full disk. brep also writes what it printed before each deletion, so a record is never behind.

## The original, or none

A call that brep doesn't cover starts the original, before anything is printed or read. Only patterns from a pipe, as in `-f -` or `-f <(...)`, are read before that is known. A file in memory with the same content then takes the pipe's number, so the original finds them. Without one it says so and ends with 127, which grep never uses for an answer. brep is never taken for the original: `start.c` puts a mark into the file, and a file with that mark is passed over. So is a script that leads to such a file. A packed program or one that can't be read is started: if it is brep, it notices that it would start the file it runs from.

## What the originals still answer

- **grep:** `-P`, `-w`, `-b`, `-z`, `-R`, `-y`, `-T`, `-U`, `-d`, `-D`, `GREP_COLOR` with colour, `--label`, back-references, `\B`, `\<` and `\>` in UTF-8, `` \` ``, `\'`, rare classes such as `[[:upper:]]` and `[[.x.]]`, ranges past ASCII, `-i` with letters past ASCII or a backslash before a letter, `*` with nothing before it, anchors in a group that repeats, `{0}`, several patterns with word edges under `-o` or `-x`, `-o -v` with `-m` and context, and every pattern GNU grep rejects.
- **find:** `-exec`, `-execdir`, `-ok`, `-okdir` and `-delete` where there is an original, `-ls`, `-newer`, `-newermt`, `-perm`, `-links`, `-user`, `-regex`, `-L`, dates in `-printf`, and tests that follow an action.
- **both:** other locales than C, C.UTF-8 and en_US.UTF-8; in en_US.UTF-8 also every range, such as `[a-z]` and `[0-9]`, and `[[=a=]]`, because only glibc knows a language's order of characters; `--help`, `--version`, and any error in the command line.

## Known faults

Found on December 24, 2026. The fixes are written and being checked by somebody else. Until then use the originals, or set `BLOOD_TOOLS_OFF=1`, where one of these matters.

- **`grep -r` in `/proc` misses lines.** The kernel gives such files out in pieces, and brep takes the first short piece for the whole file. It says nothing about it. `grep -r Rss --include=smaps /proc/self` can print a tenth of the lines. Files named on the command line are read to their end.
- **`grep -r` and a disk that fails:** a file that can't be read to its end may end without the error message. In a large file, lines from behind the bad place can still be printed.
- **find and `grep -r` can leave their tree.** When somebody puts a link in a folder's place while they run, they may go through it, and print names or lines from where it leads. Don't pass such a list on to something that deletes. brep's own `-delete` and `-exec` don't go by paths and aren't affected.
- **`grep -r` in a folder that may be read but not entered** leaves out `Permission denied` for links.
- **grep with empty patterns:** with an empty pattern list and `-v`, the `--` between groups can be missing next to binary text. `grep -v -c` with several empty patterns prints a count where GNU grep prints nothing.
- **`grep -i` in en_US on broken text** can miss a match of a class such as `\w`.
- **grep crashes with very little stack,** at `ulimit -s 128` or less.
- **Without an original,** grep rejects a few valid patterns, such as `[:-w:]`.

Fixed in this version:

- **Ranges of digits in en_US and other languages.** There `[0-9]` also holds characters such as `²` and `１`, and `[!0-9]` leaves them out. brep read them as in C, so `find -name '[!0-9]' -delete` could remove files that GNU find keeps, where no original was there to do it. Such calls now go to the original, and without one brep refuses them.
- **Trees deeper than 100 folders:** `find -depth` could end early with a wrong `Permission denied`, and `find -execdir ... {} +`, where brep runs that itself, could skip files with `Bad file descriptor`. In about a thousand attempts neither ran a command in a wrong folder. Commands and deletions now also check that they are in the right one.
- **find called folders missing that were there,** when the first one it looked at beside them was just deleted.
- `[?-`, a set that breaks off within a range, matched some names in find. `--include` and `--exclude` took characters for bytes in the C locale.

## Known differences

- grep, a file whose first NUL byte comes after 96 KiB: which lines are printed before `binary file matches` can differ. In GNU grep it depends on where `malloc` put a buffer, and 3.11 and 3.12 differ from each other.
- find, a folder that may be read but not searched (mode `r--`), met after something was printed: other `Permission denied` messages.
- After the reader of a pipe is gone, as in `grep -r x . | head -1`, how many error messages still appear varies from run to run. GNU grep differs from itself there too.
- `find -printf` with more than 4 KB of output on a full disk: GNU find repeats `No space left on device` for every block it loses, brep says it once.
- find, when `-exec` or `-execdir` locks the folder that find began in, as `chmod 0 {}` does: GNU find gives up at varying points, with messages about its working directory.
