#!/usr/bin/env python3
"""locales.py FOLDER: ours, from FOLDER, and the originals under every mix of locale variables that a login may set:
languages with and without a catalogue, locales that aren't installed, odd spellings. Needs en_US.UTF-8 installed."""
import itertools, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

new = os.path.realpath(sys.argv[1]); real = {t: next(p for p in (f'/usr/bin/{t}.real', f'/usr/bin/{t}') if os.path.exists(p)) for t in ('grep', 'find')}
d = tempfile.mkdtemp(); os.chdir(d)
open('text', 'wb').write('é Ünï\nabc ABC\nⱡ ß 5\n'.encode() + b'\xff x\n')
for n in ('a', 'B', 'é', 'ⱡ', '5', 'x y'): open(n, 'w').close()
NAMES = ['', 'C', 'POSIX', 'C.UTF-8', 'C.utf8', 'en_US.UTF-8', 'en_US.utf8', 'en_US.Utf-8', 'en_US', 'en', 'de_DE.UTF-8', 'xx_YY.UTF-8', 'xx', 'UTF-8', 'en_US.UTF-8@x', 'POSIX.UTF-8', 'en_US.ISO-8859-1', '/tmp', '.UTF-8']
KINDS = ['LC_CTYPE', 'LC_MESSAGES', 'LC_COLLATE', 'LC_NUMERIC', 'LC_TIME', 'LC_MONETARY', 'LC_PAPER', 'LC_NAME', 'LC_ADDRESS', 'LC_TELEPHONE', 'LC_MEASUREMENT', 'LC_IDENTIFICATION', 'LC_ALL']
CALLS = [['grep', '-ao', '.', 'text'], ['grep', '-c', 'x', 'nofile', 'text'], ['grep', '-ao', '[a-z]', 'text'], ['grep', '-o', '[[:alpha:]]*', 'text'], ['grep', '-rlF', '[a-b]', '.', '--include=[a-z]'],
         ['find', 'nofile', '.', '-name', '?'], ['find', '.', '-name', '[a-z]'], ['find', '.', '-name', '[0-9]*'], ['find', '.', '-iname', 'É']]
envs = [dict(LANG=a, LANGUAGE=b) for a in NAMES for b in ('', 'en_US:en', 'de', 'de:en', 'en_GB:en')]
envs += [dict(LANG=a, **{k: b}) for a in ('', 'C.UTF-8', 'en_US.UTF-8', 'xx_YY.UTF-8') for k in KINDS for b in NAMES]
envs += [dict(LANG='C.UTF-8', LC_ALL=a, LC_CTYPE=b, LC_TIME=c) for a, b, c in itertools.product(('', 'C.UTF-8', 'en_US.UTF-8', 'xx'), ('', 'C', 'en_US.UTF-8'), ('', 'xx_YY.UTF-8', 'en_US.UTF-8'))]


def run(exe, call, env):
    p = subprocess.run(call, executable=exe, env={k: v for k, v in env.items() if v} | {'PATH': '/usr/bin:/bin'}, stdin=subprocess.DEVNULL, capture_output=True)
    return p.returncode, p.stdout, p.stderr


def one(job):
    env, call = job; a, b = run(real[call[0]], call, env), run(f'{new}/{call[0]}', call, env)
    return None if a == b else (env, call, a, b)


jobs = [(e, c) for e in envs for c in CALLS]
with ThreadPoolExecutor(8) as pool: bad = [x for x in pool.map(one, jobs) if x]
for x in bad[:12]: print(*x, sep='\n   ')
print(len(jobs), 'calls', len(bad), 'differ'); subprocess.run(['rm', '-r', d]); sys.exit(bool(bad))
