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
3. `match.blood` picks a matcher for each block of text. Single words are searched for directly. `lazy.blood`, an automaton built while reading, takes small inputs, because it needs no preparation. bgrep's engine takes large ones. `exact.blood` handles cases where the other matchers differ: broken UTF-8, and characters whose case or class glibc sees its own way (`lib/tables.blood`).
   `lines.blood` looks whole lines up in a table, for `-F -x` with two patterns or more, as in `grep -Fxf list file`.
   From 16 patterns on, `words.blood` takes those that are all plain text: bgrep's engine chooses the lines, and where a match is and whether it is a word is looked up in the sorted list. `sieve.blood` takes expressions. It looks for a piece of plain text from each, and in the lines with one only the patterns that it belongs to are tried. Up to 15 patterns without such a piece of two characters, as `[0-9]*`, get an engine for themselves. With more of those the engine gets all of them as one, and some hundreds then take seconds for a few megabytes.
4. `file.blood` reads and prints like GNU grep, down to the 96 KiB pieces in which it looks for NUL bytes.
   Only a read of nothing ends a file, or an error, which is reported. A short read isn't the end: files in `/proc` come in pieces, and a disk may fail in the middle.
   With `-P`, `perl/` does it instead: `parse.blood` and `groups.blood` read the pattern in PCRE2's order and with its messages, `run.blood` makes a program of it, and `match.blood` runs that, trying one way after the other on a stack of its own. It gives up with an error after 25 million steps back. When a search takes long, `dead.blood` remembers from which places which ways failed and doesn't try them again. Each counts for the steps it took the first time, so the limit ends the same searches as without that. A dead end holds only while all that is read further on is the same: where groups begin and end whose text comes again or that a condition asks for, how often a repeat went round, and where a lookaround or a call goes back to. With verbs nothing is remembered. `ahead.blood` looks at the program before it runs and notes what each next character leaves possible: a way that is bound to fail isn't kept, and a run that could only be taken again at the same place gives nothing back. A group that calls itself again at the same place is given up at once. A pattern that never leaves another way open, as `\b\w{5}\b`, runs in `straight.blood` instead, which remembers nothing. `more.blood` has `\X`, script runs, `(*scs:...)` and the classes of `(?[...])`.
   For more than 384 KiB, `outline.blood` writes a simpler pattern for bgrep's engine, one that every line with a match matches too: a lookbehind at the beginning and a lookahead at the end become plain text, what may be left out at either end is, and back-references take anything. Often that says the very same as the pattern, and then the engine's answer counts. Otherwise `match.blood` looks at the lines it finds. `sketch.blood` times both ways on small pieces of the text now and then and goes on with the faster one. When more threads join, they get the engine of the first one and what it found out. In a block with broken UTF-8 only the broken lines go without the engine.
   A third way looks for characters that stand next to each other in every match, such as two digits, a colon and two digits, and tries the pattern only there. The two rarest such rows are timed as well.

   Two shortcuts pass over places where no match can begin. When a text has to come and only some characters can stand before it, as in `\d+(?:\.\d+)?ms`, the search looks for the text and goes back over those. And where the first character has to come again, as in `(\w)\w*\1`, it is looked for before anything is tried.

   Against Debian 13's GNU grep, on texts of 5 to 16 MB and one core, 30 patterns took 0.36 times its processor time in the middle and 0.83 times at worst. The work was done on those. 30 others, written later and measured once before anything was changed for them, took 0.5 times in the middle, 27 of them less than GNU grep. By now one is left, `-o` with `\b\w{5}\b`, at 1.15 times. Patterns where nearly every line comes close to a match and no simpler one tells which don't are the hardest. There GNU grep's compiled code wins.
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

## How find reads its tests

`expression.blood` reads the command line from left to right and looks up every file, user and date on the way, so messages come in GNU find's order. Then it puts tests that need only the name before the others, but never past an action, by the rules of GNU find's `opt_expr`. That decides which commands run and what is deleted, so it is followed even where it is odd: in `( -exec a ; -type f -name b ) -name c` the last test is done first.

