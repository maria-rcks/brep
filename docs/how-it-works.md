# How it works

Both programs read the command line first. They hand unsupported calls to the original in `/usr/bin`. `BLOOD_TOOLS_OFF=1` hands over everything.

| Folder | Contents |
|---|---|
| `grep/` | GNU grep's command line, patterns and output on the matching engine of Blood's bgrep |
| `find/` | GNU find's read-only expressions, reading folders on several threads |
| `lib/` | the walk on several threads, output in order, opening and listing folders, name patterns, becoming the original |
| `heap.c`, `copy.c`, `start.c` | memory for many threads, copying with AVX2, and the check for a processor that has it |
| `ask.c` | having the original judge a few lines for grep |
| `scan.c`, `files.c`, `warm.c` | telling in one pass that a file holds no match, opening files in an open folder, and loading files ahead from a slow disk |
| `test/` | fuzzers, hard cases and measurements, see [its README](../test/README.md) |

## grep

1. `args.blood` reads the command line, `pattern.blood` the pattern, into a tree, by GNU's rules.
2. `needles.blood` finds text that every match must hold, one for each alternative. Lines without any are skipped at the speed of a plain search.
   They also give the shapes for `scan.c`: neighbouring places with the bytes that may stand there, such as five capitals and four digits. In one pass it looks for them and for zero bytes, and most files are done with that.
3. `match.blood` picks a matcher for each block of text. Single words are searched for directly. `lazy.blood`, an automaton built while reading, takes small inputs, because it needs no preparation. bgrep's engine takes large ones. `exact.blood` follows glibc to the letter where the others would differ: broken UTF-8, and characters whose case or class glibc sees its own way (`tables.blood`).
   For an unlimited count of lines containing one literal, grep skips building the engine. For five to eight bytes it compares 32 starts at once and uses the newline positions to count a line only once. If fewer than two lines match in the first 1,024 starts, bgrep's literal counter handles the rest.
   `lines.blood` looks whole lines up in a table, for `-F -x` with eight patterns or more, as in `grep -Fxf list file`.
4. `file.blood` reads and prints like GNU grep, down to the 96 KiB pieces in which it looks for NUL bytes.
   Only a read of nothing ends a file, or an error, which is reported. A short read isn't the end: files in `/proc` come in pieces, and a disk may fail in the middle.
5. `tree.blood` searches folders with the walk below. `parts.blood` searches files above 2 MB in parts on several threads, cut where GNU grep would begin a new read. A part doesn't know how many lines came before it, so its line numbers are filled in when it is printed.

## Many threads, one order

Both print in GNU's order, whichever thread finishes first (`lib/tree.blood`, `lib/out.blood`).

- One thread begins alone. Soon three more join, and then the rest: for grep after 0.8 and 2 milliseconds, on all idle cores, and for find after a tenth of one, on half of them, because more only wait for the kernel. With `-maxdepth` up to 3, find waits a full one. Once it is known what is left, because no folder there leads further down, the one thread goes by how long the files before took. If the rest takes less than 4 milliseconds, it goes on alone.
- What nobody has begun lies in one place. Each thread takes the next piece from its front, a few folders or part of a file, and when nothing is left there, a thread puts down what it has beyond its next files. So all threads work close behind the printing.
- The pieces form a chain in the order of their output. Whoever has the first unfinished one writes directly. The others hold their output, together up to 128 MB, which only a slow reader or very many matches reach.
- Each thread has its own table of open files, because the kernel locks a shared one for every open and close.
- A thread keeps up to eight folders open and opens what is in them by its name, so the kernel doesn't go through the whole path again.
- A folder can only lie below itself where something is mounted. So brep has the kernel open folders without crossing a mount, and compares them with those on their way only where that fails.
- Only the starting point is opened by its path. The walk keeps it open, and each thread finds its way from there with `openat2`, which refuses to go through a link. So nobody can lead brep out of the tree by putting a link in a folder's place while it runs. Where a kernel or container refuses that call, it goes one folder at a time with `O_NOFOLLOW`.
- When grep has to wait for the disk, 24 more threads ask for the files of each folder ahead (`warm.c`). They only open and close, so no answer depends on them.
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

Grep reads regular `--exclude-from` lists in option order. It hands a pipe or standard input to the original before opening or consuming the list if possible. With no original, it reads those lists directly.

Grep can read patterns from a pipe, as in `-f -` or `-f <(...)`, before it knows whether the pattern needs the original. For a search in Blood, the pipe stays empty. Only a handoff needs a copy. Normally a file in memory takes the pipe's number. When a search operand reopens that descriptor, grep uses a fresh pipe so the original can read the patterns just once. If they exceed pipe capacity, only the pattern option gets a separate file in memory. An error in those patterns can then name the replacement descriptor. If the original is missing, an unsupported grep call can end with 127 or 2. brep is never taken for the original: `start.c` puts a mark into the file, and a file with that mark is passed over. So is a script that leads to such a file. A packed program or one that can't be read is started: if it is brep, it notices that it would start the file it runs from.

## What the originals still answer

- **grep:** `-P`, `-w`, `-b`, `-z`, `-R`, `-y`, `-T`, `-U`, `-d`, `-D`, `GREP_COLOR` with colour, `--label`, back-references, `\B`, `\<` and `\>` in UTF-8, `` \` ``, `\'`, rare classes such as `[[:upper:]]` and `[[.x.]]`, ranges past ASCII, `-i` with letters past ASCII or a backslash before a letter, `*` with nothing before it, anchors in a group that repeats, `{0}`, several patterns with word edges under `-o` or `-x`, `-o -v` with `-m` and context, and every pattern GNU grep rejects.
- **find:** `-exec`, `-execdir`, `-ok`, `-okdir` and `-delete` where there is an original, `-ls`, `-newer`, `-newermt`, `-perm`, `-links`, `-user`, `-regex`, `-L`, dates in `-printf`, and tests that follow an action.
- **both:** other locales than C, C.UTF-8 and en_US.UTF-8; in en_US.UTF-8 also every range, such as `[a-z]` and `[0-9]`, and `[[=a=]]`, because only glibc knows a language's order of characters, and `-i` with classes; `--help`, `--version`, and any error in the command line.

## Many patterns

With more than 56 words (40 with `-i`) or 8 other patterns for single files, or 64 for folders, grep goes to the original, which is quicker there. Without an original brep answers, only slowly: 500 regular expressions over 6 MB take seconds.

## Known differences

- `grep -i` on lines with one of about 60 letters whose other case takes more or fewer bytes, such as `ı`, `ſ` and `ɐ`: with patterns such as `\w` or `[^a]`, and with `-o` or colour, the original judges these lines, which brep asks for them (`grep/asked.blood`). Without an original grep ends with 127 when it meets one. GNU grep itself gives now one answer, now another for a few of them.
- grep, a file whose first NUL byte or broken text comes after 96 KiB: which lines are printed before `binary file matches` can differ, and with context also which lines around them, and where `--` stands. In GNU grep it depends on where `malloc` put a buffer, and 3.11 and 3.12 differ from each other.
- find, a folder that may be read but not searched (mode `r--`), met after something was printed: other `Permission denied` messages.
- After the reader of a pipe is gone, as in `grep -r x . | head -1`, how many error messages still appear varies from run to run. GNU grep differs from itself there too.
- `find -printf` with more than 4 KB of output on a full disk: GNU find repeats `No space left on device` for every block it loses, brep says it once.
- find, when `-exec` or `-execdir` locks the folder that find began in, as `chmod 0 {}` does: GNU find gives up at varying points, with messages about its working directory.
