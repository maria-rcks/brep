#!/usr/bin/env python3
"""climb.py OUT [ROW...]: times grep and find beside the best alternatives, in turn, on one machine.

Every row runs the same search with each tool, output read through a pipe, and checks stdout and exit status
against GNU on every timed run (allowing other tools to print files out of order). Writes OUT.json and OUT.md.

  BIN     folder with ours as `grep` and `find`; OLD, a second one to compare with, is optional
  OPP     folder with what opponents.sh fetches; missing opponents are skipped. GNU, git and BusyBox use /usr/bin
  TREES   folder with the trees `linux` and `node2`; made-up files go to TREES/made
  SECOND  set to 1 for the second set of inputs: another tree, other sizes and 4 cores
  COMMIT  what was built, for the record
  TIMES   that many times the usual runs, and without the opponents: to compare OLD and BIN closely
"""
import collections, datetime, json, os, platform, random, re, shutil, statistics, subprocess, sys, tempfile, time

OPP, TREES, BIN = os.environ['OPP'], os.environ['TREES'], os.environ['BIN']
OLD, SECOND, TIMES = os.environ.get('OLD'), bool(os.environ.get('SECOND')), int(os.environ.get('TIMES', '1'))
MADE = f'{TREES}/made{2 if SECOND else ""}'
TREE = 'node2' if SECOND else 'linux'
ENV = {'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin:/bin', 'HOME': '/tmp'}
WORDS = 'const return import function value index error string number await async export default class render state result'.split()


def text(lines, seed):
    r = random.Random(seed)
    return '\n'.join(' '.join(r.choice(WORDS) + ('_' if r.random() < .3 else ' ') + str(r.randrange(99)) for _ in range(r.randrange(3, 11))) for _ in range(lines)) + '\n'


