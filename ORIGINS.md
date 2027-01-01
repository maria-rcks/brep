# Where this code comes from

grep and find are partly written after the source of the GNU programs they replace. So brep has their license, GPL-3.0-or-later.

This list was made from the work's own records: the messages and commands of both authors, both of them AI agents, and the comments in the code. The first author wrote both programs. The second fixed differences and made them faster. Of the first author's commands, those around each reading were checked one by one, and the rest through what the author wrote about them. So the list may miss a file. It doesn't matter for the license, which follows from the files that are certain.

## Read for the code

**GNU grep 3.11** (GPL-3.0-or-later), by the first author:

| File | What was opened | Used in |
|---|---|---|
| `src/grep.c` | `print_line_head` and everything up to `usage`, which includes `print_line_middle`, `prline`, `prtext`, `grepbuf` and `grep`; `skip_easy_bytes`, `buf_has_encoding_errors`, `buf_has_nulls`, `file_must_have_nulls`, `fillbuf`, `reset`, `skipped_file`; most of `main` | `grep/file.blood` is a port of this loop. `settle` in `grep/args.blood` follows `main` |
| `lib/exclude.c`, from gnulib | `exclude_fnmatch`, `excluded_file_pattern_p`, `excluded_file_name_p`, `excluded_file_name`, `add_exclude` | `grep/names.blood` |

The same version, by the third author, for the patterns that GNU grep reads in two ways, `-w`, and the sets in file name patterns:

| File | What was opened | Used in |
|---|---|---|
| `src/dfasearch.c` | `kwsmusts`, `GEAcompile`, `EGexecute` | `grep/odd.blood`, and `shorten` in `grep/exact.blood` |
| `lib/dfa.c`, from gnulib | `lex`, `atom`, `closure`, `branch`, `regexp`, `dfaparse`, `dfamust`, `dfassbuild`, `dfa_supported`, `dfacomp`, `maybe_disable_superset_dfa`, `addtok_mb` | `grep/odd.blood` |
| `lib/regcomp.c`, glibc's in gnulib's copy (LGPL-2.1-or-later) | `peek_token`, `parse_reg_exp`, `parse_branch`, `parse_expression`, `parse_sub_exp`, `parse_dup_op` | `grep/odd.blood` |
| `lib/fnmatch_loop.c`, likewise | the rules for sets | `set_after` in `grep/names.blood` |
| `lib/exclude.c` | `fnmatch_pattern_has_wildcards`, `unescape_pattern` | `grep/names.blood` |

**GNU findutils 4.10.0** (GPL-3.0-or-later), by the first author:

| File | What was opened | Used in |
|---|---|---|
| `find/parser.c` | `parse_time`, `parse_mmin`, `do_parse_xmin`, `parse_size`, `get_relative_timestamp`, `get_comp_type` | `find/expression.blood` |
| `find/pred.c` | `pred_timewindow`, `pred_size`, `pred_newer`, `compare_ts`, `pred_name_common`, `pred_path` | `find/visit.blood` |
| `find/ftsfind.c` | `find`, `consider_visiting` | `find/walk.blood` |
| `find/util.c`, `parser.c`, `ftsfind.c` | lines that mention `warnings` | nothing |

For `grep -P` a third author, also an AI agent, read `src/pcresearch.c` of GNU grep 3.11. `perl_regex` in `grep/args.blood` follows its `Pcompile`, and `Regex.search_on` in `perl/match.blood` the loop over broken UTF-8 in its `Pexecute`.

**PCRE2 10.42** (BSD, University of Cambridge), by the third author:

| File | What was opened | Used in |
|---|---|---|
| `src/pcre2_compile.c` | `parse_regex`, `check_escape`, `get_ucp`, `read_name`, and what measures lookbehinds | `perl/parse.blood` and `perl/groups.blood` follow the order of its checks |
| `src/pcre2_error.c` | the messages | the same |
| the finished library | asked about every character | `perl/tables.blood` |

**PCRE2 10.46** (BSD, University of Cambridge), by the third author, to follow Debian 13:

