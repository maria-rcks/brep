#!/usr/bin/env python3
"""large.py REAL OURS SEED SECONDS PROCESSES [LEAST MOST]: grep on random large files, LEAST to MOST bytes.

Large files are searched in parts on several threads. What could go wrong lies at the borders: lines
that cross them, very long lines, line numbers, zero bytes that turn the rest into a binary file, and
lines that aren't text.

How much GNU grep prints before it calls a file binary depends on its buffer, and differs between its
versions, when the first zero byte comes after 96 KiB. So compare with it under NOZERO=1, and with zero
bytes only against a build that searches files whole.
"""
import multiprocessing, os, random, shutil, subprocess, sys, time

WORDS = [b'foo', b'bar', b'foo_1', b'return', b'x', b'Foo', b'needle', b'\xc3\xa9', b'12', b'a.b', b'{', b'']

NOZERO = bool(os.environ.get('NOZERO'))


def text(r, size):
    out = []; n = 0; kind = r.random(); rare = r.random() < .5
    while n < size:
        k = r.random()
        if k < .002: l = r.choice(WORDS[:4]) * r.randrange(1, 60000 if kind < .3 else 300)
        elif k < .3: l = b''
        else: l = b' '.join(r.choice(WORDS[3:] if rare and r.random() < .999 else WORDS) for _ in range(r.randrange(1, 12)))
        # Many lines at once, or a test would spend its time here.
        l = (l + b'\n') * (r.choice([1, 1, 3, 40]) if len(l) < 200 else 1)
        out.append(l); n += len(l)
    b = bytearray(b''.join(out))
    for _ in range(r.choice([0, 0, 0, 1, 1, 3])):
        # Often right at a multiple of 96 KiB, where parts begin.
        at = min(len(b) - 1, max(0, r.randrange(1, len(b) // 98304 + 2) * 98304 + r.randrange(-3, 4))) if r.random() < .5 else r.randrange(len(b))
        b[at:at + 1] = r.choice([b'\xff', b'\n', b'foo\xc3'] + ([] if NOZERO else [b'\0', b'\0', b'\0\0\0']))
    if r.random() < .3: b = b.rstrip(b'\n')
    return bytes(b)


def run(exe, args, cwd):
    p = subprocess.run(['grep'] + args, executable=exe, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, env={'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin'}, timeout=60)
    return p.stdout, p.stderr, p.returncode


def worker(job):
    real, ours, seed, seconds, least, most = job
    r = random.Random(seed); d = f'/tmp/lg-{os.getpid()}'; os.makedirs(d + '/t/sub', exist_ok=True); end = time.time() + seconds; n = 0; bad = []
    while time.time() < end and len(bad) < 5:
        for f in ('a', 'b', 't/c', 't/sub/d', 't/sub/e', 't/f'):
            small = f in ('t/sub/e', 't/f') and r.random() < .7
            open(f'{d}/{f}', 'wb').write(text(r, 500 if small else r.randrange(least, most)))
        for _ in range(12):
            a = r.sample(['-n', '-n', '-c', '-v', '-o', '-i', '-a', '-I', '-h', '-H', '-x', '-Z', '-s'], r.choice([0, 1, 1, 2, 3]))
            a += r.choice([['foo'], ['needle'], ['-E', 'foo|needle'], ['-E', '[0-9]+'], ['-F', 'return'], ['-E', 'f.*r$'], ['-E', '^$'], ['zip'], ['-E', 'é|a\\.b'], ['-E', '\\bfoo\\b'], ['-P', 'foo(?= )'], ['-P', '(?<!\\w)needle|(\\d)\\K\\d'], ['']])
            a += r.choice([['a'], ['b'], ['a', 'b'], ['a', 'nope', 'b'], ['-r', 't'], ['-r', 't', 'a'], ['-r', '.']])
            g, o = run(real, a, d), run(ours, a, d); n += 1
            if g != o:
                for f in ('a', 'b', 't/c', 't/sub/d', 't/f'): shutil.copy(f'{d}/{f}', f'/tmp/lg-bad-{seed}-{f.replace("/", "_")}')
                bad.append((a, [os.path.getsize(f'{d}/{f}') for f in ('a', 'b', 't/c', 't/sub/d')], g, o)); break
    shutil.rmtree(d); return n, bad


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    least, most = (int(x) for x in sys.argv[6:8]) if len(sys.argv) > 7 else (2000000, 9000000)
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, ours, seed * 1000 + i, seconds, least, most) for i in range(procs)])
    bad = [b for g in got for b in g[1]]
    print('calls', sum(g[0] for g in got), 'differ', len(bad))
    for a, sizes, g, o in bad[:8]:
        x, y = g[0].split(b'\n'), o[0].split(b'\n'); i = next((i for i in range(min(len(x), len(y))) if x[i] != y[i]), min(len(x), len(y)))
        print(a, sizes, 'exit', g[2], o[2], 'lines', len(x), len(y), 'first at', i, [l[:60] for l in x[i:i + 2]], [l[:60] for l in y[i:i + 2]], g[1][:120], o[1][:120])