def make():
    if os.path.exists(f'{MADE}/done'): return
    shutil.rmtree(MADE, ignore_errors=True)
    os.makedirs(f'{MADE}/few'); os.makedirs(f'{MADE}/many')
    k = 3 if SECOND else 1
    open(f'{MADE}/small.ts', 'w').write(text(14 * k, 1) + 'needle_here\n')
    open(f'{MADE}/mid.ts', 'w').write(text(1200 * k, 2) + 'needle_here\n')
    for i in range(40 * k): open(f'{MADE}/few/f{i}.ts', 'w').write(text(5 + i, 100 + i) + ('needle_here\n' if i == 7 else ''))
    for i in range(24000 // k):
        d = f'{MADE}/many/d{i % 300}' + ('/sub' if i % 2 else ''); os.makedirs(d, exist_ok=True)
        open(f'{d}/f{i}.{"tsx" if i % 5 == 0 else "ts"}', 'w').write(text(20 * k, 1000 + i) + ('needle_here\n' if i % 9000 == 5 else ''))
    block = text(200000, 7)
    with open(f'{MADE}/big.log', 'w') as f:
        for i in range(90 // k): f.write(block)
        f.write('needle_here\n')
    open(f'{MADE}/done', 'w')


def rx(p): return p.replace('[[:alpha:]]', r'\p{Alphabetic}')


def search(opts, pattern, where, **k):
    """The same search for every tool. `opts` holds GNU's letters."""
    e = 'E' in opts; plain = opts.replace('E', '')
    rec = 'r' in plain; rest = plain.replace('r', '')
    fixed = [] if e else ['-F']
    base = {'original': ['/usr/bin/grep'], 'ggrep': [f'{OPP}/ggrep'], 'ours': [f'{BIN}/grep']}
    if OLD: base['old'] = [f'{OLD}/grep']
    inc = k.pop('include', None)
    if not inc: base['busybox'] = ['/usr/bin/busybox', 'grep']
    flag = (['-' + opts] if opts else []) + fixed
    cmds = {n: c + flag + ([f'--include={inc}'] if inc else []) + [pattern] + where for n, c in base.items()}
    for n in ('rg', 'bgrep'):
        cmds[n] = [f'{OPP}/{n}', '--no-config', '--no-heading', '--color=never'] + (['-uuu', '-H'] if rec else ['-I'] if 'h' in rest else []) + (['-g', inc] if inc else []) + (['-' + rest.replace('h', '')] if rest.replace('h', '') else []) + (['-N'] if 'n' not in rest else []) + fixed + ['-e', rx(pattern)] + where
    cmds['ugrep'] = [f'{OPP}/ugrep', '--no-config', '--color=never', '--hidden'] + (['-g', inc] if inc else []) + (['-' + plain] if plain else []) + (['-E'] if e else []) + fixed + ['-e', pattern] + where
    # It undoes the binding to one core that the other tools respect.
    if 'cores' in k: cmds['ugrep'].insert(1, '-J1')
    n, i, o = 'n' in rest, 'i' in rest, 'o' in rest; also = (['-i'] if i else []) + (['-o'] if o else [])
    if where: cmds['git grep'] = ['/usr/bin/git', 'grep', '--no-index', '--no-color', '-H' if rec else '-h'] + (['-n'] if n else []) + also + (['-c'] if 'c' in rest else []) + ['-E' if e else '-F', '-e', pattern, '--'] + ([f'{w}/{inc}' for w in where] if inc else where)
    # ag counts occurrences, so it cannot do the line count.
    if 'c' not in rest: cmds['ag'] = [f'{OPP}/ag', '--nocolor', '--nogroup', '--print-long-lines', '-m', '1000000000', '-s' if not i else '-i', '--numbers' if n else '--nonumbers'] + (['--filename', '-u'] if rec else []) + (['-o'] if o else []) + (['-G', re.escape(inc[1:]) + '$'] if inc else []) + ([] if e else ['-Q']) + ['--', pattern] + where
    cmds['krep'] = [f'{OPP}/krep', '--color=never', '--no-ignore', '--hidden', '-H' if rec else '-I'] + (['-r'] if rec else []) + (['-n'] if n else []) + also + (['-c'] if 'c' in rest else []) + (['-g', inc] if inc else []) + ['-E' if e else '-F', '-e', pattern] + where
    cmds['sift'] = [f'{OPP}/sift', '--no-conf', '--no-color'] + (['-c', '--no-filename'] if 'c' in rest else []) + (['-n'] if n else []) + (['-i'] if i else []) + (['--only-matching'] if o else []) + ([f'--files={inc}'] if inc else []) + ([] if e else ['-Q']) + ['-e', rx(pattern)] + where
    # frg always prints file names and line numbers.
    if rec and n and not o: cmds['frg'] = [f'{OPP}/frg', 'search', '--no-index'] + (['-i'] if i else []) + (['--glob', inc] if inc else []) + ([] if e else ['-F']) + [rx(pattern)] + where
    return dict(kind='grep', cmds=cmds, unordered=rec, **k)


def files(args, fd, where, **k):
    base = {'original': '/usr/bin/find', 'gfind': f'{OPP}/gfind', 'ours': f'{BIN}/find', 'bfs': f'{OPP}/bfs', 'uutils': f'{OPP}/ufind'}
    if OLD: base['old'] = f'{OLD}/find'
    cmds = {n: [c, where] + args for n, c in base.items()}
    cmds['busybox'] = ['/usr/bin/busybox', 'find', where] + args
    if args == ['-type', 'f']:
        cmds['rg'] = [f'{OPP}/rg', '--no-config', '--files', '-uu', where]
        cmds['krep'] = [f'{OPP}/krep', '--files', '--no-ignore', '--hidden', where]
        cmds['sift'] = [f'{OPP}/sift', '--no-conf', '--targets', where]
    for n in ('fd', 'bfd'):
        if fd is not None: cmds[n] = [f'{OPP}/{n}', '-uu', '--color=never'] + fd + ([] if '-g' in fd or '-e' in fd else ['.']) + [where]
    if fd is not None and '-S' not in fd: cmds['fdf'] = [f'{OPP}/fdf', '-HI', '--nocolour', '-s'] + (fd if '-g' in fd else fd + ['']) + [where]
    return dict(kind='find', cmds=cmds, unordered=True, **k)


T = TREE
P = dict(few='raw_copy_from_user', two='raw_copy_from_user|schedule_timeout_idle', shape='[A-Z]{5}[0-9]{4}_[a-z]+', many='return', uni='Müller', cls=r'\bM\w+ller\b', inc='*.h', name='*.c', part='linux/fs') if not SECOND else \
    dict(few='NodeMainInstance', two='NodeMainInstance|uv_fs_poll_getpath', shape='[A-Z]{4}[0-9]{3}_[A-Z]+', many='const', uni='naïve', cls=r'\bna\w+ve\b', inc='*.cc', name='*.js', part='node2/deps/v8/src')
ROWS = collections.OrderedDict([
    ('one small file', lambda: search('n', 'needle_here', ['small.ts'], cwd=MADE, runs=200)),
    ('one 80 KB file, count lines', lambda: search('c', 'const', ['mid.ts'], cwd=MADE, runs=60)),
    ('one 80 KB file, a|b', lambda: search('nE', 'needle_[a-z]+|zzz_top', ['mid.ts'], cwd=MADE, runs=200)),
    ('80 KB through a pipe', lambda: search('', 'needle_here', [], cwd=MADE, runs=200, stdin='mid.ts')),
    ('40 files', lambda: search('rn', 'needle_here', ['few'], cwd=MADE, runs=200)),
    ('24,000 small files', lambda: search('rn', 'needle_here', ['many'], cwd=MADE, runs=12)),
    ('24,000 small files, no fixed text', lambda: search('rnE', '[A-Z]{3}[0-9]+x', ['many'], cwd=MADE, runs=12)),
    ('source tree, few hits', lambda: search('rn', P['few'], [T], runs=9)),
    ('part of it, cold', lambda: search('rn', P['few'], [P['part']], runs=5, cold=True)),
    ('source tree, few hits, one core', lambda: search('rn', P['few'], [T], runs=5, cores='3')),
    ('source tree, a|b', lambda: search('rnE', P['two'], [T], runs=9)),
    ('source tree, a|b, any case', lambda: search('rniE', P['two'], [T], runs=9)),
    ('source tree, many hits', lambda: search('rn', P['many'], [T], runs=5)),
    ('source tree, no fixed text', lambda: search('rnE', P['shape'], [T], runs=7)),
    ('source tree, text past ASCII', lambda: search('rn', P['uni'], [T], runs=7)),
    ('source tree, Unicode word', lambda: search('rnE', P['cls'], [T], runs=5)),
    ('source tree, some files', lambda: search('rn', P['few'], [T], runs=40, include=P['inc'])),
    ('one large file, few hits', lambda: search('n', 'needle_here', ['big.log'], cwd=MADE, runs=7)),
    ('one large file, many hits', lambda: search('n', 'await_9', ['big.log'], cwd=MADE, runs=5)),
    ('one large file, count lines', lambda: search('c', 'const', ['big.log'], cwd=MADE, runs=9)),
    ('one large file, count lines on one core', lambda: search('c', 'const', ['big.log'], cwd=MADE, runs=9, cores='3')),
    ('one large file, a|b', lambda: search('nE', 'needle_[a-z]+|zzz_top', ['big.log'], cwd=MADE, runs=5)),
    ('one large file, parts of lines', lambda: search('oE', 'async_[0-9]+ class', ['big.log'], cwd=MADE, runs=5)),
    ('find: 40 files', lambda: files(['-name', '*7.ts'], ['-g', '*7.ts'], 'few', cwd=MADE, runs=200)),
    ('find: 24,000 files by name', lambda: files(['-name', '*.tsx'], ['-g', '*.tsx'], 'many', cwd=MADE, runs=25)),
    ('find: source tree by name', lambda: files(['-name', P['name']], ['-g', P['name']], T, runs=20)),
    ('find: part of it, cold', lambda: files(['-name', P['name']], ['-g', P['name']], P['part'], runs=5, cold=True)),
    ('find: source tree by name, one core', lambda: files(['-name', P['name']], ['-g', P['name']], T, runs=9, cores='3')),
    ('find: source tree, all files', lambda: files(['-type', 'f'], ['-t', 'f'], T, runs=20)),
    # find rounds up to KiB. fd's lower bound includes the given byte.
    ('find: source tree, by size', lambda: files(['-type', 'f', '-size', '+100k'], ['-tf', '-S', '+102401b'], T, runs=15)),
    ('find: two levels', lambda: files(['-mindepth', '1', '-maxdepth', '2', '-type', 'd'], ['-d', '2', '-t', 'd'], T, runs=100)),
])


def once(cmd, cwd, stdin, cores):
    r, w = os.pipe(); inp = os.open('/dev/null', os.O_RDONLY); feeder = None
    if stdin:
        ir, iw = os.pipe(); feeder = subprocess.Popen(['cat', stdin], cwd=cwd, stdout=iw, env=ENV); os.close(iw); os.close(inp); inp = ir
    err = os.open('/dev/null', os.O_WRONLY)
    if cores: os.sched_setaffinity(0, {int(x) for x in cores.split(',')})
    began = time.perf_counter()
    pid = os.posix_spawn(cmd[0], cmd, ENV, file_actions=[(os.POSIX_SPAWN_DUP2, inp, 0), (os.POSIX_SPAWN_DUP2, w, 1), (os.POSIX_SPAWN_DUP2, err, 2)])
    os.close(w); parts = []
    while True:
        b = os.read(r, 1 << 20)
        if not b: break
        parts.append(b)
    _, status, use = os.wait4(pid, 0)
    took = (time.perf_counter() - began) * 1e3
    if cores: os.sched_setaffinity(0, ALL)
    for f in (r, inp, err): os.close(f)
    if feeder: feeder.wait()
    return took, (use.ru_utime + use.ru_stime) * 1e3, os.waitstatus_to_exitcode(status), b''.join(parts)


ALL = os.sched_getaffinity(0)


def memory(cmd, cwd, stdin, cores):
    """Peak MiB, from GNU time: a child of Python itself would report Python's own peak."""
    with tempfile.NamedTemporaryFile() as report:
        result = once(['/usr/bin/time', '-f', '%M', '-o', report.name, *cmd], cwd, stdin, cores)
        return int(report.read().split()[-1]) / 1024, result


def answer(out, kind):
    if kind == 'grep': return out.endswith(b'\n'), sorted(out.split(b'\n'))
    here = os.getcwd().encode() + b'/'
    return sorted(l.removeprefix(here).removeprefix(b'./').rstrip(b'/') for l in out.split(b'\n'))


def main():
    out, only = sys.argv[1], sys.argv[2:]
    out = os.path.abspath(out)
    if SECOND: ALL.intersection_update({0, 1, 2, 3}); os.sched_setaffinity(0, ALL)
    make(); rows = {}; disk = {}
    cpu = next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), '?')
    for name, build in ROWS.items():
        if only and not any(o in name for o in only): continue
        row = build(); row['runs'] *= TIMES; cwd = row.get('cwd', TREES); os.chdir(cwd); first = {}
        cmds = {}
        for n, c in row['cmds'].items():
            if TIMES != 1 and n not in ('original', 'ours', 'old'): continue
            if n not in ('original', 'ours', 'old') and not os.access(c[0], os.X_OK): continue
            cmds[n] = c
            first[n] = once(c, cwd, row.get('stdin'), row.get('cores'))
        status, output = first['original'][2:]
        if status not in ([0, 1] if row['kind'] == 'grep' else [0]): raise RuntimeError(f'{name}: GNU exited {status}')
        right = answer(output, row['kind']) if row.get('unordered') else None
        disk.setdefault(row['kind'], {}).update({n: os.path.getsize(os.path.realpath(c[0])) for n, c in cmds.items()})
        # Give slow commands at least three measured runs and three separate RSS samples.
        soon = min(f[0] for f in first.values()); far = {n for n, f in first.items() if f[0] > 10 * soon and f[0] > 500 and n not in ('original', 'ours', 'old')}
        got = {n: dict(ms=[], mb=[], cpu=[], same=True, order=True, lines=first[n][3].count(b'\n')) for n in cmds}
        names = list(cmds)
        for i in range(-4, row['runs']):
            for j in range(len(names)):
                n = names[(i + j) % len(names)]
                if n in far and i >= 3: continue
                if i >= 0 and row.get('cold'): os.sync(); subprocess.run(['sudo', '-n', 'sh', '-c', 'echo 3 > /proc/sys/vm/drop_caches'], check=True)
                if i == -4: t = first.pop(n)
                elif i < 0:
                    peak, t = memory(cmds[n], cwd, row.get('stdin'), row.get('cores'))
                    got[n]['mb'].append(peak)
                else: t = once(cmds[n], cwd, row.get('stdin'), row.get('cores'))
                exact = t[2] == status and t[3] == output
                got[n]['order'] &= exact
                got[n]['same'] &= exact or (right is not None and n not in ('ours', 'old', 'original') and t[2] == status and answer(t[3], row['kind']) == right)
                if n == 'original' and not exact: raise RuntimeError(f'{name}: GNU answer changed')
                if i >= 0:
                    got[n]['ms'].append(t[0]); got[n]['cpu'].append(t[1])
        rows[name] = {n: dict(median=statistics.median(g['ms']), p90=sorted(g['ms'])[int(len(g['ms']) * .9)], best=min(g['ms']), slowest=max(g['ms']), mb=max(g['mb']), cpu=statistics.median(g['cpu']), runs=len(g['ms']), samples=g['ms'], rss=g['mb'], same=g['same'], order=g['order'], lines=g['lines']) for n, g in got.items()}
        print(name, {n: (round(v['median'], 2), round(v['mb']), '' if v['same'] else f"other answer, {v['lines']} lines") for n, v in rows[name].items()}, flush=True)
        json.dump(dict(date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), commit=os.environ.get('COMMIT', '?'), cpu=cpu, cores=len(ALL), kernel=platform.release(), second=SECOND, disk=disk, rows=rows), open(out + '.json', 'w'), indent=1)
    table(out, rows, disk)
    if any(not row['ours']['same'] for row in rows.values()): sys.exit(1)


