#!/usr/bin/env python3
"""draw.py FIRST.json SECOND.json: from two runs of test/climb.py makes the picture and the sentences in the README,
and the tables in numbers.md. So all of them say the same. Without arguments it takes numbers.json, the last ones used."""
import collections, json, os, re, sys

from races import races, words

DOCS = os.path.dirname(os.path.abspath(__file__))
NAMES = {'original': 'GNU', 'ggrep': 'GNU, newest', 'gfind': 'GNU, newest', 'rg': 'ripgrep', 'ours': 'brep'}
TITLES = {
    'one small file': 'Search one small file', 'one 80 KB file, a|b': 'Two words in an 80 KB file', '80 KB through a pipe': 'Search what comes through a pipe', '40 files': 'Search a folder of 40 files',
    '24,000 small files': 'Search thousands of small files', '24,000 small files, no fixed text': 'A pattern without any fixed text in them', 'source tree, few hits': 'A rare name in a whole source tree', 'part of it, cold': 'The same in one folder, not read since the start',
    'source tree, few hits, one core': 'A rare name in the tree, on one core', 'source tree, a|b': 'Either of two names in the tree', 'source tree, a|b, any case': 'The same, upper or lower case', 'source tree, many hits': 'A common word in the tree',
    'source tree, no fixed text': 'A pattern without any fixed text in the tree', 'source tree, text past ASCII': 'A word with an umlaut in the tree', 'source tree, Unicode word': 'A pattern for words with an umlaut', 'source tree, some files': 'Only in header files',
    'one large file, few hits': 'Search a large log', 'one large file, many hits': 'A common word in a large log', 'one large file, a|b': 'Either of two words in a large log', 'one large file, parts of lines': 'Only the matching parts, from a large log',
    'find: 40 files': 'Find in a folder of 40 files', 'find: 24,000 files by name': 'Find among thousands of files', 'find: source tree by name': 'Find files by name in a source tree', 'find: part of it, cold': 'The same in one folder, not read since the start',
    'find: source tree by name, one core': 'Find by name on one core', 'find: source tree, all files': 'List every file of the tree', 'find: source tree, by size': 'Find large files', 'find: two levels': 'List folders two levels deep'}
SECOND_TITLES = {
    'one 80 KB file, a|b': 'Two words in a 220 KB file',
    '80 KB through a pipe': '220 KB through a pipe',
    '40 files': 'Search a folder of 120 files',
    'find: 40 files': 'Find in a folder of 120 files',
}
CHART = ['one small file', '40 files', 'source tree, few hits', 'one large file, few hits', 'find: 40 files', 'find: source tree by name']


def title(name, second=False):
    return SECOND_TITLES.get(name, TITLES[name]) if second else TITLES[name]


def others(r): return {n: v['median'] for n, v in r.items() if n not in ('ours', 'old') and v['same']}


def verdict(r):
    alt = others(r); b = min(alt, key=alt.get); k = alt[b] / r['ours']['median']
    return ('tied' if 1 / 1.05 < k < 1.05 else 'fastest' if k > 1 else 'behind'), (f'{k:.1f}x faster' if k >= 1.05 else f'{1 / k:.1f}x slower' if k <= 1 / 1.05 else 'the same'), NAMES.get(b, b)


def tables(run):
    """Median ms, then peak MB, for every program. Brackets: its answer differs from GNU's."""
    f = lambda x: f'{x:.2f}' if x < 10 else f'{x:.1f}' if x < 100 else f'{x:,.0f}'; m = lambda x: f'{x:.1f}' if x < 10 else f'{x:.0f}'; L = []
    for kind, sizes in run['disk'].items():
        mine = {n: r for n, r in run['rows'].items() if n.startswith('find') == (kind == 'find')}
        tools = ['ours'] + [n for n in sizes if n not in ('ours', 'old')]; head = ' | '.join(NAMES.get(t, t) for t in tools)
        L += [f'| {kind}, ms | {head} | against the best other |', '|---' * (len(tools) + 2) + '|']
        for name, r in mine.items():
            _, w, b = verdict(r); best = min(v['median'] for v in r.values() if v['same'])
            L.append(f'| {title(name, run.get("second"))} | ' + ' | '.join('' if t not in r else f"({f(r[t]['median'])})" if not r[t]['same'] else f"**{f(r[t]['median'])}**" if r[t]['median'] == best else f(r[t]['median']) for t in tools) + f' | {w}, {b} |')
        L += ['', f'| {kind}, memory in MB | {head} |', '|---' * (len(tools) + 1) + '|']
        for name, r in mine.items(): L.append(f'| {title(name, run.get("second"))} | ' + ' | '.join('' if t not in r else m(r[t]['mb']) for t in tools) + ' |')
        L += ['| the program on disk | ' + ' | '.join(m(sizes[t] / 1e6) for t in tools) + ' |', '']
    return '\n'.join(L)


def put(path, mark, text):
    s = open(path).read(); a, b = f'<!-- {mark} -->', f'<!-- /{mark} -->'
    assert s.count(a) == 1 and s.count(b) == 1, (path, mark)
    open(path, 'w').write(s[:s.index(a) + len(a)] + '\n' + text.strip('\n') + '\n' + s[s.index(b):])


def main():
    if len(sys.argv) > 1: json.dump([json.load(open(p)) for p in sys.argv[1:3]], open(f'{DOCS}/numbers.json', 'w'), indent=1)
    runs = json.load(open(f'{DOCS}/numbers.json'))
    for run in runs:
        for name, r in run['rows'].items(): assert r['ours']['order'], f'wrong answer: {name}'
    tests = []
    for name in CHART:
        r = runs[0]['rows'][name]; both = [n for n in ('original', 'ggrep', 'gfind') if n in r]
        bars = {NAMES.get(n, n): v for n, v in others(r).items() if n not in both}
        bars |= {'brep': r['ours']['median'], 'GNU': min(r[n]['median'] for n in both)}; tests.append((title(name, runs[0].get('second')), 'ms', bars))
    for mode, svg in races('brep', tests).items(): open(f'{DOCS}/numbers-{mode}.svg', 'w').write(svg)
    count = collections.Counter(verdict(r)[0] for run in runs for r in run['rows'].values()); n = sum(count.values())
    line = f"Fastest in {count['fastest']} of {n} tests, tied in {count['tied']}, behind in {count['behind']}."
    alt = words(tests).replace('"', '&quot;')
    put(f'{DOCS}/../README.md', 'picture', f'''<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="{alt}" width="760">
</picture>''')
    readme = open(f'{DOCS}/../README.md').read(); new = re.sub(r'Fastest in \d+ of \d+ tests, tied in \d+, behind in \d+\.', line, readme); assert line in new, 'the README lacks the count'
    open(f'{DOCS}/../README.md', 'w').write(new)
    put(f'{DOCS}/numbers.md', 'count', line); put(f'{DOCS}/numbers.md', 'first', tables(runs[0]))
    if len(runs) > 1: put(f'{DOCS}/numbers.md', 'second', tables(runs[1]))
    print(line); [print(f'  {v[0]}: {n}, {v[1]}, {v[2]}') for run in runs for n, r in run['rows'].items() for v in [verdict(r)] if v[0] != 'fastest']


main()
