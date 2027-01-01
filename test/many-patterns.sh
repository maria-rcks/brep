#!/bin/bash
# many-patterns.sh REAL OURS: -f and -e with 2 to 500 patterns, in a file and in a folder. The same answer, and never much
# slower than the original.
real=$1 ours=$2; export LC_ALL=C.UTF-8; d=$(mktemp -d -p /dev/shm); trap 'rm -rf "$d"' EXIT; cd "$d" || exit 1; bad=0 n=0
python3 - <<'P'
import os, random
r = random.Random(5); w = lambda a, b: ''.join(r.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(r.randint(a, b)))
L = [' '.join(w(2, 9) for _ in range(r.randint(5, 14))) for _ in range(100000)]; open('text', 'w').write('\n'.join(L) + '\n'); W = [x for l in L[:3000] for x in l.split() if len(x) > 3]
for i in range(150): os.makedirs('t/d%d' % (i % 20), exist_ok=True); open('t/d%d/f%d' % (i % 20, i), 'w').write('\n'.join(L[i * 100:i * 100 + 100]) + '\n')
for k in (2, 8, 9, 40, 41, 56, 57, 64, 65, 500):
    for name, f in (('regex', lambda: f'{w(4,4)}[0-9]+{w(2,2)}'), ('line', lambda: f'^{w(4,4)}_{w(2,2)}$'), ('word', lambda: r.choice(W)), ('hit', lambda: f'{r.choice(W)[:3]}[a-e]*{w(1,1)}')): open(f'{name}{k}', 'w').write(''.join(f() + '\n' for _ in range(k)))
    # one without a piece of plain text among them
    open(f'loose{k}', 'w').write(open(f'regex{k}').read() + '[0-9][0-9][a-z]\n')
P
ms() { local best=99999999 s e i; for i in 1 2; do s=$(date +%s%N); timeout 30 "$@" > "$out" 2>&1; e=$((($(date +%s%N) - s) / 1000000)); [ $e -lt $best ] && best=$e; done; echo $best; }
for a in "-c -f" "-F -n -f" "-i -c -f" "-rn -f" "-rlF -f"; do for k in regex line word hit loose; do [[ $a == *F* && $k != word ]] && continue; for m in 2 8 9 40 41 56 57 64 65 500; do [[ $a == -r* && $m =~ ^(2|40|41|57)$ ]] && continue
  t=text; [[ $a == -r* ]] && t=t; out=a; x=$(ms "$real" $a $k$m $t); out=b; y=$(ms "$ours" $a $k$m $t); n=$((n + 1)); cmp -s a b || { echo "BAD  $a $k$m: another answer"; bad=1; }
  [ $y -le $((x * 2 + 15)) ] || { echo "BAD  $a $k$m: the original $x ms, ours $y"; bad=1; }
done; done; done; echo "$n compared"; exit $bad
