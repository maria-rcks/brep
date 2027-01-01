# brep in detail

GNU grep and find for Linux, rewritten in [Blood](https://blood-lang.org): the same options, output, order and exit codes, in less time.

## How much faster

Fastest in 39 of 56 tests, tied in 9, behind in 8. It is behind bgrep in five searches and behind bfd in three, all of them in the smaller tree on 4 cores. brep prints in GNU's order, and those two don't.

[All tests](numbers.md)

## Known faults

They are fixed in the next version.

- With standard input closed, `--include`, `--exclude` and `--exclude-dir` don't count for files named on the command line.
- With `-f -` or `-f <(...)`, `/dev/stdin` as a file to search shows the patterns, and a folder as standard input gives no error.
- `-f -` on a non-blocking pipe that is still open can take the patterns that have arrived for all of them.

## Build

You need Blood 0.0.30, clang 16 or newer, lld and musl-dev.

```sh
./build        # makes grep, find and rg in dist/linux-x86_64
```

Put grep and find in a folder that comes first on `PATH`. It runs on x86-64 and is checked against GNU grep 3.11 and findutils 4.10 on Debian 13. Early work.

## What it answers itself

- **grep:** basic, extended and fixed patterns with every option of GNU grep 3.11, also by the beginning of a long name, in the C, C.UTF-8 and en_US.UTF-8 locales. `-P` has [limits of its own](how-it-works.md#unsupported-calls).
- **find:** every test, action and option of GNU find 4.10, in any order, with its 13 kinds of `-regex`, all directives of `-printf` and dates in words as `date -d` takes them. [What is left out](how-it-works.md#unsupported-calls) is little.

Unsupported calls fail with a diagnostic. See [limitations and known differences](how-it-works.md#unsupported-calls).

`-P` takes Perl-compatible patterns as PCRE2 10.46 reads them: `\b \d \w \s`, lazy and possessive repeats, `{,3}` and `{1, 3}`, lookahead, lookbehind of up to 255 characters even where its length varies, `\K`, named groups and back-references, atomic groups, `(?i)` and the other options, `\Q..\E`, `\x{...}`, `\p{...}`, `\X`, conditions, recursion, script runs, `(*SKIP)` and the other verbs, `(*scs:...)` and classes with operators, `(?[...])`. A pattern that needs too many steps ends with GNU grep's error.

## rg

`ONLY=rg ./build` makes a static `dist/linux-x86_64/rg`. It uses the pinned Blood
`bgrep` and `walk` libraries directly. No installed ripgrep is needed. On CPUs
without AVX2 the program reports the requirement and exits 127.
At `f80a091`, the stripped x86-64 build with Blood 0.0.22 and no LTO
(`ONLY=rg QUICK=1 ./build`) measured 3,715,976 bytes.

```sh
rg -n --no-heading 'fn (search|read)' grep lib
rg -F -e 'Engine.new(' -e 'Ctx.new(' -g '*.blood'
rg -n -f patterns.txt src
rg -n --no-heading --color=never -r 'id=hidden' 'id=[0-9]+' src
printf '%s\n' 'Engine.new(' 'Ctx.new(' | rg -F -f - grep lib
rg --type-list
rg --type-add 'source:include:rust,blood' -t source needle src
rg --files --hidden -g '!.git' -g '*.md'
rg --files --no-require-git extracted/
rg --files --sortr path -g '*.blood' grep lib
rg --files --glob-case-insensitive -g '*.ts' -g '!*.generated.ts'
```

With no path, a search reads piped or redirected input. Otherwise it searches the
current directory. `--files` lists paths even when input is piped. A named `-`
means standard input. An implicit directory search prints `src/app.ts` where
an explicit `.` prints `./src/app.ts`. Directory order can vary by default.

`--sort path` walks each input in ascending order and keeps explicit inputs in
command-line order. `--sortr path` orders paths from all inputs together in
descending order, comparing one path component at a time. With multiple inputs
the reverse sort buffers the filtered filenames before searching. Overlapping
inputs can produce duplicates. Both modes keep matching lines in file order.
The last sort option wins.

`-f FILE` or `--file FILE` reads one UTF-8 pattern per line. LF and CRLF
both work, and the last line needn't end in a newline. The patterns are
regular expressions unless you use `-F`. Repeat `-f` or mix it with `-e` in
the order you want matches tried. With `-o`, the first pattern wins when
two matches start at the same position.

A blank line supplies an empty pattern, which normally matches every line.
An empty file contributes no patterns. With no patterns, a search returns 1
unless inverted with `-v`. As in ripgrep 16, inversion then selects every
line. Ripgrep 14 returns 1 even with `-v`.

Use `-f -` to read patterns from stdin and search named paths or, by
default, the current directory. Asking to read patterns from stdin twice
or to also search stdin exits 2. With a named pattern file, you can still
pipe the text to search. `--files` lists paths without reading pattern files.

Walks skip hidden paths, symlinks and ignored files by default. Rules include
`.ignore`, `.rgignore` and, in a repository, `.gitignore` and `.git/info/exclude`.
`--hidden` includes dotfiles, including `.git`. `--no-ignore` disables ignore rules.
`-uu` does both. Explicit files are searched even if hidden or ignored.

For an extracted source tree without a Git checkout, `--no-require-git`
applies `.gitignore` rules from the search root, its parents and nested
directories. Add `--no-ignore-parent` to skip rules above the search root.
The last of `--require-git` and `--no-require-git` wins. `--no-ignore`
disables ignore files in either order. `--no-ignore-vcs` skips Git rules
while keeping `.ignore` and `.rgignore`.

As in ripgrep 16, a rule such as `/pkg/src/generated.ts` in a parent
`.gitignore` is relative to that parent even when the search starts in
`pkg`. Ripgrep 14 can miss that rule.

`--type-list` prints the file types available to `-t` and `-T` in name order.
It reads neither stdin nor pattern files and never walks the input paths.
The last mode wins. For example, `rg --type-list -c needle src` counts
matching lines, `rg -c --type-list` lists types and `rg --type-list --files src`
lists paths. If a search mode such as `-l` or `-c` wins, omitting the pattern
exits 2.

Use `--type-clear rust --type-add 'rust:*.rust'` to replace the Rust globs
for one invocation. Changes apply in argument order on either side of
`--type-list`. An `include` copies the globs defined at that point. Listing
returns 0 if it prints any types and 1 if all types have been cleared.

The pinned bgrep library supplies all 231 definitions from ripgrep 16.0.0
and 18 more, including `blood`, `rs` and `yml`. It also accepts hyphens and
underscores in custom type names, which ripgrep 16 rejects. Avoid naming
a custom type `all`. Unlike ripgrep 16, bgrep accepts the definition, but
`-t all` still selects every defined type.

Use `--iglob '*.ts'` to match `.ts`, `.TS` and mixed-case extensions.
It ignores ASCII case in file and directory names. Non-ASCII letters
remain distinct. The query stays case-sensitive unless you change it
with a search option such as `-i`.

Use `--glob-case-insensitive` to ignore ASCII case in every `-g` or
`--glob` rule, including exclusions. The last of `--glob-case-insensitive`
and `--no-glob-case-insensitive` applies to the entire command, even to
earlier rules. Neither switch changes `--iglob` or the search pattern.

As in ripgrep, all `-g` rules apply first, followed by all `--iglob` rules,
even if the flags are interleaved. Within each group the last matching
rule wins. To exclude generated files, for example, use
`--iglob '*.ts' --iglob '!*.generated.ts'`. A positive glob can select
an ignored file. To reach it, the walk must also enter its parent directories.

As in an ignore file, an unescaped `#` at the start of a `-g` or `--iglob`
value makes it a comment. Use `-g '\#app.ts'` to include files named `#app.ts`
or `-g '!#app.ts'` to exclude them. A path given directly, as in
`rg needle '#app.ts'`, needs no backslash.

Trailing ASCII spaces in a glob are ignored. For example, `-g '*.ts' -g '!*.ts '`
excludes all TypeScript files selected by the first rule. Escape a final space
with a backslash to match it literally. Like ripgrep 16, brep stops trimming
at an escaped space and keeps trailing tabs.

A slash inside a `-g` or `--iglob` pattern anchors the whole glob to the working directory,
including every brace alternative. For example, `rg --files -g '{*.ts,src/*.rs}' src`
lists Rust files directly under `src`. The `*.ts` alternative only matches files
in the working directory. The same rule applies to negated globs.

Binary files can appear in `--files` even when a search skips their contents.

When piped, matches have a path prefix except for a single file or stdin. Use
`-H` or `-I` to override that. A terminal defaults to headings and line numbers.
`--no-heading` puts paths on matching lines. `-n` adds line numbers. Common flags
include `-i -S -w -v -F -e -l -c -q -o -m -A -B -C -g -t -d -0` and `--color=never`.

`-r TEXT` or `--replace TEXT` substitutes text for every non-overlapping
match in the output. Files stay unchanged. For example, `rg --color=never -r X foo`
prints `X and X` for a line containing `foo and foo`. Add `-o` to print each `X` on
its own line. Empty replacement text removes the matched bytes. Backslashes
are literal.

Use `$0` or `${0}` for the whole match and `$$` for a literal dollar sign.
Quote the replacement to keep the shell from expanding it. For example,
`rg --color=never -r '$$${0}USD' '[0-9]+'` prints `$12USD` for a match of
`12`. Use braces before an ASCII letter, digit or underscore. A bare
`$0USD` would name a capture. Other dollar forms, including numbered and
named capture groups, and line breaks in the replacement exit 2 before
reading input.

With `-l` or `--files-with-matches`, brep validates the replacement and
prints just the name of each matching input, once per input. A match on
stdin prints `<stdin>`. Use `-0` or `--null` to end each name with a NUL
byte, even if a name contains a newline. With `-m0` or no matches,
brep prints no names and returns 1 unless an error occurs.

Use `--files-without-match` with `-r` to list inputs that have no match.
Brep validates the replacement and leaves the names unchanged. An empty
file qualifies even for an empty pattern. Use `-0` for NUL-terminated
names. The command returns 0 if it lists an input, 1 if it lists none,
or 2 on error. Adding `-q` to this combination exits 2 before reading
input because ripgrep 14 and 16 disagree on the exit status.

With `-r`, use `-vl` to list inputs containing at least one nonmatching
line. Use `-v --files-without-match` to list empty inputs and inputs where
every line matches. Use `-vc` to count nonmatching lines per input.
For example, `printf 'foo\nbar\nlast' | rg -vc -r X foo` prints `2`.
Use `--include-zero` to show zero counts. An input with no nonmatching
lines still returns 1 when searched alone.

Use `-qv -r X foo` to check for a line that does not match `foo`.
The first such line stops the search and returns 0, even after a file
error. If every line matches or the input is empty, the command returns
1, or 2 if a file error occurred. With `-m0`, it skips the search and
returns 1.

These modes never render the replacement. An empty set of patterns
from `-f` exits 2 because ripgrep 14 and 16 disagree on its
inversion. With `-f -`, supply an explicit `-e` pattern as well or brep
exits 2 before reading stdin. An empty pattern (`-e ''`) counts as a pattern.

With `-c` or `--count`, brep validates the replacement and counts matching
input lines per file. Use `--count-matches` or `-co` to count individual
matches. For example, `printf 'old old\nold\n' | rg --count-matches -r X old`
prints `3`. Adding `-m1` counts both matches on the first matching line
and prints `2`. With `--null`, a NUL byte separates the filename from the
count and a newline follows the count.

Path and count summaries with `-r` accept `-A`, `-B` and `-C` without
printing context lines. For example, `rg -c -r X -C2 hit src` counts
matching lines per file. With `-r` and a positive `-m` limit, counts
with trailing context exit 2 before reading input because ripgrep 14
and 16 count differently past the limit. Use `-B` or add `-A0` to
disable trailing context.

These summaries also accept `--trim` with `-r`. Matching still uses the
original indentation, and whitespace in filenames is preserved.
`-M` (`--max-columns`) and `--max-columns-preview` leave paths and counts
unchanged. Even matches beyond the display limit count. Adding `--column`
or `-b` (`--byte-offset`) to a summary prints no match positions.

With `-q` or `--quiet`, brep validates the replacement and prints no
matches. The first match returns 0 even if a previous file produced an
error on stderr. With no match it returns 1, or 2 if a file error occurred.

With `-r`, path summaries, counts and quiet searches ignore
`--field-match-separator`, even when it is empty. A filename and count
are still separated by a colon or, with `-0`, a NUL byte. Quiet searches
also accept `-0` and print nothing.

Replacement supports line numbers, filenames and headings. Use
`--color=never` when printing replacements to a terminal. Other output
modes, forced color and custom path separators exit 2 with `-r`. Only path
summaries, line counts and plain quiet searches accept `-v` with `-r`.
Adding `-o` or `--passthru` to `-qv`, adding `-o` to `-vc`, or using
`-v --count-matches` exits 2 with `-r`. Printing lines with
`--field-match-separator` or `-0` also exits 2. Outside path and count
summaries, brep rejects context, `--column`, `--byte-offset`, `--trim`,
`--max-columns` and `--max-columns-preview` with `-r`.

Use `rg --passthru -r new old` in a pipeline to replace every match and
keep the other lines. The same command with a file path writes to stdout
and leaves the file untouched. The last output line ends with a newline
even when the input lacks one. If nothing matches, the command still
prints the input lines and returns 1. Empty input also returns 1.

With `--passthru -r`, `-m0` or `--max-count=0` skips the search, prints
nothing and returns 1. Pattern files supplied with `-f` still have to be
readable. The last match limit wins.

Brep rejects `-o` and positive match limits with `--passthru -r` before
reading input. At a positive limit, ripgrep 14 stops printing while
ripgrep 16 prints the rest of the input unchanged.

Use `-m NUM` or `--max-count NUM` with `-B`, `-A` or `-C` to limit each file
separately. For example, `rg -n -m1 -C2 hit src` shows up to two lines on
each side of the first hit in each file. Another hit in the trailing lines
keeps its match marker without extending the window. As in ripgrep 16,
`-c` and `--count-matches` include those hits. Ripgrep 14 stops counting at
the limit.

Exit status is 0 for a match or listed path, 1 for none, 2 for a usage, pattern
or I/O error. With `-q`, a match wins over an error. An implicit search that
found no files to search reports an error. An explicit empty directory returns 1.

This is a subset. Unsupported requests exit 2, including `-U`, `-z`,
`-L`, `--pre`, `--json`, `--stats`, `--binary`, `--null-data`,
time sorting, and look-around without `-P`.

`-P` takes the patterns of [`grep -P`](#what-it-answers-itself), with classes and `\b` by Unicode as in
ripgrep. It searches one file after the other. With it, color, `--replace`, `--column`,
`--byte-offset`, `--vimgrep`, `--trim`, `--max-columns`, `--passthru`, `--no-unicode`, custom
separators, and `-o` or `--count-matches` together with `-v` exit 2. So do files with a NUL byte that
are named on the command line, unless `-a` is given, and `--count-matches` where a match is empty.

`RIPGREP_CONFIG_PATH` (or `BGREP_CONFIG_PATH`) is read: one argument per line,
blank lines and `#` comments skipped, and the command line overrides it.
`--no-config` skips it, and unsupported options named in it, like `--pre`, are
refused by name.
Diagnostics, built-in type definitions and regex syntax follow bgrep. Files
with a first NUL beyond 64 KiB can give different binary notices and context.

Run `uv run --no-project test/rg.py` to compare against `/usr/bin/rg`.
Set `RIPGREP` to an absolute path to test against another ripgrep.
