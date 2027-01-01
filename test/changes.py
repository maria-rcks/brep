#!/usr/bin/env python3
"""changes.py REAL OURS SEED SECONDS PROCESSES: find with -exec, -ok, -delete and -depth, on made-up trees only.

Each call runs twice, by both programs on equal trees, and then output, messages, exit code and all that is left are
compared: names, kinds, contents, links and modes. Beside each tree lies a second one that links lead to and nothing
may touch. Some commands delete, rename or add files while the walk goes on. OURS hands these calls to the original
where there is one, so this runs a copy that looks for it at a path that doesn't exist."""
import multiprocessing, os, random, resource, shutil, subprocess, sys, tempfile, time

NAMES = [b'a', b'b', b'c', b'x y', b'nl\nx', b'-n', b'-rf', b"q's", b'*', b'\xff', b'\xc3\xa9', b'{}', b';', b'+', b'.h', b'$HOME', b'\\', b'tab\t', b'a.ts', b'b.ts']
TESTS = [['-type', 'f'], ['-type', 'd'], ['-type', 'l'], ['-name', 'a*'], ['-name', '*.ts'], ['!', '-name', 'b*'], ['-size', '0'], ['-true'], ['-path', '*a*'], ['-maxdepth', '1'], ['-maxdepth', '2'], ['-mindepth', '1'], ['-mindepth', '2'], ['-depth'], ['-size', '+0']]
SHOW = 'printf "<%s>" "$#" "$@"; echo'
ONE = [['echo', '{}'], ['echo', 'x{}y{}', '{}'], ['true'], ['false'], ['test', '-d', '{}'], ['sh', '-c', SHOW, '_', '{}'], ['sh', '-c', 'exit 3'], ['nosuch', '{}'], ['sh', '-c', 'kill -9 $$'], ['pwd'], ['sh', '-c', 'cat; echo in'], ['./a'], ['']]
CHANGE = [['rm', '--', '{}'], ['rm', '-rf', '--', '{}'], ['rm', '-r', '{}'], ['rmdir', '{}'], ['mv', '{}', '{}2'], ['touch', '{}.new'], ['sh', '-c', 'rm -rf -- "$1"; mkdir -- "$1"; echo n > "$1/in"', '_', '{}'],
          ['sh', '-c', 'rm -rf -- "$1"; ln -s "$OUT" "$1"', '_', '{}'], ['sh', '-c', 'cd "$(dirname -- "$1")" && rm -rf a b', '_', './{}'], ['chmod', '0', '{}'], ['sh', '-c', 'n=$(ls -d "$OUT"/../moved.* 2>/dev/null | wc -l); mv "$1" "$OUT/../moved.$n" 2>&1 | wc -l', '_', '{}']]
MANY = [['echo'], ['sh', '-c', SHOW, '_'], ['false'], ['nosuch'], ['rm', '-f', '--'], ['rm', '-rf', '--'], ['sh', '-c', 'kill -15 $$'], ['ls', '-d', '--']]


def grow(r, base):
    os.makedirs(base + b'/t'); os.makedirs(base + b'/out/deep'); open(base + b'/out/keep', 'w').write('keep'); open(base + b'/out/deep/keep', 'w').write('keep')
    dirs = [base + b'/t']
    for _ in range(r.choice([2, 6, 15, 40])):
        d = r.choice(dirs); p = d + b'/' + r.choice(NAMES)
        if os.path.lexists(p) or len(p) > 900: continue
        k = r.random()
        if k < .4: os.mkdir(p); dirs.append(p)
        elif k < .5: os.symlink(r.choice([b'nowhere', b'a', b'a', b'b.ts/x', b'b/a', b'c/a.ts', b'..', base + b'/out', base + b'/out/deep']), p)
        elif k < .53: os.mkfifo(p)
        else: open(p, 'wb').write(b'x' * r.choice([0, 0, 1, 600]))
    if r.random() < .12:
        d = base + b'/t/deep'
        for _ in range(r.choice([99, 130, 230])): d += b'/d'
        os.makedirs(d); open(d + b'/end', 'w').close()
    for d in r.sample(dirs[1:], min(len(dirs) - 1, r.choice([0, 0, 0, 1]))): os.chmod(d, r.choice([0, 0o500, 0o300, 0o600, 0o400]))


