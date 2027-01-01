"""Compare the native rg with an actual ripgrep, bypassing shell aliases."""

import os
from pathlib import Path
import subprocess
import tempfile

ours = Path(__file__).resolve().parents[1] / "dist/linux-x86_64/rg"
reference = os.environ.get("RIPGREP", "/usr/bin/rg")
version = subprocess.check_output([reference, "--version"]).splitlines()[0]
assert version.startswith(b"ripgrep "), version
checks = 0


def compare(*args, stdin=None, cwd="repo", unordered=False, env=None, exact_stderr=False, in_turn=False):
    global checks
    def run(tool, *first):
        p = subprocess.run([tool, *first, *args], cwd=root / cwd, env=env or clean,
                           stdin=subprocess.DEVNULL if stdin is None else None,
                           input=stdin, capture_output=True, timeout=5)
        # Directory order varies. Keep duplicates and line endings, and use
        # byte-for-byte comparisons for single inputs and sorted output.
        out = sorted(p.stdout.splitlines(keepends=True)) if unordered else p.stdout
        return p.returncode, out, p.stderr if exact_stderr else bool(p.stderr)

    # ripgrep goes through several places at once and prints in any order. With one thread it takes them in turn,
    # as ours always does.
    want = run(reference, *(["-j1"] if in_turn else []))
    got = run(ours)
    assert got == want, (args, cwd, want, got)
    checks += 1


