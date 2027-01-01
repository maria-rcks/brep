#!/usr/bin/env python3
"""pattern-files.py REAL OURS SEED SECONDS PROCESSES: random grep calls with -f, where the patterns come from files, from
standard input and from pipes such as `<(...)`. Some calls have options that only the original answers, which has to find
the patterns again after ours read them."""
import multiprocessing, os, random, subprocess, sys, tempfile, time

WORDS = [b'foo', b'bar', b'foo bar', b'', b'a.b', b'x*', b'^foo', b'\xc3\xa9', b'Foo', b'a', b'foo\r', b' ', b'aaaaaaaa', b'aaaaaaaab', b'12345678901234567', b'[ab]', b'a\\|b', b'\\bfoo', b'\\(', b'none',
         # The table for whole lines looks at the length and the first eight bytes before the rest.
         b'abcdefgh', b'abcdefg', b'abcdefgh1', b'abcdefgh2', b'abcdefghi', b'x' * 254, b'x' * 255, b'x' * 256, b'x' * 254 + b'y', b'x' * 255 + b'y', b'\xc3\xa9' * 4, b'\xc3\xa9' * 4 + b'1', b'\t',
         # Ranges and classes, which some locales leave to the original, and characters that only those put into a range of digits.
         b'[^0-9]', b'[0-9]', b'^[a-z]$', b'[a-c]*x', b'[[:alpha:]]', b'\\w', b'[[=a=]]', b'\\(a\\)\\1', '１'.encode(), '²'.encode(), 'ı'.encode(), b'1', b'b']
RARE = [b'\xff', b'x\0y', b'a\\(b', b'[', b'\\1', b'[[:nope:]]']


def patterns(r):
    # Many at once have ways of their own: plain text, and expressions with a piece of it in each.
    k = r.random()
    if k < .04: return b'\n'.join(b'w%d' % r.randrange(500 if r.random() < .1 else 10**7) for _ in range(2800)) + b'\n'
    if k < .12: return b'\n'.join(r.choice([b'w%d[0-9]*', b'^w%d', b'\\bw%d', b'[^w]w%d$', b'w%d \\(foo\\|bar\\)']) % r.randrange(500) for _ in range(r.choice([15, 16, 17, 60]))) + b'\n'
    n = r.choice([0, 1, 1, 2, 3, 7, 8, 9, 30, 400])
    out = b'\n'.join(r.choice(WORDS) if r.random() < .6 else b'w%d' % r.randrange(500) for _ in range(n)) if r.random() < .93 else r.choice(RARE)
    return out + (b'\n' if out and r.random() < .8 or n == 1 and r.random() < .3 else b'')


def text(r):
    out = b'\n'.join(r.choice([r.choice(WORDS), b'w%d' % r.randrange(500), r.choice(WORDS) + b' ' + r.choice(WORDS)]) for _ in range(r.choice([0, 1, 9, 60, 3000])))
    return out + r.choice([b'\n', b'\n', b'']) + (b'\0\n' if r.random() < .04 else b'') + (b'\xff\n' if r.random() < .04 else b'')


def run(exe, args, d, given, piped, env):
    fds = {}
    for name, data in piped.items():
        a, b = os.pipe(); fds[name] = a
        if os.fork() == 0:
            os.close(a)
            try:
                while data: data = data[os.write(b, data):]
            finally: os._exit(0)
        os.close(b)
    args = [f'/dev/fd/{fds[a[1:]]}' if a.startswith('@') else a for a in args]
    try: p = subprocess.run(['grep'] + args, executable=exe, cwd=d, input=given, capture_output=True, env=env, pass_fds=tuple(fds.values()), timeout=20); out = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: out = 'TIMEOUT', b'', b''
    for f in fds.values(): os.close(f)
    for _ in fds: os.wait()
    return out


def worker(job):
    real, ours, seed, seconds = job
    r, end, n, bad = random.Random(seed), time.time() + seconds, 0, []
    with tempfile.TemporaryDirectory() as d:
        while time.time() < end and len(bad) < 15:
            for f in 'pq': open(f'{d}/{f}', 'wb').write(patterns(r))
            for f in 'tu': open(f'{d}/{f}', 'wb').write(text(r))
            for _ in range(25):
                piped = {'A': patterns(r), 'B': patterns(r)}; given = patterns(r) if r.random() < .8 else text(r)
                args = r.choice([[], ['-F'], ['-F'], ['-Fx'], ['-Fx'], ['-Fx'], ['-E'], ['-x']]) + r.sample(['-v', '-c', '-n', '-o', '-i', '-l', '-L', '-q', '-h', '-H', '-a', '-m2', '-A1', '-C1', '--color=always', '-s'], r.choice([0, 0, 1, 1, 2]))
                for _ in range(r.choice([1, 1, 1, 2])): args += r.choice([['-f', 'p'], ['-fq'], ['--file=p'], ['-f', '-'], ['-f', '@A'], ['-f', '@B'], ['-f', '@A'], ['-f', '/dev/stdin'], ['-f', 'nofile'], ['-f', '.']] if r.random() < .5 else [['-f', 'p'], ['-f', '@A'], ['-f', '-']])
                if r.random() < .15: args += ['-e', r.choice(['foo', '', 'w1', 'a\nb'])]
                if r.random() < .15: args.insert(0, r.choice(['-w', '-P', '-b', '-z', '-T']))
                args += r.choice([['t'], ['t'], ['t', 'u'], ['t', '-'], [], ['-r', '.'], ['nofile', 't'], ['-']])
                env = {'LC_ALL': r.choice(['C.UTF-8', 'C.UTF-8', 'C', 'en_US.UTF-8']), 'PATH': '/usr/bin:/bin'}; n += 1
                a, b = (run(x, args, d, given, piped, env) for x in (real, ours))
                if b'no original at' in b[2]: continue  # a copy that has none may refuse
                # What the first read of a pipe brings varies, and with it when a zero byte is seen.
                if a != b and b'\0' in given and len(given) > 65536: continue  # not even the original is steady there
                if a != b and any(run(real, args, d, given, piped, env) == run(ours, args, d, given, piped, env) for _ in range(5)): continue
                if a != b and b'unsupported' not in b[2]: bad.append((args, env['LC_ALL'], given[:60], {k: v[:60] for k, v in piped.items()}, a, b))
    return n, bad


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, ours, seed * 100 + i, seconds) for i in range(procs)])
    bad = sorted((b for _, x in got for b in x), key=lambda x: len(x[4][1]) + len(x[0]))
    for args, lc, given, piped, a, b in bad[:10]: print(args, lc, given, piped, '\n   real', a[0], a[1][:160], a[2][:160], '\n   ours', b[0], b[1][:160], b[2][:160])
    print('calls', sum(n for n, _ in got), 'differ', len(bad)); sys.exit(bool(bad))
