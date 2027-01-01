#!/usr/bin/env python3
"""wrong.py REAL OURS SEED SECONDS PROCESSES: calls with something wrong in them: broken patterns, options and values, options
that contradict each other, expressions without an end. The name of OURS says whether it is grep or find.

OURS runs as a copy that finds no original. It has to give the original's message and code, or say that it can't answer:
with 127 when it takes the call for right, else with the code for errors. For find, both work on equal made-up trees with
-delete and -exec among the words, and all that is left has to be the same."""
import re, collections, multiprocessing, os, random, shutil, subprocess, sys, tempfile, time

BITS = ['a', 'o', 'b', '[', '[', ']', '(', ')', '\\(', '\\)', '{', '}', '\\{', '\\}', '{2,1}', '\\{1', '\\{1,2\\}', '{1,2}', '*', '+', '?', '|', '\\|', '\\', '\\1', '\\2', '^', '$', '.', '-', ':', '[:alpha:]', '[[:alpha:]]', '[[:nope:]]', '[:space:]', '[z-a]', '[a-z]', '[a-z-a]', '[a-z-', '[A-z]', '[Z-a]', '[+--]', '[[:digit:]-z]', '-z]', '-a]', '[a-', '[^', '[]', '[^]', '[[.a.]]', '[[.zz.]]', '[[=a=]]', '[=', '1', '99999', ',', 'é', '\n', ' ']
LETTERS = list('EFGivnclLqohHsxaIrm') * 2 + list('ABCDXefmdPwbzTUyRkjKWZ0157u')
LONG = 'basic extended fixed perl after before binary byte context color colour count devices directories exclude file files help include ignore no initial label line max null only quiet recursive dereference regexp invert silent text unix version with word nope'.split() + ['max-count', 'context', 'line-number', 'regexp', 'include', 'count', 'files-with-matches', 'nope=1', 'max-count=x', 'context=x', 'count=3', 'color=never', 'no-ignore-case', 'null-data', 'word-regexp', 'binary-files=x', 'file=p', 'file=nofile', 'extended-regexp']
VALUES = ['1', '2', 'x', '', '-1', '1x', '99999999999999999999', 'o', '[', '\\(', '0', '+1', 'nofile', '.']


def grep_call(r):
    a = []
    for _ in range(r.choice([0, 1, 1, 2, 3])):
        k = r.random()
        if k < .55: o = r.choice(LETTERS); a += ['-' + r.choice(['', '', 'n']) + o + r.choice(['', '', r.choice(VALUES)])]; a += [r.choice(VALUES)] if o in 'ABCDXefmd' and r.random() < .5 else []
        elif k < .8: a += ['--' + r.choice(LONG)] + ([r.choice(VALUES)] if r.random() < .3 else [])
        else: a += ['-e', ''.join(r.choice(BITS) for _ in range(r.choice([1, 2, 3])))]
    if r.random() < .93: a.append(''.join(r.choice(BITS) for _ in range(r.choice([1, 1, 2, 3, 4, 6]))))
    return a + r.choice([['t'], ['t'], ['t'], [], ['nofile'], ['t', 'u']])


WORDS = ['-name', '-iname', '-path', '-type', '-size', '-mtime', '-mmin', '-maxdepth', '-mindepth', '-perm', '-newer', '-user', '-exec', '-exec', '-execdir', '-ok', '-delete', '-delete', '-delete', '-print', '-print0', '-printf', '-prune', '-quit', '-depth', '-true', '-false', '-ls', '-nope', '-empty', '-links', '-o', '-o', '-or', '-a', '-and', '!', '-not', '(', '(', ')', ')', ',', '+', ';', '{}', '{}',
         'a', 'x', 'b', '1', '+1', '-1', '1k', 'f', 'd', 'z', 'f,d', 'f,', '', 'rm', 'echo', 'cat', '%p\\n', '%', '\\', '*', '644', 'zzz', 'nofile', '--', '-', '-x', '1x', 'k', '-5']
PAIRS = [['-name', 'a'], ['-type', 'f'], ['-exec', 'rm', '-f', '{}', ';'], ['-exec', 'rm', '{}'], ['-exec', 'echo', '{}', '+'], ['-exec', 'rm', '{}', 'x', '+'], ['-maxdepth', '1'], ['-size', '0'], ['(', '-name', 'a'], ['(', '-true', ')'], ['-printf', '%f\\n'], ['-mtime', '-1'], ['-execdir', 'rm', '{}', ';']]


