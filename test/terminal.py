#!/usr/bin/env python3
"""terminal.py REAL OURS SEED SECONDS PROCESSES: random calls with input, output, both or neither on a pseudo-terminal.
For grep with colour, where --color=auto counts, for find with names that a terminal can't show. Compares every byte,
messages included, and the exit code. The name of OURS says which of the two it is."""
import multiprocessing, os, pty, random, shutil, subprocess, sys, tempfile, threading, time

COLORS = [None] * 6 + ['mt=01;32', 'ms=4:mc=5', 'sl=1', 'cx=2', 'sl=1:cx=2', 'sl=1:cx=2:rv', 'rv', 'ne', 'ne:sl=7', 'fn=:ln=33:se=', 'mt=', 'ms=:sl=1', 'mt=x:sl=1', 'zz=1:mt=1', 'sl', 'rv=1', 'ne=', ':', 'mt=1::ne', 'mt=1;', 'se=1:', '=1:sl=2', 'mt', 'fn=1;2;3:bn=4']
LINES = [b'foo bar foo', b'', b'none', b'xfoo', b'foo\r', b'bar\r', b'\r', b'Foo FOO', b'\xc3\xa9foo \xc3\xa9', b'a.b aab', b'\xff foo', b'foo\tx', b'\x1b[31mfoo', b'  foo  ', b'x' * 300 + b'foo']
PATTERNS = ['foo', 'foo', 'o', 'fo*', 'x*', '', '^', '$', '^foo', 'foo$', '.', 'é', 'bar\\|foo', 'a*b', '\\bfoo\\b', '[a-f]', 'nothing', 'o\\{2\\}', '.*', 'foo.*', '\\w*']


NAMES = [b'plain', b'a b', b'tab\tx', b'nl\nx', b"q's", b'dq"', b'back\\s', b'\x1b[31mred', b'\xc3\xa9', b'\xff bad', b'bell\x07', b'*', b'\xe2\x80\x8e lrm', b'\xc2\x85nel', b'-n', b'del\x7f', b'\xe2\x80\xa8ls', b'\xf4\x90\x80\x80',
         b'cut\xe2\x82', b'cut\xf0\x9f\x98', b'\xf8\x88\x80\x80\x80x', b'\xed\xa0\x80', b'\xf0\x9f\x98\x80', b'\xc0\x80', b'\xe2\x82x', b'\xef\xbf\xbf', b'\xee\x80\x80', b'\xe5\xad\x97', b'\xed\xa0', b'\xf4\x90', b'\xf5\x80', b'\xf8\x90\x80', b'\xfd', b'\xe0\x80', b'x\xc3', b'\xc1', b'\xe2\xe2\x82', b'\xfe', b'\xf0\x9f']
TESTS = [['-name', '*'], ['-name', 'a*'], ['-name', 'd/x'], ['-iname', 'A/'], ['-name', '/'], ['-path', './d/'], ['-ipath', '*/'], ['-type', 'f'], ['-type', 'd'], ['-true'], ['!', '-name', '*a*'], ['(', '-type', 'f', ')'], ['-maxdepth', '1'], ['-mindepth', '1'], ['-maxdepth', '2'], ['-size', '0']]
ACTIONS = [[], [], ['-print'], ['-print0'], ['-printf', '%p\\n'], ['-printf', '%f|%h|%P %y\\n'], ['-printf', '\\t%p'], ['-print', '-maxdepth', '1'], ['-quit'], ['-print', '-quit']]


def find_case(r, d):
    shutil.rmtree(f'{d}/f', ignore_errors=True); os.makedirs(f'{d}/f/d')
    for n in r.sample(NAMES, 6):
        p = os.fsencode(d) + r.choice([b'/f/', b'/f/d/']) + n
        if r.random() < .3: os.mkdir(p, r.choice([0o755, 0o755, 0])); continue
        open(p, 'w').close()
    out = []
    for _ in range(12):
        a = r.choice([['.'], ['.'], [], ['d'], ['.', 'nofile\n\x1b\x85'], ['d/', './'], ['/dev/null', 'd//'], ['../f/', '/'], ['/usr/']])
        for _ in range(r.choice([0, 1, 1, 2, 3])): a = a + (['-o'] if len(a) > 1 and a[-2].startswith('-') and r.random() < .2 else []) + r.choice(TESTS)
        out.append(a + (['-maxdepth', '0'] if any(x[:1] == '/' for x in a) else []) + r.choice(ACTIONS))
    return out


