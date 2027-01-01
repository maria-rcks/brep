#!/usr/bin/env python3
"""sets.py REAL OURS SEED SECONDS PROCESSES: random `[...]`, with every ASCII character to match, some others and broken bytes. For
grep with -i, -o, -v, -x and repeats, for find as -name, -iname and -path. The name of OURS says which. Without an original, a call
that ours refuses has to be refused by the original too, or be one that ours says it can't answer."""
import collections, multiprocessing, os, random, subprocess, sys, tempfile, time

ALONE = [chr(c) for c in range(33, 127) if chr(c) != '/'] + ['é', 'É', 'ß', 'ı', 'İ', 'ſ', 'K', 'ü', '１', '²', '½', '٣']
CLASSES = ['alpha', 'digit', 'alnum', 'upper', 'lower', 'space', 'blank', 'punct', 'print', 'graph', 'xdigit', 'cntrl', 'nope', 'ALPHA']


def bracket(r):
    out, few = '[' + r.choice(['', '', '', '^', '^', '!']), r.random() < .5
    char = lambda: r.choice('azAZbmMsSkKiI09-]^_[.,+@~{`\\!*?' if few else ALONE)
    for _ in range(r.choice([1, 1, 2, 2, 3, 4])):
        k = r.random()
        if k < .3: out += char()
        elif k < .72: a, b = char(), char(); out += f'{a}-{b}' if r.random() < .3 or a <= b else f'{b}-{a}'
        elif k < .85: out += f'[:{r.choice(CLASSES)}:]'
        elif k < .9: out += f'[{(m := r.choice(".="))}{char()}{m}]'
        else: out += '-'
    return out + (']' if r.random() < .97 else '')


def worker(job):
    real, ours, seed, seconds = job; tool = os.path.basename(real).split('.')[0]; r, end, bad, st = random.Random(seed), time.time() + seconds, [], collections.Counter()
    with tempfile.TemporaryDirectory() as d:
        os.mkdir(d + '/n'); names = [c.encode() for c in ALONE if c not in '.'] + [b'\xff', b'ab', b'A_', b'a-', b'\xc4\xb1Sa\xc3', b'\xc9\x90b']
        if tool == 'find': [open(os.path.join(d.encode(), b'n', n), 'w').close() for n in names]
        open(d + '/t', 'wb').write(b'\n'.join(names + [b'.', b'/', b' ', b'\t', b'']) + b'\n')
        while time.time() < end and len(bad) < 30:
            p = bracket(r); lc = r.choice(['C.UTF-8', 'C.UTF-8', 'C', 'en_US.UTF-8'])
            if tool == 'grep': args = [r.choice(['-a', '-a', '-aE'])] + r.sample(['-i', '-i', '-o', '-v', '-x', '-c', '-n'], r.choice([0, 1, 1, 2])) + ['-e', r.choice([p, p, p, 'a' + p, p + '*', '\\(' + p + '\\)', p + bracket(r)]), 't']
            else: args = ['n'] + r.choice([[], ['!']]) + [r.choice(['-name', '-iname', '-path', '-ipath']), r.choice([p, p, '*' + p, p + '*', '?' + p, p + bracket(r)])]
            if args[-2] in ('-path', '-ipath'): args[-1] = 'n/' + args[-1]
            a, b = (subprocess.run([tool] + args, executable=x, cwd=d, capture_output=True, env={'LC_ALL': lc, 'PATH': '/usr/bin:/bin'}, timeout=20) for x in (real, ours)); a, b = ((x.returncode, x.stdout, x.stderr) for x in (a, b))
            if b"can't do this itself" in b[2] or b'unsupported' in b[2]: st['ours says it can not'] += 1
            elif a == b: st['the same' + (', refused' if a[2] else '')] += 1
            else: bad.append((args, lc, a, b))
    return bad, st


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); t = os.path.basename(real).split('.')[0].encode(); f = tempfile.mkdtemp() + '/' + t.decode()
    open(f, 'wb').write(open(ours, 'rb').read().replace(b'/bin/' + t + b'\0', b'/nil/' + t + b'\0')); os.chmod(f, 0o755)
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, f, seed * 100 + i, seconds) for i in range(procs)])
    bad = sorted((b for g in got for b in g[0]), key=lambda b: len(str(b[0]))); st = sum((g[1] for g in got), collections.Counter())
    for args, lc, a, b in bad[:int(os.environ.get('SHOW', '12'))]: print(args, lc, '\n   real', a[0], a[1].replace(b'\n', b' ')[:200], a[2][:90], '\n   ours', b[0], b[1].replace(b'\n', b' ')[:200], b[2][:90])
    print(t.decode(), dict(st), 'differ', len(bad)); sys.exit(bool(bad))