def reject(*args, env=None):
    global checks
    p = subprocess.run([ours, *args], cwd=root / "repo", env=env or clean,
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
    assert p.returncode == 2 and not p.stdout and p.stderr, (args, p)
    checks += 1


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    clean = {"HOME": folder, "PATH": "", "LC_ALL": "C.UTF-8"}
    files = {
        "repo/.git/info/exclude": "private.txt\n",
        "repo/.gitignore": "build/\n*.log\n!keep.log\n",
        "repo/.ignore": "temp.txt\n",
        "repo/.rgignore": "generated.ts\n",
        "repo/src/.gitignore": "local.ts\n",
        "repo/src/app.ts": "export const needle = 1;\n// Needle\n\nneedle();\nlast",
        "repo/src/lib.ts": "a needle and needle\nNeedle\nneedless\n",
        "repo/src/some notes.md": "needle\n",
        "repo/src/nested/mod.rs": "fn needle() {}\n",
        "repo/src/local.ts": "needle\n",
        "repo/src/generated.ts": "needle\n",
        "repo/.env": "needle\n",
        "repo/.cache/a": "needle\n",
        "repo/build/bundle.js": "needle\n",
        "repo/temp.txt": "needle\n",
        "repo/private.txt": "needle\n",
        "repo/debug.log": "needle\n",
        "repo/keep.log": "needle\n",
        "repo/bin": "needle\0more\n",
        "repo/-n": "-n\n",
        "plain/.gitignore": "notes\n",
        "plain/notes": "needle\n",
    }
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode())
    (root / "repo/link").symlink_to("src/app.ts")
    (root / "empty").mkdir()

    for flags in [(), ("--hidden",), ("--no-ignore",), ("-uu",),
                  ("-g", "*.ts"), ("--glob=*.ts", "-g", "!lib.ts"),
                  ("-t", "rust"), ("-d", "1"), ("--no-ignore-vcs",)]:
        compare("--files", *flags, unordered=True)
        compare("-n", "--no-heading", "needle", ".", *flags, unordered=True)
    compare("--files", "src", "keep.log", unordered=True)
    compare("--files", "--sort", "path", "-0", ".")
    compare("--files", "-")
    compare("--files", "bin", "debug.log", ".env", "link", in_turn=True)
    compare("--files", cwd="plain")
    outside = "--no-require-git"
    require = "--require-git"
    # Outside a checkout, filtering the only file gives an empty list or
    # an explicit search with no matches. Naming that file bypasses ignores.
    compare("--files", outside, cwd="plain")
    compare(outside, "needle", ".", cwd="plain")
    compare(outside, "needle", cwd="plain")
    compare(outside, "needle", "notes", cwd="plain")
    compare("--files", outside, "notes", cwd="plain")

    # Extracted sources with ancestor, root and nested rules. The child
    # restores one file, and .ignore applies without a repository.
    package = root / "archive/pkg"
    for name in ["top.ts", "src/kept.ts", "src/from-parent.ts", "src/from-root.ts",
                 "src/local.ts", "src/restore.tmp", "src/deep/drop.tmp",
                 "src/deep/kept.ts", "src/drop.txt", "build/bundle.ts"]:
        path = package / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("needle\n")
    parent_rules = package.parent / ".gitignore"
    parent_rules.write_text("from-parent.ts\n")
    (package / ".gitignore").write_text("build/\n*.tmp\nfrom-root.ts\n")
    (package / "src/.gitignore").write_text("local.ts\n!restore.tmp\n")
    (package / ".ignore").write_text("drop.txt\n")
    for flags in [(), (require,), (outside,), (outside, require), (require, outside),
                  (outside, require, outside), (outside, "--no-ignore"),
                  ("--no-ignore", outside), (outside, "--no-ignore-vcs"),
                  (outside, "--no-ignore-parent"), (outside, "--hidden"),
                  (outside, "--no-ignore-dot"), (outside, "-g", "*.ts")]:
        compare("--files", "--sort", "path", *flags, cwd="archive/pkg")
        compare("-n", "--sort", "path", *flags, "needle", ".", cwd="archive/pkg")
    for flags in [(outside,), (outside, "--no-ignore-parent"), (outside, require)]:
        compare("--files", *flags, "src", cwd="archive/pkg", unordered=True)
        compare("-n", *flags, "needle", "src", cwd="archive/pkg", unordered=True)
        compare("--files", "--sort", "path", *flags, cwd="archive/pkg/src")
        compare(*flags, "needle", ".", cwd="archive/pkg/src", unordered=True)
        compare("--files", "--sort", "path", *flags, cwd="repo")
        compare(*flags, "needle", "src", cwd="repo", unordered=True)
    # Ripgrep 14 can miss a path relative to an ancestor when starting at
    # the package root. Follow ripgrep 16 at both depths.
    parent_rules.write_text("/pkg/src/from-parent.ts\n")
    compare("--files", "--sort", "path", outside, "src", cwd="archive/pkg")
    compare("-n", "--sort", "path", outside, "needle", "src", cwd="archive/pkg")
    kept = [b"src/deep/kept.ts", b"src/kept.ts", b"src/restore.tmp", b"top.ts"]
    for args, expected in [
        (["--files"], b"".join(path + b"\n" for path in kept)),
        (["-n", "needle", "."], b"".join(b"./" + path + b":1:needle\n" for path in kept)),
    ]:
        p = subprocess.run([ours, outside, "--sort", "path", *args], cwd=package,
                           env=clean, stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
        assert (p.returncode, p.stdout, p.stderr) == (0, expected, b""), (args, p)
        checks += 1

    compare("--files", cwd="empty")
    compare("needle", cwd="empty")
    compare("needle", ".", cwd="empty")
    compare("needle", unordered=True)
    compare("--no-heading", "-n", "needle", "src", unordered=True)
    compare("-n", "needle", "src/app.ts", "src/lib.ts", in_turn=True)
    compare("-n", "needle", ".env", "debug.log", "link", in_turn=True)
    compare("-n", "needle", "bin")
    compare("-a", "needle", "bin")
    compare("-n", "-e", "Needle", "-e", "^last$", "src/app.ts")
    compare("--", "-n", "-n")
    compare("-n", "needle", stdin=b"no\nneedle\n")
    compare("-Hn", "needle", "-", stdin=b"needle\n")
    for flags in [(), ("-in",), ("--smart-case",), ("-nw",), ("-v",),
                  ("-H", "--column"), ("-on",), ("-l",), ("-q",),
                  ("-c",), ("-m1",), ("-C1",), ("-A", "1", "-B1")]:
        compare(*flags, "needle", "src/lib.ts")
    compare("-nF", "needle()", "src/app.ts")
    compare("--no-heading", "--color=never", "-n", r"^(export|fn)\s", "src", unordered=True)
    compare("-I", "-i", "needle", "src", unordered=True)
    compare("-n", "absent", ".")
    compare("needle", "missing", "src/app.ts", exact_stderr=True)
    compare("-j1", "-q", "needle", "missing", "src/app.ts", exact_stderr=True)
    compare("--files", "missing", exact_stderr=True)
    for flags in ((), ("-j1",), ("-j4",), ("--sort", "path"), ("-P",), ("-c",)):
        for places in (("missing",), ("missing", "src/app.ts"), ("./missing", "missing two"), ("missing/", "src")): compare(*flags, "needle", *places, unordered=True, exact_stderr=True)
    compare("--files", "--sortr", "path", "./missing", "src/app.ts", "missing two", exact_stderr=True)
    compare("needle", "bgrep: missing", exact_stderr=True)
    compare("[", ".")
    compare(r"(?!a)b", "src/app.ts")
    compare("-F", "(?!a)b", stdin=b"(?!a)b\n")
    compare(r"[(?!]", stdin=b"?\n")
    compare("--files", "--sort", "path", "src", "keep.log")
    compare("--files", "-g", "*.{ts,rs}", unordered=True)
    compare("--files", "-g", "!.git", "--hidden", unordered=True)
    compare("-n", "--heading", "needle", "src/app.ts", "src/lib.ts", in_turn=True)
    compare("-m0", "needle", ".")
    compare("-n", "--no-heading", "--sort", "path", "needle", ".")
    compare("-n", "-g", "*.xyz", "needle")
    compare("--files", "-g", "*.xyz")
    compare("-l", "-0", "--sort", "path", "needle")
    compare("-n", "needle", "src", "missing", unordered=True)
    compare("--unknown", "needle")
    compare("-g")
    compare()

    # A leading # makes the glob a comment before syntax validation.
    # A literal operand, escaped # or # after ! still names a file.
    hashes = root / "hashes"
    (hashes / "src").mkdir(parents=True)
    for name in ["#app.ts", "src/#app.ts", "#ignored.ts", "other.ts", "notes.md"]:
        (hashes / name).write_text("#needle\n")
    (hashes / ".ignore").write_text("#app.ts\n\\#ignored.ts\n")
    hash_flags = [(), ("-g", "#app.ts"), ("-g#[",), ("-g=#app.ts",),
                  ("--glob=#ignored.ts",), ("--iglob", "#APP.TS"),
                  ("-g", "!#["), ("-g", r"\#["),
                  ("-g", r"\#app.ts"), ("-g", r"\#ignored.ts"),
                  ("-g", "!#app.ts"), ("-g", r"!\#app.ts"),
                  ("-g", "/#app.ts"), ("-g", "src/#app.ts"),
                  ("-g", "!*.ts", "-g", "#app.ts"), ("-g", "#app.ts", "-g", "!*.ts"),
                  ("-g", "!*.ts", "-g", r"\#app.ts"), ("-g", "*.md", "-g", "#app.ts")]
    if version.startswith(b"ripgrep 16."):
        # -G toggles ! before the comment check. Ripgrep 14 lacks this flag.
        hash_flags.extend([("-G#app.ts",), ("--glob-not=!#app.ts",), ("-G", "!#[")])
    for flags in hash_flags:
        compare("--files", "--sort", "path", *flags, ".", cwd="hashes", exact_stderr=True)
        compare("-n", "--sort", "path", *flags, "#needle", ".", cwd="hashes", exact_stderr=True)
    compare("--files", "#app.ts", "#ignored.ts", cwd="hashes", exact_stderr=True, in_turn=True)
    compare("-ng#comment", "--", "#needle", "#ignored.ts", cwd="hashes", exact_stderr=True)

    # Trailing spaces in a glob are stripped before matching overrides.
    # Reversing the two rules can re-include hidden and ignored files.
    padded = root / "padded"
    for name in ["app.ts", ".dot.ts", "ignored.ts", "docs.md", "name.ts ",
                 "out/a.ts", "src/out/b.ts", ".cache/hit.ts", "src/app.ts"]:
        path = padded / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"needle\nneedle \n-gvalue \n")
    (padded / ".ignore").write_text("ignored.ts\n")
    for flags in [("-g", "*.ts", "-g", "!*.ts "),
                  ("-g", "!*.ts", "-g", "*.ts  "),
                  ("--hidden", "-g*.ts ", "--glob=!ignored.ts "),
                  ("--no-ignore", "-g", "*.ts", "-g", "!out/ "),
                  ("-g", "*.ts", "-g", "!/out/ "),
                  ("-g", "*.ts", "--iglob", "!APP.ts "),
                  ("-g", "!*.ts", "-g", "{app,ignored}.ts "),
                  ("-g", "!*.ts", "-g", "name.ts\\ "),
                  ("-g", "!docs.md", "-g", "   "),
                  ("-g", "!docs.md", "-g   ")]:
        compare("--files", "--sort", "path", *flags, ".", cwd="padded")
        compare("-n", "--sort", "path", *flags, "needle", ".", cwd="padded")
    # A query or path that resembles a glob must retain its trailing space.
    compare("-ng*.ts ", "-e", "-gvalue ", "--sort", "path", ".", cwd="padded")
    compare("-g", "*.ts ", "--", "needle ", "name.ts ", cwd="padded")
    # Ripgrep 16 stops trimming at the first escaped space. 14 trims
    # through that space and diagnoses the leftover backslash.
    p = subprocess.run([ours, "--files", "-g", "name.ts\\  "], cwd=padded, env=clean,
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
    assert (p.returncode, p.stdout, p.stderr) == (0, b"name.ts \n", b""), p
    checks += 1

    # A slash anywhere in the glob anchors every brace alternative to cwd.
    # A stray basename match can even re-include a file that an ignore rule hid.
    (root / "repo/root.ts").write_text("needle\n")
    (root / "repo/src/.ignore").write_text("lib.ts\n!local.ts\n")
    mixed = "{*.ts,src/nested/*.rs}"
    for glob in (mixed, "!" + mixed, "{src/absent.ts,*.ts}"):
        compare("--files", "-g", glob, "src", unordered=True)
        compare("-n", "--no-heading", "-g", glob, "needle", "src", unordered=True)
    compare("--files", "-g", mixed, "--sort", "path")
    compare("--files", "-g", "!{nested,src/app.ts}/", "src", unordered=True)
    compare("--files", "-g", mixed, "-g", "src/app.ts", "./src", unordered=True)
    compare("-n", "-g", mixed, "needle", stdin=b"needle\n")
    compare("-n", "-g", mixed, "needle", "src", "missing", unordered=True)

    # The file holds one argument, "temp.txt", which rg prepends as the pattern.
    # Ours must read RIPGREP_CONFIG_PATH exactly as ripgrep does, the command
    # line must still override it, and --no-config must skip it.
    config = dict(clean, RIPGREP_CONFIG_PATH=str(root / "repo/.ignore"))
    compare("src/app.ts", env=config)
    compare("-e", "needle", "src/app.ts", env=config)
    compare("--no-config", "needle", "src/app.ts", env=config)
    for flags in [("--sortr", "modified"), ("--sortr", "accessed"), ("--sortr", "created"),
                  ("--sortr", "path", "--stats"), ("--stats",), ("-L",), ("-uuu",),
                  ("--glob-case-insensitive", "-g", "*.TS", "--stats"),
                  ("--no-require-git", "-L"), ("--null-data",),
                  ("-P", "--replace", "x"), ("-P", "--column"), ("-P", "--no-unicode"), ("-U",), ("--json",), ("-z",), ("--pre", "cat"),
                  ("-f", "src/app.ts", "--json"), ("--sort", "modified")]:
        reject(*flags, "needle", ".")

    # -P: the engine by itself is compared in fuzz.py, here it's how rg uses it.
    for pattern in [r"needle(?=\()", r"(?<=a )needle", r"\b(\w)\w*\1\b", r"n(?!eedle)", r"(?<w>e)\k<w>", r"needle\K;?", r"^$",
                    r"\p{Lu}\w+", "x*", "$", "(", r"(?<=a+)b", r"nothing\d"]:
        for flags in [(), ("-n",), ("-o",), ("-c",), ("-v",), ("-w",), ("-x",), ("-l",), ("--files-without-match",),
                      ("-n", "-C1"), ("-n", "-m1", "-A2"), ("-n", "--heading"), ("-q",), ("-I",)]:
            compare("-P", *flags, "--sort", "path", "-e", pattern, "src")
            compare("-P", *flags, "-e", pattern, stdin="a needle\n\nélan été\nlast needle;".encode())
    compare("-P", "-i", "-n", "NEEDLE(?=;)", "src/app.ts")
    # Empty matches beside each other, the last one at the end of the line.
    for pattern in (r"\b", r"\ba*", r"\b(a*)\1", "$", "(?<=y)", r"(a*b*)(?:\w*\W)*\1\b"):
        compare("-P", "-no", pattern, stdin=b"_\nx y\nzz\n\n- - a\nb _\n")
    compare("-P", "-e", r"needle(?=\()", "-e", r"(?<=a )needle", "--sort", "path", "src")

    # Forward sorting preserves operand order. Reverse sorting orders the
    # combined paths by component, including duplicates from overlapping roots.
    order = root / "order"
    for name in ["0", "A", "a-", "a.rs", "a/a.rs", "a/b/y.ts", "a/b/c.rs",
                 "a/b-", "a/new\nline", "a/z.rs", "a/skip.rs", "z/z.rs",
                 "z/a", "z/é.rs", "z/가.rs", "z/.hidden.rs", "x"]:
        path = order / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"hit one\nother\nhit two\n")
    (order / ".ignore").write_text("skip.rs\n")
    for flag in ["--sort", "--sortr"]:
        for paths in [(".",), ("a", "z"), ("z", "a"), ("a-", "a.rs", "a/b/c.rs", "a/a.rs"),
                      ("a", "a/b", "z", "a/a.rs"), ("z", "x", "a", "A"),
                      ("./z", "./A", "a", "x"), ("z/./a", "z//a", "z/a"),
                      (str(order / "a"), "x", "z"), ("a/b/../a.rs", "a/b/c.rs", "a/z.rs"),
                      ("a", "missing", "z"), ("a", "a/skip.rs", "z/.hidden.rs")]:
            compare("--files", flag, "path", *paths, cwd="order")
            compare("-n", "--no-heading", flag, "path", "hit", *paths, cwd="order")
        compare("--files", flag + "=path", cwd="order")
        compare("--files", "-0", flag, "path", "--hidden", "a", "z", cwd="order")
        compare("--files", flag, "path", "--path-separator", ":", "z", "a", cwd="order")
        compare("-l", "-0", flag, "path", "hit", "a", "z", cwd="order")
        compare("--files", flag, "path", "0", "-", "A", cwd="order")
        compare("-n", flag, "path", "hit", "0", "-", "A", cwd="order", stdin=b"hit\n")
        for flags in [("-g", "*.rs", "-g", "!a.rs"), ("--iglob", "A/B/*.RS"),
                      ("-t", "rust"), ("-g", "*.none"), ("-d", "1")]:
            compare("--files", flag, "path", *flags, "a", "z", cwd="order")
            compare("-n", flag, "path", *flags, "hit", "a", "z", cwd="order")
    compare("--files", "--sort", "path", "--sortr=path", "a", "z", cwd="order")
    compare("--files", "--sortr=path", "--sort=path", "a", "z", cwd="order")
    compare("-n", "--sortr", "path", "absent", "a", "z", cwd="order")
    compare("--files", "--sortr", "path", cwd="empty")

    # -f expands in place. Under -o the first alternative wins a tie.
    sources = root / "patterns"
    sources.mkdir()
    haystack = b"foobar\nfoo\nbar\n\nbaz\nFOO\n.+\n"
    for name, data in {
        "text": haystack, "short": b"foo\n", "long": b"foobar",
        "multi": b"^foo$\r\nbar\r\n^baz", "literal": b".+\nFOO",
        "empty": b"", "blank": b"\n", "mixed": b"foo\n\nbar\n",
        "cr": b"foo\r", "bom": b"\xef\xbb\xbffoo\n", "bad": b"foo\nbar\xff\n",
        "broken": b"foo\n[\n", "look": b"(?!a)b\n", "-e": b"foo\n",
    }.items():
        (sources / name).write_bytes(data)
    (sources / "dir").mkdir()
    (sources / "dir/item").write_bytes(haystack)
    for flags in [("-nf", "multi"), ("--file=multi",), ("-F", "--file", "literal"),
                  ("-S", "-f", "short"), ("-S", "-f", "literal"),
                  ("-f", "empty"), ("-v", "-f", "blank"), ("-f", "blank"),
                  ("-f", "mixed"), ("-f", "cr"), ("-f", "bom"),
                  ("-o", "-f", "short", "-e", "foobar"),
                  ("-o", "-e", "foobar", "-f", "short"),
                  ("-oflong", "-efoo"), ("-oefoo", "-flong"),
                  ("--file=long", "--regexp=foo", "-o"),
                  ("-of", "short", "-f", "long"), ("-of", "long", "-f", "short"),
                  ("-of", "empty", "-e", "foo", "-f", "long"),
                  ("-e", "bar", "-of", "long", "-e", "foo"),
                  ("-o", "-f", "-e", "-e", "foobar"),
                  ("-o", "-g", "-e", "-f", "short", "-e", "foobar"),
                  ("--glob", "-f", "-e", "foobar", "-of", "short"),
                  ("-f", "broken")]:
        compare(*flags, "text", cwd="patterns")
    compare("-f", "empty", "missing", cwd="patterns")
    compare("-f", "multi", "dir", cwd="patterns")
    compare("-f", "multi", cwd="patterns", stdin=haystack)
    compare("-f", "multi", "-", cwd="patterns", stdin=haystack)
    compare("--files", "-f", "missing", "text", cwd="patterns")
    compare("-f", "-", "--sort", "path", cwd="patterns", stdin=b"^baz$\n")
    for data in [b"foo\nbar", b"foo\r\n", b"\n", b"", b"FOO\n"]:
        compare("-n", "-f", "-", "text", cwd="patterns", stdin=data)
    compare("-o", "-f", "-", "-e", "foobar", "text", cwd="patterns", stdin=b"foo\n")
    compare("-of", "long", "-f", "-", "text", cwd="patterns", stdin=b"foo\n")
    for flags in [("-f",), ("--file",), ("-nf",), ("-f", "missing", "text"),
                  ("--no-messages", "-f", "missing", "text"), ("-f", "dir", "text"),
                  ("-f", "bad", "text"), ("-F", "-f", "bad", "text"),
                  ("-f", "-", "-f", "-", "text")]:
        compare(*flags, cwd="patterns", stdin=b"foo\n", exact_stderr=True)
    compare("-f", "-", "text", cwd="patterns", stdin=b"foo\n\xff\n", exact_stderr=True)
    # Ripgrep 16 inverts an empty set of patterns and updated the stdin
    # conflict message. Ripgrep 14 returns 1 and uses a shorter message.
    for args, want in [
        (["-v", "-f", "empty", "text"], (0, haystack, b"")),
        (["-f", "-", "-"], (2, b"", b"rg: error: attempted to read patterns or input file paths from stdin while also searching stdin\n")),
    ]:
        p = subprocess.run([ours, *args], cwd=sources, env=clean,
                           input=b"foo\n", capture_output=True, timeout=5)
        assert (p.returncode, p.stdout, p.stderr) == want, (args, p)
        checks += 1
    compare("-f", "-", "text", "-", cwd="patterns", stdin=b"foo\n")
    reject("-f", "../patterns/look", "src/app.ts")

    # Replacement changes only stdout. Exercise both the line and span
    # renderers with adjacent matches, an unterminated line and empty text.
    data = b"foo foo\nother\nfoofoo"
    for flags in [(), ("--only-matching",)]:
        for text in ["X", "", r"\1", "two words", "café"]:
            compare(*flags, "-r", text, "foo", stdin=data)
        for text in ["[$0]", "pre${0}post", "${0}1", "$0-.", "$0é", "$0$0",
                     "$$", "$$$$", "$$1", "$$$0", "$0$$${0}"]:
            compare(*flags, "-r", text, "foo", stdin=data)
        # Each expansion copies the actual bytes of that match, including
        # different lengths and case, regardless of groups in the pattern.
        compare(*flags, "-ni", "--replace=<$0>", "(fo+)", stdin=b"Fo FOO fooo\n")
        compare(*flags, "-F", "-r[$0]", "a.b", stdin=b"a.b axb a.b\n")
        compare(*flags, "-nH", "-r", "${0}!", "-f", "-", "text", cwd="patterns", stdin=b"foo\nbar\n")
        compare(*flags, "-r", "$0", "absent", stdin=data)
        compare(*flags, "--replace=X", "absent", stdin=data)
        compare(*flags, "-nHrX", "-i", "foo", "-", stdin=b"foo FOO\r\n")
        compare(*flags, "-F", "-r", "X", "a.b", stdin=b"a.b axb a.b\n")
        compare(*flags, "-rX", r"id=[0-9]+", stdin=b"id=1 id=232\n")
        compare(*flags, "-r", "X", "-e", "foo", "-e", "bar", stdin=haystack)
        compare(*flags, "-r", "X", "-f", "-", "text", cwd="patterns", stdin=b"foo\n")
        compare(*flags, "--replace", "X", "foo", "text", cwd="patterns")
        compare(*flags, "-n", "--no-heading", "--color=never", "--sort", "path",
                "-r", "X", "needle", "src")
        compare(*flags, "-n", "--heading", "-r", "X", "needle", "src/app.ts", "src/lib.ts", in_turn=True)
        compare(*flags, "-I", "-m1", "-r", "X", "needle", "src/app.ts", "src/lib.ts", in_turn=True)
    assert (sources / "text").read_bytes() == haystack

    # Quiet replacement prints no matches. An earlier error is still
    # reported, but the first match wins and stops later file opens.
    for text in ["X", "$0"]:
        for data in [b"foo foo\n", b"other\n", b""]:
            compare("-q", "-r", text, "foo", stdin=data, exact_stderr=True)
        compare("--replace=" + text, "--quiet", "foo", "-", stdin=b"foo\n", exact_stderr=True)
        compare("-qm0", "-r", text, "foo", stdin=b"foo\n", exact_stderr=True)
        for paths in [("src/app.ts",), ("missing",), ("missing", "src/app.ts"),
                      ("src/app.ts", "missing")]:
            compare("-j1", "-q", "-r", text, "needle", *paths)
    compare("-qrX", "absent", "src", exact_stderr=True)
    compare("-q", "-r", "$0", "--no-messages", "needle", "missing", exact_stderr=True)

    # A nonmatching line makes quiet inversion succeed, even after a
    # file error. Once found, it prevents opening any later files.
    quiet_invert = ("-qv", "-r", "X", "foo")
    for data in [b"", b"foo", b"foo\nfoo\n", b"other\n", b"foo\nlast"]:
        compare(*quiet_invert, stdin=data, exact_stderr=True)
    for paths in [("short", "empty"), ("short", "text"), ("missing", "short"),
                  ("missing", "text"), ("text", "missing"), ("missing", "short", "missing two"),
                  ("missing", "text", "missing two")]:
        compare("-j1", *quiet_invert, *paths, cwd="patterns", exact_stderr=True)
    # -s selects case-sensitive matching. Only --no-messages suppresses errors.
    for flag in ["-s", "--no-messages"]:
        compare("-j1", flag, *quiet_invert, "missing", "short", cwd="patterns", exact_stderr=True)
        compare("-j1", flag, *quiet_invert, "missing", "text", cwd="patterns", exact_stderr=True)
    for limit in ["-m0", "-m1"]:
        compare("--quiet", "--invert-match", limit, "-r", "[$0]", "-e", "foo",
                "short", "text", cwd="patterns", exact_stderr=True)
    compare("-qv", "-r", "X", "-e", "foo", "-f", "-", "text", cwd="patterns", stdin=b"bar\n")
    reject("-qv", "-r", "X", "-f", "../patterns/empty", "src/app.ts")

    # List each matching input once, regardless of how often it matched.
    # The replacement never changes path bytes or their terminator.
    for text in ["X", "[$0]"]:
        for end in [(), ("-0",)]:
            flags = ("-l", "-r", text, *end)
            compare(*flags, "foo", stdin=b"foo foo\nfoo\n", exact_stderr=True)
            compare(*flags, "foo", "-", stdin=b"other\n", exact_stderr=True)
            compare(*flags, "--sort", "path", "needle", "src/app.ts", "-", "src/lib.ts",
                    stdin=b"needle\n", exact_stderr=True)
            compare(*flags, "--sort", "path", "absent", "src", exact_stderr=True)
            compare(*flags, "-m0", "needle", "src/app.ts", "missing", exact_stderr=True)
    compare("--files-with-matches", "--replace=$0", "--null", "--sort", "path", "hit", "a", cwd="order")
    compare("-lrX", "--sort", "path", "needle", "missing", "src/app.ts")
    compare("-ql", "-r", "$0", "needle", "src/app.ts", exact_stderr=True)

    # Select inputs with no match. An empty pattern matches every line,
    # but an empty input has no lines, so it still qualifies.
    without = "--files-without-match"
    for text in ["X", "$0"]:
        flags = (without, "-r", text, "--sort", "path")
        for data in [b"foo foo\n", b"other\n", b""]:
            compare(*flags, "foo", stdin=data, exact_stderr=True)
        compare(*flags, "-0", "foo", "text", "cr", "blank", "empty", cwd="patterns")
        compare(*flags, "foo", "text", "short", cwd="patterns")
        compare(*flags, "--null", "-e", "", "blank", "empty", cwd="patterns")
        compare(*flags, "-m0", "absent", "src/app.ts", exact_stderr=True)
        compare(*flags, "absent", "missing", "src/app.ts")
    compare(without, "--replace=[$0]", "-0", "foo", "-", stdin=b"other\n")
    compare(without, "--replace=X", "--sort", "path", "export", "src")

    # Invert selection per line. Empty inputs and inputs containing only
    # hits have no selected lines, so --files-without-match lists them.
    for mode in ["-l", without]:
        flags = (mode, "-v", "-r", "[$0]")
        for data in [b"", b"foo\nfoo", b"foo\nother\nfoo\n", b"other\n"]:
            compare(*flags, "foo", stdin=data, exact_stderr=True)
        for limit in ["-m0", "-m1"]:
            compare(*flags, "-0", limit, "--sort", "path", "foo", "empty", "short", "text", "blank",
                    cwd="patterns", exact_stderr=True)
        compare(*flags, "-e", "", "blank", "empty", cwd="patterns", exact_stderr=True, in_turn=True)
        compare(*flags, "-f", "short", "short", "text", cwd="patterns", exact_stderr=True)
        compare(*flags, "-e", "foo", "-f", "-", "text", cwd="patterns", stdin=b"bar\n")
        reject(*flags, "-f", "../patterns/empty", "src/app.ts")
    compare("-vl", "-r", "X", "foo", "short", "text", cwd="patterns", exact_stderr=True)
    compare("-qvl", "-r", "X", "foo", stdin=b"foo\nother\n", exact_stderr=True)

    # -vc counts nonmatching lines, including a final unterminated line.
    # A printed zero still leaves the exit status at 1 when no line qualifies.
    inverted = ("-vc", "-e", "foo", "--replace", "X")
    for data in [b"", b"foo\nfoo", b"foo\nbar\nlast", b"other\nfoo\nfoo\n"]:
        compare(*inverted, stdin=data, exact_stderr=True)
        compare(*inverted, "--include-zero", stdin=data, exact_stderr=True)
    for limit in ["-m0", "-m1", "-m2"]:
        compare(*inverted, limit, "--null", "--include-zero", "--sort", "path",
                "empty", "short", "text", "literal", cwd="patterns", exact_stderr=True)
    compare("--invert-match", "--count", "-r", "[$0]", "foo", stdin=b"foo\nlast", exact_stderr=True)
    compare(*inverted, "-f", "-", "text", cwd="patterns", stdin=b"bar\n", exact_stderr=True)
    reject("-vc", "-r", "X", "-f", "../patterns/empty", "src/app.ts")

    # -c counts matching input lines. -co and --count-matches count
    # individual matches, regardless of the rendered replacement.
    for mode in ["-c", "-co", "--count-matches"]:
        for text in ["", "old old", "[$0]"]:
            flags = (mode, "-r", text, "old")
            compare(*flags, stdin=b"old old\nother\nold", exact_stderr=True)
            compare(*flags, "-", stdin=b"other\n", exact_stderr=True)
            compare("-m0", *flags, stdin=b"old\n", exact_stderr=True)
            compare("-m1", *flags, stdin=b"old old\nold\n", exact_stderr=True)
            compare(mode, "--replace=" + text, "needle", "src/app.ts", "src/lib.ts",
                    "--sort", "path", exact_stderr=True)
    # -m limits matching lines per input, even when a path occurs twice.
    compare("--count-matches", "-m1", "--null", "--sort", "path", "-r", "$0",
            "needle", "src/lib.ts", "src/app.ts", "src/lib.ts", exact_stderr=True)
    compare("--count-matches", "--include-zero", "-r", "X", "absent", "src/app.ts", exact_stderr=True)
    compare("--count-matches", "-H0", "-r", "$$", "old", "-", stdin=b"old old\n", exact_stderr=True)
    compare("--count", "--null", "--include-zero", "-r", "$0", "--sort", "path", "needle", "src")
    compare("-cq", "-r", "X", "needle", "src/app.ts", exact_stderr=True)
    compare("-c", "-r", "X", "-f", "-", "text", cwd="patterns", stdin=b"foo\nbar\n")

    # --trim affects rendered lines only. Match against the original
    # indentation and preserve whitespace in NUL-delimited paths.
    for mode in ["-l", without, "-c", "-co", "--count-matches"]:
        flags = (mode, "--trim", "-r", "  [$0]")
        compare(*flags, "-C2", "^  hit", stdin=b"  hit\n\thit\nhit\n", exact_stderr=True)
        compare(*flags, "-m1", "-B1", "hit", stdin=b"  hit hit\n\thit\n", exact_stderr=True)
        compare(*flags, "--null", "--sort", "path", "needle", "name.ts ", "-",
                cwd="padded", stdin=b"  other\n", exact_stderr=True)

    # A display limit cannot hide matches beyond the cutoff or shorten
    # names. Preview also has no effect on empty matches or empty inputs.
    preview = "--max-columns-preview"
    long_line = b"x" * 65535 + b"hit hit\nhit\n"
    for mode in ["-l", without, "-c", "-co", "--count-matches"]:
        flags = (mode, "-r", "[$0]")
        compare(*flags, "--max-columns", "2", "hit", stdin=long_line, exact_stderr=True)
        compare(*flags, "-M2", preview, "-0", "hit", "src/app.ts", "-", stdin=long_line, exact_stderr=True)
        compare(*flags, "-M1", preview, "-e", "", "text", "empty", cwd="patterns", exact_stderr=True)
        compare(*flags, preview, "hit", stdin=long_line, exact_stderr=True)

    # Position flags add no fields to replacement summaries, even when
    # the first match follows a multibyte character or a newline.
    for mode in ["-l", without, "-c", "-co", "--count-matches"]:
        flags = (mode, "-r", "[$0]")
        compare(*flags, "--byte-offset", "hit", stdin=b"first\n  hit hit\nhit\n", exact_stderr=True)
        compare(*flags, "--column", "hit", stdin="é\t hit hit\nhit\n".encode(), exact_stderr=True)
        compare(*flags, "-b", "--column", "--null", "--sort", "path", "export",
                "src/app.ts", "src/lib.ts", exact_stderr=True)

    # A match field separator never replaces the colon before a count,
    # changes a path terminator or produces output in quiet mode.
    field = "--field-match-separator"
    for mode in ["-l", without, "-c", "-co", "--count-matches", "-q"]:
        flags = (mode, "-r", "[$0]", "--sort", "path")
        for sep in ["|", ""]:
            compare(*flags, field, sep, "needle", "src/some notes.md", "keep.log", exact_stderr=True)
            compare(*flags, field + "=" + sep, "-0", "export", "src/app.ts", "src/some notes.md",
                    exact_stderr=True)
        compare(*flags, field + "=|", "absent", stdin=b"other\n", exact_stderr=True)
    compare("-q0", "-r", "X", "needle", "src/app.ts", exact_stderr=True)

    # --passthru prints nonmatches but only a match makes the search
    # succeed. rg terminates even an unterminated final output line.
    passthru = ("--passthru", "-r", "new", "old")
    for data in [b"", b"\n", b"unchanged\nlast", b"old", b"oldold\n",
                 b"before\nold old\n\nmid\nold\nafter", b"old\r\ntail\r\n",
                 b"x" * 65535 + b"old\nlast"]:
        compare(*passthru, stdin=data, exact_stderr=True)
    compare("-nH", *passthru, "-", stdin=b"before\nold old\nafter")
    compare("--replace=[$0]", "--passthru", "-i", "old", stdin=b"Old and OLD\nother\n")
    compare("--passthru", "-r", "", "old", stdin=b"before\nold\nold old\nend")
    for pattern in ["needle", "last", "absent"]:
        compare("--passthru", "-r", "new", pattern, "src/app.ts", exact_stderr=True)
    compare("--passthru", "-nrX", "needle", "src/app.ts", "src/lib.ts", in_turn=True)
    compare("--passthru", "--sort", "path", "-r", "new", "needle", "src")
    assert (root / "repo/src/app.ts").read_bytes() == files["repo/src/app.ts"].encode()

    # Zero skips the search, including opening named inputs. Pattern
    # sources still have to be valid. The last -m sets the limit.
    for data in [b"", b"no\n", b"old old\nno\nold\n"]:
        compare("-m0", *passthru, stdin=data, exact_stderr=True)
    compare("--passthru", "-m", "0", "-r", "X", "needle", "src/app.ts", "src/lib.ts")
    compare("-m1", "--max-count=0", *passthru, "missing", exact_stderr=True)
    compare("--passthru", "-m0", "-r", "X", "-f", "missing", "src", exact_stderr=True)

    # Keep stdin open. Unsupported requests must fail before -f can read it.
    reader, writer = os.pipe()
    try:
        os.write(writer, b"needle\n")
        for flags in [("-r", "$1"), ("-r", "$name"), ("--replace=${name}",),
                      ("-r", "$0x"), ("-r", "$0_"), ("-r", "$01"), ("-r", "$00"),
                      ("-r", "${1}"), ("-r", "${0"), ("-r", "$"), ("-r", "$0$$$2"),
                      ("-r", "${0}$name"), ("-r", "x\ny"), ("-r", "x\r"),
                      ("-v",), ("--files",), (without, "-q"), (without, "-r", "$1"),
                      (without, "-0", "--replace=$name"),
                      ("--count-matches", "-r", "$1"), ("--count-matches", "-r", "$name"),
                      ("-c", "-r", "$1"), ("-co", "-r", "$name"), ("-c", "-B2", "-r", "$name"),
                      ("-c", "-C1", "-m1"), ("-co", "-A1", "-m2"), ("--count-matches", "-m1", "-C2"),
                      ("-l", "-r", "$1"), ("-l0", "-r", "$name"), ("-l", "-A1", "-r", "$1"),
                      ("-vl",), ("-v", without), ("-vc",), ("-v", without, "-q", "-e", "foo"),
                      ("-vco", "-e", "foo"), ("-v", "--count-matches", "-e", "foo"),
                      ("-vc", "-e", "foo", "-r", "$1"), ("-vc", "-e", "foo", "-m1", "-C2"),
                      ("-vl", "-e", "foo", "-r", "$1"), ("-v", without, "-e", "foo", "-r", "$name"),
                      ("-q", "-r", "$1"), ("-q", "-v"), ("-q", "-C1"), ("-q", "--color=always"),
                      ("-qv", "-e", "foo", "-r", "$1"), ("-qvo", "-e", "foo"),
                      ("-qv", "-e", "foo", "--passthru"), ("-qv", "-e", "foo", "-C1"),
                      ("-qv", "-e", "foo", "--count-matches"),
                      ("--json",), ("-U",), ("-C1",), ("--passthru", "-C1"),
                      ("--passthru", "-o"), ("-m1", "--passthru"), ("--passthru", "-r", "$1"),
                      ("--passthru", "-m0", "--max-count=2"), ("--passthru", "-m0", "-o"),
                      ("--passthru", "--field-context-separator=|"),
                      ("--column",), ("-b",), ("--vimgrep",), ("--trim",),
                      ("--column", "-o"), ("--byte-offset", "-q"), ("-l", "--column", "-r", "$1"),
                      ("-c", "-b", "-r", "$name"), ("-co", "--column", "-m1", "-C2"),
                      (without, "-q", "-b"), ("-l", "--vimgrep"),
                      ("--trim", "-o"), ("--trim", without, "-q"), ("--trim", "-c", "-m1", "-C2"),
                      ("--trim", "-l", "-r", "$1"), ("--trim", "-co", "-r", "$name"),
                      ("--color=always",), ("-0",), ("--crlf",), ("-M2",),
                      (preview,), ("-o", "-M2", preview), ("-l", "-M2", "-r", "$1"),
                      ("-c", preview, "-r", "$name"), ("-co", "-M2", "-m1", "-C2"),
                      (without, "-q", "-M2", preview),
                      ("--path-separator=!",), ("--field-match-separator=|",),
                      ("-o", field, ""), ("--passthru", field, "|"), ("-l", field, "", "-r", "$1"),
                      ("-c", field, "|", "-r", "$name"), ("-q0", field, "|", "-r", "$0x"),
                      (without, "-q", field, "|"), ("-co", "-m1", "-C2", field, "")]:
            p = subprocess.run([ours, "-r", "X", *flags, "-f", "-", "src"], cwd=root / "repo",
                               stdin=reader, env=clean, capture_output=True, timeout=5)
            assert p.returncode == 2 and not p.stdout and b"unsupported" in p.stderr, (flags, p)
            checks += 1
        os.set_blocking(reader, False)
        assert os.read(reader, 7) == b"needle\n"
    finally:
        os.close(reader)
        os.close(writer)

    compare("-m1", "-C2", "--sort", "path", "needle", ".")
    # Each file gets its own limit. A match in the trailing window keeps
    # its match marker without extending the window another time.
    adjacent = b"start\nhit\nhit hit\ntail\noutside\nhit\n"
    spaced = b"head\nhit\none\ntwo\nthree\nfour\nhit\nlast"
    context = root / "repo/context"
    context.mkdir()
    (context / "a").write_bytes(adjacent)
    (context / "b").write_bytes(spaced)

    # Replacement summaries print no context. For counts, a positive
    # limit is portable only when there is no trailing context.
    for mode in ["-l", without, "-c", "-co", "--count-matches"]:
        compare(mode, "--replace", "X", "-C", "2", "hit", "context/a", "src/app.ts", exact_stderr=True)
        for flags in [("-A1",), ("-m1", "-B2"), ("-m1", "-C2", "-A0"), ("-m0", "-C2")]:
            compare(mode, "-r", "[$0]", *flags, "hit", stdin=adjacent, exact_stderr=True)
    for mode in ["-l", without]:
        compare(mode, "-r", "X", "-m1", "-C2", "-0", "hit", "context/a", "src/app.ts", exact_stderr=True)

    for flags in [("-m1", "-A2"), ("-B1", "-m", "1"), ("-m1", "-C2"),
                  ("--max-count=1", "--context", "2"), ("-m1", "-C2", "-A0"),
                  ("-m2", "-B1", "-A1"), ("-m1", "-C2", "-o")]:
        compare("-n", *flags, "hit", "context/a")
        compare("-n", *flags, "hit", stdin=adjacent)
    compare("-n", "-m2", "-C1", "hit", "context/b")
    compare("-n", "-m1", "-C2", "hit", "context/a", "context/b", in_turn=True)
    compare("-n", "-m1", "-C2", "--sort", "path", "^hit", "context")
    compare("-n", "-m1", "-A2", "hit", "-", stdin=b"hit\nlast")
    compare("-n", "-m1", "-A2", "hit", stdin=b"x" * 65531 + b"\nhit\nhit\ntail\noutside\n")
    compare("-c", "-m1", "-B2", "hit", "context/a", "context/b", in_turn=True)
    compare("-c", "-m1", "-C2", "hit", "context/b")
    compare("-q", "-m1", "-C2", "hit", "context/a")
    compare("-m0", "-C2", "hit", "context/a")
    compare("-m1", "-C2", "absent", "context/a")
    compare("-m1", "-C2", "hit", "missing", "context/a")
    reject("--json", "-m1", "-C2", "hit", "context/a")
    reject("-m", "bad", "-A2", "hit", "context/a")

    # ripgrep 16 counts matches in trailing context. 14 stops counting at -m.
    for flag, expected in [("-c", b"2\n"), ("--count-matches", b"3\n")]:
        args = [flag, "-m1", "-C2", "hit"]
        p = subprocess.run([ours, *args], cwd=root / "repo", env=clean,
                           input=adjacent, capture_output=True, timeout=5)
        assert (p.returncode, p.stdout, p.stderr) == (0, expected, b""), (args, p)
        checks += 1

    # --iglob folds ASCII in paths, independently of the query. It overrides
    # -g even when given first. Within each group the last matching rule wins.
    case = root / "repo/Case"
    for name in ["App.TS", "app.ts", "lib/Mix.Ts", "lib/skip.TS", "lib/keep.Js",
                 "Été.ts", "été.TS", ".dot.ts", ".cache/Hidden.TS", "out/built.TS"]:
        path = case / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"Needle\nneedle\n")
    (case / ".ignore").write_text("out/\nlib/skip.TS\n")
    for flags in [("--iglob", "*.TS"), ("--iglob=case/LIB/*.ts",),
                  ("--iglob", "*/lib/**"), ("--hidden", "--iglob", "*.ts"),
                  ("--no-ignore", "--iglob", "*.ts"), ("--iglob", "!*.TS"),
                  ("--iglob", "*.ts", "--iglob", "!**/SKIP.ts"),
                  ("--iglob", "!**/SKIP.ts", "--iglob", "*.ts"),
                  ("--iglob", "*.TS", "-g", "!*.ts"),
                  ("-g", "!*.ts", "--iglob", "*.TS"),
                  ("--iglob", "!*.ts", "-g", "*.ts"),
                  ("-g", "*.ts", "--iglob", "!*.ts"),
                  ("--iglob", "{*.ts,case/lib/*.JS}"),
                  ("--iglob", "!{*.ts,CASE/LIB/*.js}"),
                  ("--iglob", "/CASE/{app,lib/mix}.ts"),
                  ("--iglob", "été.ts"), ("--iglob", "Été.ts")]:
        compare("--files", "--sort", "path", *flags, "Case")
        compare("-n", "--sort", "path", *flags, "Needle", "Case")
    compare("-in", "--iglob", "APP.ts", "--sort", "path", "Needle", "Case")
    compare("--files", "--iglob", "*.ts", "Case/lib/keep.Js")
    compare("--files", "--iglob", "CASE/LIB/*.ts", "./Case/lib", unordered=True)
    compare("--iglob", "*.TS", "needle", ".", unordered=True)
    compare("--iglob", "[", "needle", "Case")
    compare("--iglob")

    # The final switch controls every -g, even earlier ones. --iglob still
    # wins over -g in either mode and never changes the query's case.
    fold = "--glob-case-insensitive"
    exact = "--no-glob-case-insensitive"
    for flags in [(fold,), (fold, "-g", "*.ts"), ("--glob=*.TS", fold),
                  ("-g", "*.ts", fold, "-g", "!*.TS"),
                  ("-g", "!*.TS", fold, "-g", "*.ts"),
                  (fold, "-g", "*.ts", exact, "-g", "!*.TS"),
                  (exact, "-g", "*.ts", fold, "-g", "!**/SKIP.ts"),
                  (fold, "-g", "*.ts", exact, "-g", "!*.TS", fold),
                  ("--iglob", "!*.ts", fold, "-g", "*.ts"),
                  (fold, "--iglob=*.ts", "-g", "!*.TS"),
                  ("-g", "!*.ts", "--iglob", "*.TS", fold),
                  (fold, "--iglob", "*.ts", "-g", "!*.ts", exact),
                  ("--iglob", "!*.ts", "-g", "*.TS", fold, "--iglob", "mix.ts"),
                  (fold, "-g", "{*.ts,case/LIB/*.js}"),
                  (fold, "-g", "!{*.ts,case/LIB/*.js}"),
                  (fold, "-g", "été.ts"), (fold, "-g", "Été.ts"),
                  ("--hidden", fold, "-g", "*.TS"),
                  ("--no-ignore", "-g", "*.ts", fold),
                  (fold, "-g", "!*.JS"), (fold, "-g", "[")]:
        compare("--files", "--sort", "path", *flags, "Case")
        compare("-n", "--sort", "path", *flags, "Needle", "Case")
    compare("-in", fold, "-g", "APP.ts", "--sort", "path", "Needle", "Case")
    compare("-n", fold, "--iglob", "*.TS", "-g", "!*.ts", "Needle", "Case", unordered=True)
    compare("--files", "-g", "*.ts", fold, "Case/lib/keep.Js")
    # Keep literal switch names in values and after the option terminator.
    (case / fold).write_text(fold + "\n")
    compare("--files", fold, "-g", fold, "-g", "!*.ts", "Case")
    compare(fold, "--iglob", "*", "-g", "!*.ts", "-e", fold, "Case")
    compare(fold, "--iglob", "*", "-g", "!*.ts", "--", fold, "Case")

    # Keep the writer open so an accidental stdin read blocks and times out.
    def type_list(tool, *args):
        global checks
        reader, writer = os.pipe()
        try:
            p = subprocess.run([tool, *args], cwd=root / "repo", env=clean,
                               stdin=reader, capture_output=True, timeout=5)
        finally:
            os.close(reader)
            os.close(writer)
        assert p.returncode == 0 and not p.stderr, (args, p.stderr)
        rows = dict(row.split(b": ", 1) for row in p.stdout.splitlines())
        assert p.stdout == b"".join(k + b": " + rows[k] + b"\n" for k in sorted(rows))
        checks += 1
        return rows

    listing = "--type-list"
    native = type_list(ours, listing)
    upstream = type_list(reference, listing)
    assert native[b"blood"] == b"*.blood" and native[b"rust"] == b"*.rs"
    if version.startswith(b"ripgrep 16.0.0"):
        assert upstream.items() <= native.items()
    for tool, base in [(ours, native), (reference, upstream)]:
        assert type_list(tool, "--files", listing, "-f", "-", "missing") == base
        assert type_list(tool, listing, "-q", "-f", "missing", "-e", "[") == base
        assert type_list(tool, "-cl", listing, "-f", "-", "missing") == base
        assert type_list(tool, listing, "-c", "--files", listing, "-f", "missing") == base
        clear = ["--type-clear=" + name.decode() for name in base]
        p = subprocess.run([tool, listing, *clear], cwd=root / "repo", env=clean,
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
        assert (p.returncode, p.stdout, p.stderr) == (1, b"", b""), p
        checks += 1

    # Include copies globs at that point. Clearing and rebuilding rust later
    # changes only rust. The selected type does not narrow the listing.
    custom = ("--type-add", "sample:*.z", "--type-clear=sample",
              "--type-add", "sample:include:rust", "--type-clear", "rust",
              "--type-add=rust:*.ts", "--type-add", "sample:*.a",
              "--type-add", "sample:*.a", "-t", "sample")
    for tool, base in [(ours, native), (reference, upstream)]:
        assert type_list(tool, *custom[:2], listing, *custom[2:]) == {
            **base, b"sample": b"*.a, *.a, *.rs", b"rust": b"*.ts"}
    compare("--files", *custom, "src")
    compare(listing, "--files", "-t", "rust", "src")
    compare("-e", listing, stdin=b"--type-list\n")
    compare("--", listing, stdin=b"--type-list\n")
    compare(listing, "-t", "unknown", exact_stderr=True)
    compare("--type-clear", "rust", listing, "-T", "rust")
    compare(listing, "--type-add", "broken")
    compare("--type-add", "sample:include:unknown", listing)
    # --type-list wins even with RIPGREP_CONFIG_PATH set: ours reads the file
    # (no longer refusing) and still prints the list. The list tracks a newer
    # ripgrep than the reference here, so check the outcome, not the bytes.
    p = subprocess.run([ours, listing], cwd=root / "repo", env=config,
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
    assert p.returncode == 0 and p.stdout and not p.stderr, p
    checks += 1
    reject(listing, "--stats")

    # The final mode determines whether the first operand is a pattern or a
    # path. Search modes require a pattern even when stdin has data.
    for mode in ["-l", "-c", "-lc", "-cl", "--files-with-matches",
                 "--files-without-match", "--count", "--count-matches"]:
        compare(listing, mode, "--sort", "path", "needle", "src")
        compare("--files", listing, mode, stdin=b"needle\n")
    compare(listing, "-l", "absent", "src")
    compare(listing, "-l", "--files", "-f", "missing", "--sort", "path", "src")
    compare(listing, "--files", "-c", "-e", "needle", "src/app.ts")
    compare("--files", listing, "-l", "-f", "-", "src/app.ts", stdin=b"needle\n")
    compare(listing, "-c", "needle", stdin=b"needle\nother\nneedle\n")
    compare(listing, "-l", "-e", "--files", stdin=b"--files\n")
    compare(listing, "-c", "--", listing, stdin=b"--type-list\n")
    compare(listing, "-c", "-t", "unknown", "needle", "src", exact_stderr=True)
    compare(listing, "-c", "--type-add", "broken", "needle", "src")
    compare(listing, "-l", "-f", "missing", "src", exact_stderr=True)
    compare(listing, "-l", "-e")
    compare(listing, "-c", "[", "src")
    reject(listing, "--json", "needle", "src")

print(f"{checks} checks passed against {version.decode()}")
