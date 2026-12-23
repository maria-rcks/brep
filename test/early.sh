#!/bin/bash
# early.sh REAL_FIND REAL_GREP FOLDER: how much of a tree is walked when the reader leaves after one line, and after how
# many bytes the first output comes, for the forms that ours, from FOLDER, answers. Needs strace.
export LC_ALL=C.UTF-8; declare -A R=([find]=$1 [grep]=$2); new=$(realpath "$3"); d=$(mktemp -d -p /dev/shm); trap 'rm -rf "$d"' EXIT; cd "$d" || exit 1; bad=0
for i in $(seq 40); do for k in $(seq 40); do mkdir -p t/d$i/e$k; done; done; for p in t/d*/e*; do (cd $p; for x in 1 2 3 4 5 6 7 8 9 10 11 12; do echo "foo $x" > file-$x.txt; done); done
all=$(find t -type d | wc -l)
walked() { local out=$1; shift; strace -f -qq --seccomp-bpf -o "$out" -e trace=getdents64,write "$@" 2> /dev/null | head -n 1 > /dev/null; echo $(($(grep -c 'getdents64(' "$out") / 2)); }
soon() { local best=999999999 s e; for _ in 1 2 3 4 5 6 7; do s=$(date +%s%N); "$@" 2> /dev/null | head -n 1 > /dev/null; e=$((($(date +%s%N) - s) / 1000)); [ $e -lt $best ] && best=$e; done; echo $best; }
first() { grep -m 1 'write(1, ' "$1" | grep -oE '[0-9]+(\)| <unf).*$' | grep -oE '^[0-9]+'; }
while read -r a; do set -f; set -- $a; t=$1; shift; r=$(walked a "${R[$t]}" "$@"); o=$(walked b "$new/$t" "$@"); c=$(walked c taskset -c 0 "$new/$t" "$@"); set +f
  # Several threads run ahead of what is printed. That may cost no time: then they have to be done as soon as the original.
  set -f; m=$(soon "${R[$t]}" "$@"); w=$(soon "$new/$t" "$@"); set +f
  if [ $w -le $((m * 3 / 2 + 3000)) ] && [ $c -le $((r + all / 20)) ] && [ "$(first b)" -le 4200 ]; then s=ok; else s=BAD; bad=1; fi
  echo "$s   $a: folders walked, of $all: the original $r, ours $o, on one core $c; done after $m, $w µs; first output after $(first a), $(first b) bytes"
done <<< "find t
find t -type f
find t -name *9.txt
find t -depth
find t -depth -name *.txt
find t -print0
find t -printf %p\\n
find t -size -9 -print
find t -mindepth 2 -print
grep -r foo t
grep -rn foo t
grep -rl foo t
grep -rc foo t
grep -rn -C1 foo t
grep -rno f[o]* t
grep -rh --include=*.txt foo t
grep -r --color=always foo t"
exit $bad