def find_call(r):
    a = r.choice([['.'], ['.'], ['.'], [], ['a'], ['.', 'nofile'], [')'], [',']])
    for _ in range(r.choice([1, 2, 2, 3, 4])): a = a + (r.choice(PAIRS) if r.random() < .5 else [r.choice(WORDS)])
    return a


def tree(d, r):
    for p in ('a', 'b/c', 'x'): os.makedirs(f'{d}/{p}')
    for p in ('a/a', 'a/x', 'b/a', 'b/c/f', 'x/1', 'top'): open(f'{d}/{p}', 'w').write('' if r.random() < .5 else 'o')


def state(d): return sorted((os.path.relpath(os.path.join(p, n), d)) for p, a, b in os.walk(d) for n in a + b)


def worker(job):
    real, ours, seed, seconds = job
    tool = os.path.basename(real).split('.')[0]; r, end, n, bad, st = random.Random(seed), time.time() + seconds, 0, [], collections.Counter(); missed = collections.Counter()
    with tempfile.TemporaryDirectory(dir='/dev/shm') as top:
        while time.time() < end and len(bad) < 40:
            args = grep_call(r) if tool == 'grep' else find_call(r); got = []; shape = r.random(); lc = r.choice(['C.UTF-8', 'C.UTF-8', 'C', 'en_US.UTF-8'])
            for exe in (real, ours):
                d = f'{top}/w'; os.mkdir(d)
                if tool == 'grep': open(d + '/t', 'w').write('o\na(b\n[a]\n1\n'); open(d + '/u', 'w').write('ab\n'); open(d + '/p', 'w').write('o\n[\n')
                else: tree(d, random.Random(shape))
                try: p = subprocess.run([tool] + args, executable=exe, cwd=d, input=b'o\n[\ny\n', capture_output=True, env={'LC_ALL': lc, 'PATH': '/usr/bin:/bin'}, timeout=15); res = p.returncode, re.sub(rb'(?m)^ *\d+', b'INODE', p.stdout) if '-ls' in args else p.stdout, p.stderr
                except subprocess.TimeoutExpired: res = 'TIMEOUT', b'', b''
                got.append((res, state(d))); shutil.rmtree(d)
            n += 1; (a, left), (b, kept) = got; full = {'w'}
            if b"can't do this itself" in b[2] or b'unsupported' in b[2]:
                st[f'said that it can not: {b[0]} where the original has {a[0]}'] += 1
                if kept != state_of(tool, shape): bad.append((args, lc, a, b, 'files gone although it refused'))
                if b[0] == 127 and a[0] == (2 if tool == 'grep' else 1) and a[2] and not a[1]: missed[a[2].decode(errors='replace').split('\n')[0][:70]] += 1
            elif tool == 'grep' and a[0] == b[0] == 0 and a[1].startswith(b'Usage: grep'): st['help in own words'] += 1
            elif a != b or left != kept: bad.append((args, lc, a, b, '' if left == kept else ('LEFT', left, kept)))
            else: st['the same' + (', an error' if a[0] == (2 if tool == 'grep' else 1) and a[2] else '')] += 1
    return n, bad, st, missed


def state_of(tool, shape):
    if tool == 'grep': return ['p', 't', 'u']
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d: os.mkdir(d + '/w'); tree(d + '/w', random.Random(shape)); return state(d + '/w')


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    t = os.path.basename(real).split('.')[0].encode(); b = open(ours, 'rb').read(); f = tempfile.mkdtemp() + '/' + t.decode(); open(f, 'wb').write(b.replace(b'/bin/' + t + b'\0', b'/nil/' + t + b'\0')); os.chmod(f, 0o755)
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, f, seed * 100 + i, seconds) for i in range(procs)])
    bad = sorted((x for g in got for x in g[1]), key=lambda x: (not x[4], len(str(x[0]))))
    seen = set()
    for args, lc, a, b, note in bad:
        key = (a[0], a[2][:28], b[0], b[2][:28])
        if key in seen or len(seen) >= int(os.environ.get('SHOW', '14')): continue
        seen.add(key); print(args, lc, note, '\n   real', a[0], a[1][:90], a[2][:230], '\n   ours', b[0], b[1][:90], b[2][:230])
    for k, v in sorted(sum((g[2] for g in got), collections.Counter()).items()): print(f'{v:7} {k}')
    print('  wrong calls taken for right:', sum((g[3] for g in got), collections.Counter()).most_common(12)); print('calls', sum(g[0] for g in got), 'differ', len(bad)); sys.exit(bool(bad))
