#!/bin/bash
# put-back.sh REAL OURS: patterns from pipes in awkward ways, with -P to force the hand-over and without
export LC_ALL=C.UTF-8; R=$1 O=$2; cd $(mktemp -d); python3 -c "
import random; r=random.Random(2); w=['w%d'%r.randrange(10**7) for _ in range(300000)]; open('big','w').write('\n'.join(w)+'\n'); open('all','w').write('\n'.join(w[::7]+['no%d'%i for i in range(50000)])+'\n'); open('p','w').write('foo\nbar\n'); open('t','w').write('foo\nxbar\nbaz\n')"
ls -la big | awk '{print "list of", $5, "bytes"}'; n=0 bad=0
c() { n=$((n+1)); local a b; a=$(G=$R; eval "$1" 2>&1; echo "=$?"); b=$(G=$O; eval "$1" 2>&1; echo "=$?"); [ "$(sed "s#^$R:#grep:#;s#/fd/[0-9]*#/fd/N#" <<< "$a")" = "$(sed "s#^$O:#grep:#;s#/fd/[0-9]*#/fd/N#" <<< "$b")" ] || { bad=$((bad+1)); echo "DIFF $1"; diff <(echo "$a") <(echo "$b") | head -5 | cut -c1-150; }; }
g() { (exec -a grep $G "$@"); }
# A pipe must reach the original intact, even when a later option needs it.
c "g --exclude=t baz t <&-"
c "g --include=t --exclude-from=p baz t <&-"
c "g --exclude-from=p --include=t baz t"
c "g -rlE --exclude-from=<(echo t) '(\\bbaz\\b)\\1?' ."
c "echo t | g -rl --exclude-from=/dev/stdin -P 'baz' ."
for x in "" "-w "; do # -w goes to the original
  c "cat big | g $x-Fxf - all | md5sum"; c "cat big | g $x-Fxf /dev/stdin all | md5sum"; c "g $x-Fxf <(cat big) all | md5sum"; c "g $x-Ff <(head -c 1100000 big) all | md5sum"
  c "(echo foo; sleep .3; echo bar) | g $x-f - t"; c "g $x-f <(echo foo; sleep .3; echo bar) t"; c "cat p | g $x-f - - "; c "cat p | g $x-f - t -"; c "cat p | g $x-f /dev/stdin t -"; c "cat p | g $x-f - -f - t"; c "cat p | g $x-f /dev/stdin -f - t -"; c "cat p | g $x-f - -f /dev/stdin t"
  c "exec 9< <(cat p); g $x-f /dev/fd/9 -f /dev/fd/9 t"; c "g $x-f - t < p"; c "g $x-f - - < p"; c "g $x-f /dev/stdin - < p"; c "(read a; g $x-f - t) < p"; c "cat p | (g $x-f - t; cat)"; c "(sleep .2; echo bar) | g $x-f - -r ."
  c "g $x-f - t < /dev/null"; c "g $x-f /dev/null t"; c "g $x-f - t <&-"; c "mkfifo f 2>/dev/null; (cat p > f &) ; g $x-f f t; rm -f f"; c "cat p | g $x-f - -e baz t"; c "cat p | g $x-f - nofile t"; c "cat big | (g $x-q -Fxf - all; echo \$?)"
done
echo "$n compared, $bad differ"
echo "-- no room: with a file size limit ours may give up with 2, but never answer wrong"; for x in "" -w; do for a in "-f -" "-f /dev/stdin"; do out=$(ulimit -f 1; cat p big | (exec -a grep $O $x $a t) 2>&1); echo "$x $a: $? [$(echo "$out" | head -c 90 | tr '\n' '|')]"; done; done; echo "-- no memfd (3 files): $( (ulimit -n 3; cat p | $O -f - t) 2>&1 | head -2 | tr '\n' '|')"
