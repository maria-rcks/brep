# How it works

All three tools run independently. The only commands find starts are those requested by its actions.

| Folder | Contents |
|---|---|
| `grep/` | GNU grep's command line, patterns and output on the matching engine of Blood's bgrep |
| `perl/` | the patterns of `grep -P` and `rg -P`, by the rules of PCRE2 10.46, which is Debian 13's. ripgrep 16 has 10.45, which reads patterns the same way |
| `find/` | GNU find's expressions and actions, reading folders on several threads |
| `lib/` | the walk on several threads, output in order, opening and listing folders, name patterns |
| `heap.c`, `copy.c`, `start.c` | memory for many threads, copying with AVX2, and the check for a processor that has it |
| `run.c` | running commands for find in an open directory |
| `scan.c`, `files.c`, `warm.c` | telling in one pass that a file holds no match, opening files in an open folder, and loading files ahead from a slow disk |
| `test/` | fuzzers, hard cases and measurements, see [its README](../test/README.md) |

## grep

1. `args.blood` reads the command line, `pattern.blood` the pattern, into a tree, by GNU's rules. Where a repeat, a brace, an anchor or a bracket stands at an odd place, GNU grep's automaton and glibc's regex read it differently, and one chooses the lines while the other finds the matches in them. `odd.blood` follows both.
2. `needles.blood` finds text that every match must hold, one for each alternative. Lines without any are skipped at the speed of a plain search.
   They also give the shapes for `scan.c`: neighbouring places with the bytes that may stand there, such as five capitals and four digits. In one pass it looks for them and for zero bytes, and most files are done with that.
3. `match.blood` picks a matcher for each block of text. Single words are searched for directly. `lazy.blood`, an automaton built while reading, takes small inputs, because it needs no preparation. bgrep's engine takes large ones. `exact.blood` handles cases where the other matchers differ: broken UTF-8, and characters whose case or class glibc sees its own way (`tables.blood`).
   `lines.blood` looks whole lines up in a table, for `-F -x` with two patterns or more, as in `grep -Fxf list file`.
4. `file.blood` reads and prints like GNU grep, down to the 96 KiB pieces in which it looks for NUL bytes.
   Only a read of nothing ends a file, or an error, which is reported. A short read isn't the end: files in `/proc` come in pieces, and a disk may fail in the middle.
   With `-P`, `perl/` does it instead: `parse.blood` and `groups.blood` read the pattern in PCRE2's order and with its messages, `run.blood` makes a program of it, and `match.blood` runs that, trying one way after the other on a stack of its own. It gives up with an error after 25 million steps back. When a search takes long, `dead.blood` remembers from which places which ways failed and doesn't try them again. Each counts for the steps it took the first time, so the limit ends the same searches as without that. A group that calls itself again at the same place is given up at once. `more.blood` has `\X`, script runs, `(*scs:...)` and the classes of `(?[...])`.
   For more than 384 KiB, `outline.blood` writes a simpler pattern for bgrep's engine, one that every line with a match matches too: a lookbehind at the beginning and a lookahead at the end become plain text, what may be left out at either end is, and back-references take anything. Often that says the very same as the pattern, and then the engine's answer counts. Otherwise `match.blood` looks at the lines it finds. `sketch.blood` times both ways on small pieces of the text now and then and goes on with the faster one. When more threads join, they get the engine of the first one and what it found out. In a block with broken UTF-8 only the broken lines go without the engine.
   A third way looks for characters that stand next to each other in every match, such as two digits, a colon and two digits, and tries the pattern only there. The two rarest such rows are timed as well.

   Against Debian 13's GNU grep, 30 patterns that were written after all this and never tuned for took 0.39 times its processor time in the middle, on texts of 5 to 16 MB and one core. 27 took less and 3 more: `\b(\w+)\s+\1\b` in code 1.8 times, `^\w+(?: \w+){4,}$` 1.6 times, and an hour in a log about the same. The machine was busy. Patterns where nearly every line matches or comes close are where GNU grep's compiled code wins.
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

Command and deletion actions use `find/serial.blood`, as `-depth` does: one thread, one file after the other. It holds the folders on its way open and opens, looks at and deletes files only relative to them, never by a path. So it can't be led out of its tree by a link that takes a folder's place. It keeps up to 100 folders open, always with the last two among them. A program that waits for more files has a number of its own for its folder, and before it runs, and before each deletion, find makes sure that the folder is the one it read. `run.c` starts the programs.