def state(base):
    out = []
    def go(p):
        s = os.lstat(p); m = s.st_mode
        if os.path.islink(p): out.append((p, 'link', os.readlink(p))); return
        if os.path.isdir(p):
            out.append((p, 'dir', m & 0o777)); os.chmod(p, 0o700)
            for n in sorted(os.listdir(p)): go(p + b'/' + n)
        else: out.append((p, m, s.st_size))
    here = os.getcwd(); out.append(('base', os.stat(base).st_mode)); os.chmod(base, 0o700); os.chdir(base); go(b'.'); os.chdir(here); return out


def joined(r, depth):
    """Actions with tests before, behind and around them: which are done, and in which order."""
    def part():
        k = r.random()
        if k < .4: return [x for x in r.choice(TESTS) if x not in ('-depth',)] if (t := r.choice(TESTS))[0] in ('-maxdepth', '-mindepth', '-depth') else t
        if k < .5: return r.choice([['-regex', '.*[ab]'], ['-regex', './a'], ['-false'], ['-empty'], ['-path', './a'], ['-name', '*'], ['-prune']])
        if k < .62: return ['-exec', 'echo', r.choice('xyz'), '{}', ';']
        if k < .72: return [r.choice(['-exec', '-execdir'])] + r.choice(CHANGE[:6]) + [';']
        if k < .78: return ['-exec', 'false', ';']
        if k < .84: return ['-exec', 'echo', r.choice('xyz'), '{}', '+']
        if k < .9: return ['-printf', r.choice('123') + '%p\\n']
        if k < .94: return ['-delete']
        return ['!'] + part() if r.random() < .5 or depth == 0 else ['('] + joined(r, depth - 1) + [')']
    out = part()
    for _ in range(r.choice([1, 2, 3, 4])): out = out + r.choice([[], [], [], ['-a'], ['-o'], ['-o'], [',']]) + (['('] + joined(r, depth - 1) + [')'] if depth and r.random() < .3 else part())
    return out


def call(r):
    if r.random() < .35: return r.choice([[], [], [], [], ['-L'], ['-H']]) + r.choice([['.'], ['.'], ['a', 'b']]) + joined(r, 2)
    a = r.choice([['.'], ['.'], [], ['a'], ['a', 'b'], ['./'], ['a/'], ['../t'], ['../t/'], ['b.ts', 'nofile', '.'], ['../t/a', 'b'], ['./.'], ['deep'], ['a//'], ['../t//']])
    if r.random() < .04: return [r.choice(['/', '//', '///', '/etc/', '/etc//', '//etc']), '-maxdepth', '0', r.choice(['-execdir', '-okdir', '-exec']), 'sh', '-c', 'echo "$1 in $(pwd)"', '_', '{}', r.choice([';', ';', '+'])]
    for _ in range(r.choice([0, 1, 1, 2])): a = a + r.choice(TESTS)
    for _ in range(r.choice([1, 1, 1, 2])):
        k = r.random(); w = r.choice(['-exec', '-exec', '-execdir'])
        if k < .2: a = a + ['-delete']
        elif k < .45: a = a + [w] + r.choice(ONE) + [';']
        elif k < .68: a = a + [w] + r.choice(CHANGE) + [';']
        elif k < .9: a = a + [w] + r.choice(MANY) + ['{}', '+']
        elif k < .95: a = a + [r.choice(['-ok', '-okdir'])] + r.choice(ONE[:9] + CHANGE[:3]) + [';']
        else: a = a + ['-depth', '-print']
    if r.random() < .3: a = a + r.choice([['-print'], ['-print0'], ['-quit'], ['-print', '-quit']])
    return a