NAMES = {'original': 'GNU', 'ggrep': 'GNU, newest', 'gfind': 'GNU, newest', 'rg': 'ripgrep'}


def verdict(r):
    """Ours against the fastest other with the same answer: its name, its time over ours, and in words."""
    alt = {n: v['median'] for n, v in r.items() if n not in ('ours', 'old') and v['same']}
    b = min(alt, key=alt.get); k = alt[b] / r['ours']['median']
    return b, k, 'WRONG ANSWER' if not r['ours']['order'] else 'level' if 1 / 1.03 <= k <= 1.03 else f'{k:.1f}x faster' if k >= 1.05 else f'{k:.2f}x faster' if k > 1 else f'{1 / k:.1f}x slower' if k <= 1 / 1.05 else f'{1 / k:.2f}x slower'


def table(out, rows, disk):
    """Median ms and peak MiB of every tool. In brackets where its answer differs from the original's."""
    f = lambda x: f'{x:.2f}' if x < 100 else f'{x:.0f}'; m = lambda x: f'{x:.1f}' if x < 10 else f'{x:.0f}'; L = []; count = collections.Counter()
    for kind, sizes in disk.items():
        mine = {n: r for n, r in rows.items() if n.startswith('find') == (kind == 'find')}
        tools = ['ours'] + [n for n in sizes if n != 'ours']
        if SECOND:
            mine = {n.replace('24,000', '8,000').replace('40 files', '120 files').replace('80 KB', '220 KB'): r for n, r in mine.items()}
        L += [f'### {kind}', '', '| ms | ' + ' | '.join(NAMES.get(t, 'brep' if t == 'ours' else t) for t in tools) + ' | against the best other |', '|---' * (len(tools) + 2) + '|']
        for name, r in mine.items():
            b, k, words = verdict(r); count['faster' if 'faster' in words else words if words in ('level', 'WRONG ANSWER') else 'slower'] += 1
            L.append(f'| {name} | ' + ' | '.join('' if t not in r else f(r[t]['median']) if r[t]['same'] else f"({f(r[t]['median'])})" for t in tools) + f' | {words} ({NAMES.get(b, b)}) |')
        L += ['', '| peak MiB | ' + ' | '.join(NAMES.get(t, 'brep' if t == 'ours' else t) for t in tools) + ' |', '|---' * (len(tools) + 1) + '|']
        for name, r in mine.items(): L.append(f'| {name} | ' + ' | '.join('' if t not in r else m(r[t]['mb']) for t in tools) + ' |')
        L += ['| program on disk (MB) | ' + ' | '.join(m(sizes[t] / 1e6) for t in tools) + ' |', '']
    L.append(f"Fastest of all in {count['faster']} of {sum(count.values())} rows, level in {count['level']}, behind in {count['slower']}." + (f" WRONG in {count['WRONG ANSWER']}." if count['WRONG ANSWER'] else ''))
    open(out + '.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__': main()
