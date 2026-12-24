#!/bin/bash
# stops.sh REAL OURS: find is stopped while it deletes, by a reader that leaves or by a signal. As many files have to be left
# as with the original, and the record has to go as far as the deletions. Also how soon the first line comes.
real=$1; export LC_ALL=C.UTF-8; d=$(mktemp -d -p /dev/shm); trap 'rm -rf "$d"' EXIT; ours=$d/find; sed 's#/bin/find\x00#/nil/find\x00#g' "$2" > "$ours"; chmod 755 "$ours"; bad=0; cd "$d" || exit 1
# Never may ours delete more than the original.
say() { if [ "$2" -ge "$1" ]; then echo "ok   $3: the original $1, ours $2"; else echo "BAD  $3: the original $1, ours $2"; bad=1; fi; }
fill() { rm -rf t; mkdir t; (cd t; seq -f "$1%06g" "$2" | xargs touch); }
left() { ls t | wc -l; }
for n in 400 3000 20000; do for a in "-print -delete" "-print0 -delete" "-printf %f\\n -delete" "-delete -print" "-print -exec rm {} ;" "-print -exec rm {} +" "-print -execdir rm {} ;" "-delete -printf %p%s\\n"; do
  { [ $n = 20000 ] && [[ $a == *';' ]]; } || { [ $n = 400 ] && [[ $a == *+ ]]; } && continue
  set -f; r=(); for f in "$real" "$ours"; do fill a-longer-name- $n; (exec -a find "$f" t -type f $a 2> /dev/null) | head -n 1 > /dev/null; r+=("$(left)"); done; set +f; say "${r[@]}" "$n files, $a, left when the reader leaves"
done; done
# Without any output nobody can miss it, and all goes, as with the original.
for a in "-delete" "-exec rm {} ;"; do fill x 300; set -f; "$ours" t -type f $a | true; set +f; [ $(left) = 0 ] && echo "ok   $a into a pipe that nobody reads" || { echo "BAD  $a into a pipe that nobody reads: $(left) left"; bad=1; }; done
# The reader leaves while nothing is waiting to be written.
fill k 30; "$ours" t -type f -print -exec sh -c 'sleep .02; rm "$1"' _ {} \; | head -n 1 > /dev/null; [ $(left) -ge 27 ] && echo "ok   ends before the next program: $(left) of 30 left" || { echo "BAD  ends before the next program: $(left) of 30 left"; bad=1; }
# A signal: what is gone must be in the record, but for the last block.
for a in "-print -delete" "-print -exec true ;"; do for f in "$real" "$ours"; do
  fill k 60000; : > log; "$f" t -type f $a > log 2> /dev/null & p=$!; for _ in $(seq 400); do [ -s log ] && break; sleep .005; done; kill -TERM $p 2> /dev/null; wait $p 2> /dev/null
  gone=$((60000 - $(left))); told=$(grep -ac . log); if [ $told -gt 0 ] && [ $((gone - told)) -le $([ "$f" = "$ours" ] && echo 1 || echo 700) ]; then echo "ok   TERM during $a: $gone gone, $told in the record"; else echo "BAD  TERM during $a, ${f##*/}: $gone gone, $told in the record"; bad=1; fi
done; done
# The output fails while the reader is still there. GNU find deletes all the same; ours must not.
for a in "-print -delete" "-delete -print" "-print -exec rm {} +" "-print -exec rm {} ;" "-print -execdir rm {} ;" "-ls -delete"; do
  fill a-longer-name- 3000; set -f; "$ours" t -type f $a > /dev/full 2> e; c=$?; n=$(left); { [ $c = 1 ] && [ $n -ge 2999 ]; } || { [[ $a == -ls* ]] && [ $n = 3000 ]; } || { [[ $a == *+ ]] && [ $n = 3000 ]; } && echo "ok   full disk, $a: $n left, exit $c" || { echo "BAD  full disk, $a: $n left, exit $c, $(head -c 200 e)"; bad=1; }
  fill a-longer-name- 3000; (trap '' PIPE; "$ours" t -type f $a 2> e) | head -n 1 > /dev/null; n=$(left); [ $n -gt 2000 ] && echo "ok   signal for pipes ignored, $a: $n left" || { echo "BAD  signal for pipes ignored, $a: $n left"; bad=1; }
  "$ours" t -type f $a >&- 2> e; [ $(left) -ge $((n - 1)) ] && echo "ok   output closed, $a" || { echo "BAD  output closed, $a: $n -> $(left)"; bad=1; }; set +f
done
mkdir -p big; for i in $(seq 100); do mkdir big/d$i; (cd big/d$i; seq 1500 | xargs touch); done
for a in "-depth -print" "-print" "-type f -name *9"; do for c in "" "taskset -c 0"; do set -f; s=$(date +%s%N); $c "$ours" big $a | head -n 1 > /dev/null; set +f; t=$((($(date +%s%N) - s) / 1000000)); [ $t -lt 40 ] && echo "ok   $c find big $a | head -n 1: $t ms" || { echo "BAD  $c find big $a | head -n 1: $t ms"; bad=1; }; done; done
exit $bad