def run(exe, args, cwd, env, tty):
    """`tty`: '', 'in', 'out' or 'both'. What isn't a terminal is a pipe or /dev/null."""
    name = [os.path.basename(exe).split('.')[0]]
    master, slave = pty.openpty() if tty else (None, None)
    p = subprocess.Popen(name + args, executable=exe, cwd=cwd, env=env, stdin=slave if tty in ('in', 'both') else subprocess.DEVNULL, stdout=slave if tty in ('out', 'both') else subprocess.PIPE, stderr=slave if tty in ('out', 'both') else subprocess.PIPE)
    out = err = b''
    if tty in ('out', 'both'):
        # The end mark comes after all output, which the kernel may drop when the last user of a terminal leaves.
        mark = b'<end of output>'; threading.Thread(target=lambda: (p.wait(), os.write(slave, mark))).start()
        while not out.endswith(mark): out += os.read(master, 65536)
        out = out[:-len(mark)]
    else: out, err = p.communicate(timeout=10)
    if tty: os.close(master); os.close(slave)
    return p.returncode, out, err


def worker(job):
    real, ours, seed, seconds = job
    r, end, bad, n = random.Random(seed), time.time() + seconds, [], 0
    with tempfile.TemporaryDirectory() as d:
        while time.time() < end and len(bad) < 20 and os.path.basename(ours) == 'find':
            for args in find_case(r, d):
                env = {'LC_ALL': r.choice(['C.UTF-8', 'C.UTF-8', 'C', 'en_US.UTF-8']), 'PATH': '/usr/bin:/bin'}; tty = r.choice(['', 'in', 'out', 'both']); n += 1
                a, b = run(real, args, f'{d}/f', env, tty), run(ours, args, f'{d}/f', env, tty)
                if a != b and b'unsupported' not in b[1] + b[2]: bad.append((args, env, tty or 'pipe', a, b))
            subprocess.run(['chmod', '-R', 'u+rwX', f'{d}/f'])
        while time.time() < end and len(bad) < 20:
            os.makedirs(f'{d}/t/u', exist_ok=True)
            for f in ('a', 'b', 't/c', 't/u/d'):
                with open(f'{d}/{f}', 'wb') as o: o.write(b'\n'.join(r.choice(LINES) for _ in range(r.choice([0, 1, 5, 12, 400]))) + r.choice([b'\n', b'\n', b'']) + (b'\0\n' if r.random() < .06 else b''))
            for _ in range(30):
                args = [r.choice(['--color=always', '--color=always', '--color', '--colour=auto', '--color=never', '--color=yes'])]
                args += r.sample(['-n', '-H', '-h', '-v', '-i', '-o', '-c', '-l', '-L', '-x', '-Z', '-a', '-s', '-m1', '-m2', '-A1', '-B1', '-C2', '-F', '--line-buffered'], r.choice([0, 1, 1, 2, 3]))
                args += ['-e', r.choice(PATTERNS)] + (['-e', r.choice(PATTERNS)] if r.random() < .15 else [])
                args += r.choice([['a'], ['a', 'b'], ['a', 'nofile', 'b'], ['-r', '.'], ['-r', 't', 'a'], ['-r']])
                env = {'LC_ALL': r.choice(['C.UTF-8', 'C.UTF-8', 'C', 'en_US.UTF-8']), 'PATH': '/usr/bin:/bin', 'TERM': r.choice(['xterm', 'xterm', 'dumb'])}
                c = r.choice(COLORS)
                if c is not None: env['GREP_COLORS'] = c
                tty = r.choice(['', 'out']); n += 1
                a, b = run(real, args, d, env, tty), run(ours, args, d, env, tty)
                if a != b and b'unsupported' not in b[1] + b[2]: bad.append((args, env, tty or 'pipe', a, b))
    return n, bad


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, ours, seed * 100 + i, seconds) for i in range(procs)])
    bad = [b for _, x in got for b in x]
    for args, env, where, a, b in sorted(bad, key=lambda x: len(x[3][1]))[:12]:
        i = next((k for k, (x, y) in enumerate(zip(a[1], b[1])) if x != y), min(len(a[1]), len(b[1])))
        print(where, args, {k: v for k, v in env.items() if k != 'PATH'}, '\n   real', a[0], a[1][max(0, i - 40):i + 60], a[2][:120], '\n   ours', b[0], b[1][max(0, i - 40):i + 60], b[2][:120])
    print('calls', sum(n for n, _ in got), 'differ', len(bad)); sys.exit(bool(bad))
