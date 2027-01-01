#!/usr/bin/env python3
"""locked.py REAL OURS SEED SECONDS PROCESSES: random find expressions, without actions that change anything, in trees with folders that may
be read but not entered, or not read. Which messages come, and in which order, shows which tests looked at a file."""
import collections, multiprocessing, os, random, subprocess, sys, tempfile, time

TESTS = [['-name', 'a'], ['-name', '*b'], ['-name', '[ab]'], ['-iname', 'A'], ['-path', '*a*'], ['-path', '*zz'], ['-size', '0'], ['-size', '-2'], ['-size', '+0'], ['-mtime', '-1'], ['-mtime', '+3'], ['-mmin', '-9'], ['-type', 'f'], ['-type', 'd'], ['-type', 'f,d'], ['-true'], ['-false'], ['-prune'], ['-depth'], ['-print'], ['-print0'], ['-printf', '%f|%y\\n'], ['-printf', '%p|%s\\n'], ['-quit']]
WEIGHT = [5, 3, 2, 2, 3, 2, 5, 3, 2, 3, 1, 1, 3, 2, 1, 1, 2, 3, 1, 2, 1, 1, 1, .2]


def expression(r, depth):
    out = []
    for i in range(r.choice([1, 2, 2, 3, 3, 4, 5])):
        if i: out += r.choice([[], [], [], ['-a'], ['-o'], ['-o'], [',']])
        if r.random() < .22: out += ['!']
        out += ['('] + expression(r, depth - 1) + [')'] if depth and r.random() < .22 else r.choices(TESTS, WEIGHT)[0]
    return out


def worker(job):
    real, ours, seed, seconds = job; r, end, n, bad, own = random.Random(seed), time.time() + seconds, 0, [], 0
    with tempfile.TemporaryDirectory() as top:
        for p in ('p', 'p/d', 'p/d/a', 'q', 'q/a', 'n', 's', 's/a', 's/a/b'): os.mkdir(f'{top}/{p}')
        for p in ('p/a', 'p/b', 'p/ab', 'p/c', 'q/a/a', 'q/b', 'n/a', 's/b', 's/a/a', 's/c'): open(f'{top}/{p}', 'w').write('x' * r.choice([0, 0, 3]))
        os.symlink('nowhere', f'{top}/p/l'); [os.chmod(f'{top}/{p}', m) for p, m in (('p', 0o444), ('q/a', 0o444), ('n', 0), ('s/a', 0o600))]
        while time.time() < end and len(bad) < 40:
            args = r.choice([['p'], ['p'], ['.'], ['q', 'p'], ['s'], ['p/a', 'p/d']]) + r.choice([[], [], ['-depth'], ['-maxdepth', '1'], ['-mindepth', '1']]) + expression(r, 2)
            a, b = (subprocess.run(['find'] + args, executable=x, cwd=top, capture_output=True, env={'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin:/bin'}, timeout=20) for x in (real, ours)); n += 1
            a, b = ((x.returncode, x.stdout, x.stderr) for x in (a, b))
            if b"can't do this itself" in b[2] or b'unsupported' in b[2]: continue
            own += 1
            if a != b: bad.append((args, a, b))
        for p in ('p', 'q/a', 'n', 's/a'): os.chmod(f'{top}/{p}', 0o755)
    return n, own, bad


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); f = tempfile.mkdtemp() + '/find'
    open(f, 'wb').write(open(ours, 'rb').read().replace(b'/bin/find\0', b'/nil/find\0')); os.chmod(f, 0o755)
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, f, seed * 100 + i, seconds) for i in range(procs)])
    bad = sorted((b for g in got for b in g[2]), key=lambda b: len(b[0]))
    for args, a, b in bad[:int(os.environ.get('SHOW', '14'))]: print(' '.join(args), '\n   real', a[0], a[1][:110], a[2].decode().replace('Permission denied', 'PD').replace('find: ', '').replace('\n', ' ')[:170], '\n   ours', b[0], b[1][:110], b[2].decode().replace('Permission denied', 'PD').replace('find: ', '').replace('\n', ' ')[:170])
    print('calls', sum(g[0] for g in got), 'answered itself', sum(g[1] for g in got), 'differ', len(bad)); sys.exit(bool(bad))