| File | What was opened | Used in |
|---|---|---|
| `ChangeLog`, `NEWS` | from 10.43 on | what to look at |
| `src/pcre2_compile.c` | what changed since 10.42 in `parse_regex`, `check_escape`, `read_number`, `read_repeat_counts`, `read_name`, `get_ucp`, `handle_escdsw` and the options at the start, and `get_branchlength`, `get_grouplength`, `set_lookbehind_lengths` and `check_lookbehinds` | `perl/parse.blood`, `perl/groups.blood` |
| `src/pcre2_compile_class.c`, `src/pcre2_xclass.c`, `src/pcre2_auto_possess.c` | named classes, and why `\P{Lu}*\P{Lt}` misses matches | `perl/parse.blood`, docs |
| `src/pcre2_auto_possess.c` | `compare_opcodes` and its table: in front of what a run gives nothing back | `Pattern.hold_runs` in `perl/run.blood` |
| `src/pcre2_compile.c`, `src/pcre2_study.c` | `find_firstassertedcu`, `is_startline`, `set_start_bits`: where a search begins, which verbs make visible | `perl/run.blood` |
| `src/pcre2_match.c` | the verbs, `(*ACCEPT)`, `(*scs:...)`, and how a search goes on after a verb | `perl/run.blood`, `perl/match.blood` |
| `src/pcre2_extuni.c`, `src/pcre2_script_run.c` | what belongs to one `\X`, and what is of one script | `perl/more.blood` |
| `src/pcre2_ucd.c`, `src/pcre2_tables.c` | the kinds of characters for `\X`, and scripts with their extensions | `perl/tables.blood` |
| `src/pcre2_error.c` | the messages | the same |
| `src/pcre2_ucptables.c` | the names of properties | `perl/tables.blood` |
| the finished library | asked about every character with every property, and which ones differ in case only | `perl/tables.blood` |
| `testdata/testinput1`, `2`, `4` and `5` | their patterns were run through both programs. None is kept here | nothing |

**[bq](https://github.com/maria-rcks/bq)** (MIT, by the same owner): the matcher in `perl/run.blood` and `perl/match.blood` began from `engine/match.blood` and `engine/pattern.blood`, which follow Oniguruma's rules. The one stack for what is left to try comes from there.

**Blood 0.0.19 and 0.0.20** (MIT, by Anomaly), by both: the packages `bgrep` and `regex`, which grep uses as they are, and parts of the standard library. The second author also read bgrep's `search/literal.blood`, to find out why it was faster, and for the same reason parts of its `prefilter.blood` and of bfd's `par_walk.blood`. That bfd opens folders relative to their parent gave the idea to do so here. No code was taken over.

**[bproc](https://github.com/maria-rcks/bproc)** (MIT, by the same authors), by the second author: `build/start.c`. How `start.c` finds the original, and never one of our own tools, follows its `find` and `script_for_us`.

## Unclear

- `lib/folders.blood` sorts large folders by inode with the limits of gnulib's `fts.c`, and `lib/out.blood` quotes names like gnulib's `quote`. No command that opened those files was found. Take them as read.
- `grep/exact.blood`, `grep/pattern.blood`, `grep/lazy.blood` and `lib/glob.blood` follow how GNU grep and glibc behave, by running them. Up to version `293dd22` no sign was found that `dfasearch.c`, `dfa.c`, glibc's `regcomp.c` and `regexec.c` or its `fnmatch` were opened. But both authors are language models that know the design of these programs from training, and some of their ideas came from there: for one, that grep first tries its own automaton and asks glibc only about what passes. They were then checked against the programs.
- `grep/tables.blood` lists characters that glibc and Blood class differently. It was made by asking GNU grep about every character.

## Read for the tests

- GNU grep 3.11, `tests/`: part of `Makefile`, the scripts `repetition-overflow`, `skip-read` and `invalid-multibyte-infloop`, and two cases of `ere.tests`. The first two and the cases of `ere.tests` led to fixes in `grep/pattern.blood` and `grep/args.blood`.
- GNU findutils 4.10.0, `find/testsuite/`: `site.exp`, and the start of `config/unix.exp`.
- `src/system.h` of GNU grep 3.12: its license header.

- PCRE2 10.42, `testdata/`: its test patterns were run through both programs while `perl/` was written. None is kept here.

No test of another project is in this repository. `test/suites.sh` fetches the originals' suites.