`pattern.blood` reads `-regex` the way glibc does, for all 13 kinds, and writes it down again for the engine of grep. Patterns with a back-reference or the edge of a word go to that of `grep -P`. `date.blood` reads dates.

With `-L` and `-H`, commands and deletion can reach what is outside of the starting tree, as in GNU find. For a linked folder the walk makes sure that the one it opened is the one it looked at. Programs that `-exec` starts go by the path they are given.

## What changes files

Command and deletion actions use `find/serial.blood`, as `-depth` does: one thread, one file after the other. It holds the folders on its way open and opens, looks at and deletes files only relative to them, never by a path. So it can't be led out of its tree by a link that takes a folder's place. It keeps up to 100 folders open, always with the last two among them. A program that waits for more files has a number of its own for its folder, and before it runs, and before each deletion, find makes sure that the folder is the one it read. `run.c` starts the programs.

When the output can't be written any more, because the reader is gone or the disk is full, find ends before it changes the next file. GNU find goes on to the end on a full disk. brep also writes what it printed before each deletion, so a record is never behind.

## Unsupported calls

What grep, find and rg refuse, each with what it would take. They say so and end with code 2, find with 1. None looks for the original. Everything else of GNU grep 3.11, findutils 4.10 and PCRE2 is there.

**grep**

| Refused | What it would take |
|---|---|
| Locales other than C, C.UTF-8 and en_US.UTF-8 where they are installed, and in en_US every range and equivalent, as `[a-z]`, `[0-9]` and `[=a=]` | that language's order of letters from glibc, a table for each: large |
| More than 20,000 bytes of patterns when one of them isn't plain text, with `-z`, or with `-i` and letters past ASCII | for expressions a way to join what was made of each alone, which 16 and more of them already have: medium |
| A pattern that isn't UTF-8, or one with a zero byte in it, which only `-f` can bring | patterns as bytes from the command line to the matchers: medium |
| A repeated group with an anchor in it, as `(^a){2}` or `(\bx)+`, with `-o`, `-w` or colour | glibc misses matches there, and they would have to be missed alike: large, for little |
| A few patterns that GNU grep reads in two ways, with a back-reference or `-z`, as a repeat behind `\b` | the same, one by one: medium |
| `-X` with a kind of awk, which `--help` doesn't mention | find reads those already: small |

**grep -P and rg -P**

| Refused | What it would take |
|---|---|
| `(*CR)`, `(*CRLF)`, `(*ANY)`, `(*ANYCRLF)`, `(*NUL)` | other ends of lines for `.`, `^` and `$`: medium |
| `(*NOTEMPTY)`, `(*NOTEMPTY_ATSTART)`, `(*LIMIT_...)` | small |
| `\C`, `(*TURKISH_CASING)` | a byte within a character, and another table of cases: small each |

**find**

| Refused | What it would take |
|---|---|
| `-context` | SELinux. GNU find refuses it too where there is none |
| Ranges such as `[a-c]` and equivalents such as `[=a=]` in a language's locale | as for grep |
| Widths above 1 MiB in `-printf` | nothing but a use for it |
| Users and groups that aren't in `/etc/passwd` and `/etc/group` | asking a directory service: medium |

**rg** has a part of ripgrep.

