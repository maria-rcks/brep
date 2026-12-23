#!/usr/bin/env python3
"""patterns.py REAL OURS SEED SECONDS PROCESSES: random patterns for grep, each on many short lines at once.

fuzz.py tests whole calls. This one looks for the places where GNU grep and glibc read a pattern in
their own way: anchors and classes in groups that repeat, broken UTF-8, characters past U+10FFFF.
LC_ALL is the locale, C.UTF-8 if unset. BT_LOG and the program from wrap.c count calls handed to the original, as in fuzz.py.
"""
import collections, multiprocessing, os, random, subprocess, sys, time

LOCALE = os.environ.get('LC_ALL') or 'C.UTF-8'
PLAIN = ['a.b ab foobar $HOME \u0301', 'a.b ab', 'a.b', 'ab  cd', 'a b c d', 'ab', '  ab  ', 'abc-def ghi', 'a\u0301b', 'é b',
         'x', '', 'a..b..c', 'foo.bar(baz)', 'AB Ab', 'aaa', 'abab', 'a\tb', '\r', 'Iı sſ', '日本 a', 'a_1', '12 a1', 'aéb', '\u2003a']
ODD = [b'a\xf4\x90\x80\x80b', b'\xf4\x90\x80\x80', b'x\xed\xa0\x80', b'\xed\xa0\x80a', b'a\xffb', b'\xff', b'\xc3a', b'ab\xe2\x82',
       b'a\xf8\x88\x80\x80\x80b', b'\xfc\x84\x80\x80\x80\x80', b'\xc0\x80a', b'\xc3\xa9\xf4\x90\x80\x80', b'\r_x']
ATOMS = ['a', 'b', '.', '.', 'ab', ' ', 'é', 'x', '1', '\\.', '\\w', '\\s', '\\W', '\\S', '[a-z]', '[ab]', '[^a]', '[^ ]', '[0-9]',
         '[A-Za-z_]', '[é-ü]', '[[:space:]]', '[[:alpha:]]', '[^[:alnum:]]', 'i', 's']
ANCHORS = ['\\b', '\\<', '\\>', '^', '$']
REPEATS = ['*', '*', '+', '?', '{2}', '{1,2}', '{2,}', '{,2}', '{1,3}', '{1}']


def pattern(r, depth):
    out = ''
    for _ in range(r.choice([1, 1, 2, 2, 3])):
        k = r.random()
        if k < .2: out += r.choice(ANCHORS); continue
        out += '(' + pattern(r, depth - 1) + ')' if k < .45 and depth else r.choice(ATOMS)
        if r.random() < .35: out += r.choice(REPEATS)
    return out + '|' + pattern(r, depth - 1) if depth and r.random() < .2 else out


def run(exe, args, data, log=None):
    env = {'LC_ALL': LOCALE, 'PATH': '/usr/bin'}
    if log: env['BT_LOG'] = log
    try: p = subprocess.run(['grep'] + args, executable=exe, input=data, capture_output=True, env=env, timeout=3)
    except subprocess.TimeoutExpired: return None
    return p.stdout, p.stderr, p.returncode


def worker(job):
    real, ours, seed, seconds = job
    r, end, bad, n, handed, slow, log = random.Random(seed), time.time() + seconds, [], 0, 0, [], f'/tmp/pt-{os.getpid()}'
    while time.time() < end and len(bad) < 40:
        args = ['-aE' if r.random() < .8 else '-E'] + r.sample(['-n', '-o', '-i', '-x', '-c', '-v'], r.choice([0, 1, 1, 2]))
        for _ in range(r.choice([1, 1, 1, 2])): args += ['-e', pattern(r, 2)]
        lines = [x.encode() for x in PLAIN] + (ODD if r.random() < .4 else [])
        if r.random() < .16: lines = [r.choice(lines) for _ in range(900)]
        r.shuffle(lines)
        data = b'\n'.join(lines) + b'\n'
        g = run(real, args, data)
        if os.path.exists(log): os.unlink(log)
        if g is None: slow.append(args); continue
        o = run(ours, args, data, log)
        n += 1
        handed += os.path.exists(log)
        if g == o: continue
        # The shortest line that still shows it.
        for l in sorted(set(lines), key=len):
            a, b = run(real, args, l + b'\n'), run(ours, args, l + b'\n')
            if a != b: bad.append((args, l, a, b)); break
        else: bad.append((args, b'(all lines)', g, o))
    return n, handed, bad, slow


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    with multiprocessing.Pool(procs) as pool:
        got = pool.map(worker, [(real, ours, seed * 1000 + i, seconds) for i in range(procs)])
    bad = sorted((b for g in got for b in g[2]), key=lambda b: len(' '.join(b[0])) + len(b[1]))
    print('patterns', sum(g[0] for g in got), 'handed over', sum(g[1] for g in got), 'differ', len(bad), 'too slow for the original', sum(len(g[3]) for g in got))
    for b in bad[:int(os.environ.get('SHOW', '14'))]: print(b)