When the output can't be written any more, because the reader is gone or the disk is full, find ends before it changes the next file. GNU find goes on to the end on a full disk. brep also writes what it printed before each deletion, so a record is never behind.

## Unsupported calls

Unsupported options, locales and expressions fail with a diagnostic. grep returns 2 and find returns 1. Neither looks for a system executable. Setting `BLOOD_TOOLS_OFF` has no effect.

- grep takes all options in GNU grep's help. It rejects `-X` with a kind of awk, which isn't in the help.
- grep -P and rg -P reject `\C`, and of the options at the start `(*CR)`, `(*CRLF)`, `(*ANY)`, `(*ANYCRLF)`, `(*NUL)`, `(*NOTEMPTY)`, `(*NOTEMPTY_ATSTART)`, `(*LIMIT_...)` and `(*TURKISH_CASING)`. The message names what it was.
- grep rejects a pattern that isn't UTF-8, in the C locale too.
- grep rejects a group that repeats, as in `(^a){2}` or `(\bx)+`, when it has an anchor in it and glibc has to find the match: with `-w`, `-o` or colour, and in UTF-8 also with the edge of a word or a class in the pattern. glibc misses matches there. It also rejects patterns that GNU grep reads in two ways when they have a backreference or come with `-z`, some ranges, and `\d` with `-i` in the C locale. Backreferences use a bounded search. Exceeding the work or stack limit is an error. Large pattern sets can take longer than GNU grep.
- find accepts -H, -L and -follow with commands and deletion. These options can act on entries outside the starting tree. For linked directories the walk checks the opened directory against the target it inspected and keeps the parent open for the return trip. Commands passed to -exec resolve paths themselves. Some expressions with tests after commands fail validation.
- find reads local users and groups from /etc/passwd and /etc/group, and file system names from /proc/self/mountinfo. Network directory services and the -context predicate are unsupported. Permissions take octal and symbolic modes. Date arguments accept ISO timestamps, epoch seconds and common relative dates. Free-form dates and named time zones are limited. All 13 regex types are recognized, with restrictions on backreferences, escapes and bracket expressions. Print widths and precisions are capped at 1 MiB. Birth times are unavailable on this build.

## Known differences

- grep -P and rg -P count steps their own way. A pattern that takes very long can end with an error where the original still answers, or the other way round.
- grep -P and rg -P, a run of `\P{Lu}` or another property that is left out, with a different one of the same kind behind it, as in `\P{Lu}*\P{Lt}`: PCRE2 10.46 never lets that run give anything back, and so misses matches. Here they are found.
- grep -P, a verb behind a repeat at the beginning, as in `.+?(*PRUNE)x` or `\w+(*SKIP)x`: GNU grep uses PCRE2's JIT, which then passes over some places where a match could begin. Here they are tried, as PCRE2 does without the JIT.
- grep -P and rg -P, `(?[...])` in a pattern with a lookbehind, or with `-w`: PCRE2 10.46 ends with an internal error. Here it works, but for `(?[...])` within the lookbehind, which is an error in both.
- grep -P and rg -P, a pattern with two mistakes: which of them is reported can differ.
- rg -P, with `-o`: a `\b` alone can count one place more or less beside broken UTF-8.

- grep, `-m` with a number below 0: that means no limit, and here it does with `-v` as well. GNU grep 3.11 then prints a part of the lines, as context.
- grep, `-x` and `-w` together on an empty line: GNU grep takes the line feed for the match with `-o` and in colour.
- `--help` and `--version` have texts of their own. The first line of `--version` is GNU grep's, for scripts.
- grep uses simple uppercase mappings in UTF-8. Matching characters of different byte widths can yield different spans from GNU grep. So can `-i` with `ı` or `ſ` and broken UTF-8 in the same line, where a set in brackets may also select another line.
- grep, a file whose first NUL byte or broken text comes after 96 KiB: which lines are printed before `binary file matches` can differ, and with context also which lines around them, and where `--` stands. In GNU grep it depends on where `malloc` put a buffer, and 3.11 and 3.12 differ from each other.
- find, a folder that may be read but not searched (mode `r--`), met after something was printed: other `Permission denied` messages.
- After the reader of a pipe is gone, as in `grep -r x . | head -1`, how many error messages still appear varies from run to run. GNU grep differs from itself there too.
- `find -printf` with more than 4 KB of output on a full disk: GNU find repeats `No space left on device` for every block it loses, brep says it once.
- find, when `-exec` or `-execdir` locks the folder that find began in, as `chmod 0 {}` does: GNU find gives up at varying points, with messages about its working directory.
