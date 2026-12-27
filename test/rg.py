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


def compare(*args, stdin=None, cwd="repo", unordered=False, env=None):
    global checks
    def run(tool):
        p = subprocess.run([tool, *args], cwd=root / cwd, env=env or clean,
                           stdin=subprocess.DEVNULL if stdin is None else None,
                           input=stdin, capture_output=True, timeout=5)
        # Directory order varies. Keep duplicates and line endings, and use
        # byte-for-byte comparisons for single inputs and sorted output.
        out = sorted(p.stdout.splitlines(keepends=True)) if unordered else p.stdout
        return p.returncode, out, bool(p.stderr)

    want = run(reference)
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
    compare("--files", "bin", "debug.log", ".env", "link")
    compare("--files", cwd="plain")
    compare("--files", cwd="empty")
    compare("needle", cwd="empty")
    compare("needle", ".", cwd="empty")
    compare("needle", unordered=True)
    compare("--no-heading", "-n", "needle", "src", unordered=True)
    compare("-n", "needle", "src/app.ts", "src/lib.ts")
    compare("-n", "needle", ".env", "debug.log", "link")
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
    compare("needle", "missing", "src/app.ts")
    compare("-q", "needle", "missing", "src/app.ts")
    compare("--files", "missing")
    compare("[", ".")
    compare(r"(?!a)b", "src/app.ts")
    compare("-F", "(?!a)b", stdin=b"(?!a)b\n")
    compare(r"[(?!]", stdin=b"?\n")
    compare("--files", "--sort", "path", "src", "keep.log")
    compare("--files", "-g", "*.{ts,rs}", unordered=True)
    compare("--files", "-g", "!.git", "--hidden", unordered=True)
    compare("-n", "--heading", "needle", "src/app.ts", "src/lib.ts")
    compare("-m0", "needle", ".")
    compare("-n", "--no-heading", "--sort", "path", "needle", ".")
    compare("-n", "-g", "*.xyz", "needle")
    compare("--files", "-g", "*.xyz")
    compare("-l", "-0", "--sort", "path", "needle")
    compare("-n", "needle", "src", "missing", unordered=True)
    compare("--unknown", "needle")
    compare("-g")
    compare()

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

    config = dict(clean, RIPGREP_CONFIG_PATH=str(root / "repo/.ignore"))
    reject("needle", env=config)
    compare("--no-config", "needle", "src/app.ts", env=config)
    for flags in [("--sortr", "path"), ("--stats",), ("-L",), ("-uuu",),
                  ("--iglob", "*.TS"), ("--no-require-git",), ("--null-data",),
                  ("-P",), ("-U",), ("--json",), ("-z",), ("--pre", "cat"),
                  ("-f", "src/app.ts"), ("-m1", "-C2"), ("--sort", "modified")]:
        reject(*flags, "needle", ".")

print(f"{checks} checks passed against {version.decode()}")