| Refused | What it would take |
|---|---|
| `-U` (`--multiline`), `--null-data` | matches over several lines in the search and in the printing: large |
| `--json`, `--stats`, sorting by time | small to medium |
| `-L`, `-z`, `--pre`, `--pre-glob`, `--binary`, `-uuu` | following links with a check for loops, and starting programs: medium |
| `--auto-hybrid-regex`, lookarounds without `-P` | choosing the engine by the pattern: small |
| `--stop-on-nonmatch`, `--no-ignore-messages`, `--pcre2-version`, `--generate`, `--hostname-bin`, `--dfa-size-limit`, `--regex-size-limit`, `--debug`, `--trace`, `RIPGREP_CONFIG_PATH` | small each, and some can only be accepted without effect |
| With `-P`: colour, `--replace`, `--column`, `--byte-offset`, `--vimgrep`, `--trim`, `--max-columns`, `--passthru`, `--no-unicode`, own separators | one printer for both engines: medium |
| With `--replace`: context, colour and several ways to print, see [the guide](guide.md#rg) | the same |

## Known differences

- find `-regex` with a back-reference: glibc reports some paths that don't match, as `a/_-_` for `.*/(\w*)\w*(\1\W?){2,}`, and misses others. Here they are right.
- grep -P and rg -P count steps their own way. A pattern that takes very long can end with an error where the original still answers, or the other way round.
- grep -P and rg -P, a run of `\P{Lu}` or another property that is left out, with a different one of the same kind behind it, as in `\P{Lu}*\P{Lt}`: PCRE2 10.46 never lets that run give anything back, and so misses matches. Here they are found.
- grep -P, a verb behind a repeat at the beginning, as in `.+?(*PRUNE)x` or `\w+(*SKIP)x`: GNU grep uses PCRE2's JIT, which then passes over some places where a match could begin. Here they are tried, as PCRE2 does without the JIT.
- grep -P and rg -P, `(?[...])` in a pattern with a lookbehind, or with `-w`: PCRE2 10.46 ends with an internal error. Here it works, but for `(?[...])` within the lookbehind, which is an error in both.
- grep -P and rg -P, a pattern with two mistakes: which of them is reported can differ.
- rg -P, with `-o`: a `\b` alone can count one place more or less beside broken UTF-8.

- grep, `-m` with a number below 0: that means no limit, and here it does with `-v` as well. GNU grep 3.11 then prints a part of the lines, as context.
- grep, a long list of plain text with `-w`, and with `-o` or in colour: behind a match GNU grep shortens the next ones by too much or passes them over, by mistake. Here they are all found.
- grep, `-z` with `^` or `$` within a pattern: as in GNU grep, they hold at a newline in the record only where glibc's regex decides, which is in UTF-8 with a class, a range or `[^...]`, and only for a newline that the match takes. With `-w` a few such matches are missed here.
- grep, two mixtures of patterns: `-i -o -e q -e '\the'`, where GNU grep finds `the` and with `\the` alone doesn't, and `-E -e '{a*' -e '\B'`, where it selects a few more lines than with either. Here both are as with one pattern.
- grep, `-x` and `-w` together on an empty line: GNU grep takes the line feed for the match with `-o` and in colour.
- `--help` and `--version` have texts of their own, in find too. The first line of `--version` is the original's, for scripts.
- grep uses simple uppercase mappings in UTF-8. Matching characters of different byte widths can yield different spans from GNU grep. So can `-i` with `ı` or `ſ` and broken UTF-8 in the same line, where a set in brackets may also select another line.
- grep, a file whose first NUL byte or broken text comes after 96 KiB: which lines are printed before `binary file matches` can differ, and with context also which lines around them, and where `--` stands. In GNU grep it depends on where `malloc` put a buffer, and 3.11 and 3.12 differ from each other.
- find, `-samefile` with a named pipe: GNU find opens it and waits until somebody writes. Here it is only looked at.
- find, `-O` and `-D` are accepted. The order of tests is always that of GNU find's usual level, `-O1`. Higher levels can only change which files it complains about. `-D` shows nothing, and says so.
- find, `-fprintf` and its like with a mistake further on: GNU find has made or emptied the file by then. Here it stays as it was.
- find, `-L` with `-execdir ... {} +` in a folder that can't be entered: GNU find can end with a message about its working directory. Here it goes on.
- find, a folder that may be read but not searched (mode `r--`), met after something was printed: other `Permission denied` messages.
- After the reader of a pipe is gone, as in `grep -r x . | head -1`, how many error messages still appear varies from run to run. GNU grep differs from itself there too.
- `find -printf` with more than 4 KB of output on a full disk: GNU find repeats `No space left on device` for every block it loses, brep says it once.
- find, when `-exec` or `-execdir` locks the folder that find began in, as `chmod 0 {}` does: GNU find gives up at varying points, with messages about its working directory.
