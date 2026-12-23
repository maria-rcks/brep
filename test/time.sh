#!/bin/bash
# time.sh GREP FIND [GREP.OLD FIND.OLD]: times ours beside the originals, in turn, on made-up files in
# a new folder. Takes about half a minute. BIG=1 adds 250 MB of text, for a VM. TIMER is time.c, built.
set -eu
g=$(realpath "$1") f=$(realpath "$2") G=${3:-/usr/bin/grep} F=${4:-/usr/bin/find}
here=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
t=${TIMER:-$d/time}; [ -x "$t" ] || gcc -O2 -w -o "$t" "$here/time.c"
export LC_ALL=C.UTF-8 PATH=/usr/bin:/bin; cd "$d"
line() { awk -v n="$1" -v s="$2" 'BEGIN{srand(s);split("const return import function value index error string number await async export default class render state result",w," ");for(i=0;i<n;i++){l="";for(j=0;j<7;j++)l=l w[int(rand()*17)+1] (rand()<.3?"_":" ") int(rand()*99) " ";print l}}'; }
line 14 1 > small.ts; line 1200 2 > mid.ts; mkdir few many
for i in $(seq 40); do head -c 6000 mid.ts | tail -c $((i * 140)) > few/f$i.ts; done
for k in $(seq 60); do mkdir -p many/d$k/sub; done
line 24000 3 | split -l 20 -a 4 -d - many/part; i=0
line 24000 4 | split -l 20 -a 4 -d - many/more
for x in many/part* many/more*; do i=$((i + 1)); mv "$x" "many/d$((i % 60 + 1))/$([ $((i % 2)) = 0 ] && echo sub/)f$i.$([ $((i % 5)) = 0 ] && echo tsx || echo ts)"; done
echo needle_here >> small.ts; echo needle_here >> mid.ts; for x in few/f7.ts many/d3/f2.ts many/d9/sub/f1208.ts; do echo needle_here >> "$x"; done
echo "files: few $(ls few | wc -l), many $(find many -type f | wc -l); load $(cut -d' ' -f1 /proc/loadavg)"
run() { local n=$1; shift; "$t" "$n" "$@" | sed "s#$g#ours-grep#; s#$f#ours-find#"; }
run 300 /bin/true "$G -n needle_here small.ts" "$g -n needle_here small.ts" "$G -nE needle_[a-z]+|zzz_top mid.ts" "$g -nE needle_[a-z]+|zzz_top mid.ts" \
  "$G -rn needle_here few" "$g -rn needle_here few" "$F few -name *7.ts" "$f few -name *7.ts"
run 60 "$G -rn needle_here many" "$g -rn needle_here many" "$G -rnE needle_[a-z]+|zzz_top many" "$g -rnE needle_[a-z]+|zzz_top many" \
  "$G -rnE (await|async)_9[0-9] many" "$g -rnE (await|async)_9[0-9] many" "$F many -name *.tsx" "$f many -name *.tsx" "$F many -type f" "$f many -type f"
[ -z "${BIG:-}" ] && exit
mkdir big; line 700000 5 > all; split -l 1000 -a 4 -d all big/a; for c in b c d e; do cp -r big big.$c; done; mkdir huge; mv big big.? all huge/
run 10 "$G -rn needle_here huge" "$g -rn needle_here huge" "$G -rnE needle_[a-z]+|zzz_top huge" "$g -rnE needle_[a-z]+|zzz_top huge"