def run(exe, args, base, typed, files, lc):
    env = {'LC_ALL': lc, 'PATH': '/usr/bin:/bin', 'OUT': os.fsdecode(base + b'/out')}
    # From a file, where what is left for the next reader counts too.
    given = tempfile.TemporaryFile(); given.write(typed); given.seek(0)
    try: p = subprocess.run(['find'] + args, executable=exe, cwd=base + b'/t', env=env, stdin=given, capture_output=True, timeout=20, preexec_fn=files and (lambda: resource.setrlimit(resource.RLIMIT_NOFILE, (files, files))))
    except subprocess.TimeoutExpired: return 'TIMEOUT', b'', b''
    return p.returncode, p.stdout.replace(base, b'BASE') + b'INPUT LEFT AT %d' % given.tell(), p.stderr.replace(base, b'BASE')


def worker(job):
    real, ours, seed, seconds = job
    r, end, n, bad, own = random.Random(seed), time.time() + seconds, 0, [], 0
    top = tempfile.mkdtemp(prefix='chg.', dir='/dev/shm').encode()
    while time.time() < end and len(bad) < 25:
        tree = r.random(); args = call(r)
        typed = r.choice([b'', b'y\n' * 9, b'y\nn\nyes\n\nY\n' * 5, b'1\n+\n0\n-\ny\n1\n' * 3, b'n', b'1\nrest', b'y\n' * 3000]); lc = r.choice(['C.UTF-8', 'C', 'en_US.UTF-8', 'en_US.UTF-8']); got = []; files = r.choice([None] * 5 + [12, 20])  # With few files to open GNU find leaves things out, so it gets all it wants.
        for exe in (real, ours):
            base = top + b'/w'; grow(random.Random(tree), base)
            res = run(exe, args, base, typed, files if exe == ours else None, lc); left = state(base); got.append((res, left)); shutil.rmtree(base)
        n += 1
        if b"can't do this itself" in got[1][0][2] or b'unsupported' in got[1][0][2]: continue
        own += 1
        # GNU find says so at its end when it can't go back to where it began. It has no other effect.
        back = b'find: Failed to restore initial working directory: Permission denied\n'
        if back in got[0][0][2]: got[0] = ((got[1][0][0], got[0][0][1], got[0][0][2].replace(back, b'')), got[0][1])
        # When a program locked the folder it began in, GNU find may stop halfway, and says so.
        if any(x in got[0][0][2] for x in (b'failed to read file names from file system', b'failed to return to initial working directory')): continue
        if got[0] != got[1]: bad.append((args + (['WITH FILES', files] if files else []) + [lc], typed, got))
    subprocess.run(['chmod', '-R', 'u+rwX', top]); shutil.rmtree(top, ignore_errors=True); return n, own, bad


if __name__ == '__main__':
    real, ours, seed, seconds, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    b = open(ours, 'rb').read(); f = tempfile.mkdtemp() + '/find'; open(f, 'wb').write(b.replace(b'/bin/find\0', b'/nil/find\0')); os.chmod(f, 0o755)
    with multiprocessing.Pool(procs) as pool: got = pool.map(worker, [(real, f, seed * 100 + i, seconds) for i in range(procs)])
    bad = [x for g in got for x in g[2]]
    for args, typed, (a, b) in sorted(bad, key=lambda x: (x[2][0][1] == x[2][1][1], len(str(x[0])) + len(x[2][0][0][1])))[:int(os.environ.get('SHOW', '10'))]:
        o, e = (next((k for k, (x, y) in enumerate(zip(p, q)) if x != y), min(len(p), len(q))) for p, q in ((a[0][1], b[0][1]), (a[0][2], b[0][2])))
        for who, z in (('real', a[0]), ('ours', b[0])): print(*([args, typed[:12], '\n'] if who == 'real' else []), '  ', who, z[0], z[1][max(0, o - 30):o + 110], z[2][max(0, e - 110):e + 150])
        if a[1] != b[1]: print('   LEFT only real', [x for x in a[1] if x not in b[1]][:4], 'only ours', [x for x in b[1] if x not in a[1]][:4])
    print('calls', sum(g[0] for g in got), 'answered itself', sum(g[1] for g in got), 'differ', len(bad), 'of them with other files left', sum(a[1] != b[1] for _, _, (a, b) in bad)); sys.exit(bool(bad))
