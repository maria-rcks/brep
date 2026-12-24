#!/bin/bash
# slow.sh REAL OURS: one endless line, a file that grows while it is read, zero bytes in a pipe, and little memory. Same
# answers, and in no case much slower than the original.
real=$1 ours=$2; export LC_ALL=C.UTF-8; d=$(mktemp -d -p /dev/shm); trap 'rm -rf "$d"' EXIT; cd "$d" || exit 1; bad=0
python3 - <<'P'
import random
r = random.Random(3); u = ''.join('{"id":%d,"name":"n%d","foo":[1,2]},' % (r.randrange(10**6), r.randrange(10**6)) for _ in range(30000)).encode()
for n in (6, 50, 100): open('line%d' % n, 'wb').write((u * (n * 10**6 // len(u) + 1))[:n * 10**6])
open('add', 'wb').write(b'2026 some log line without it\n' * 1400000); open('zero', 'wb').write(b'a line with foo in it\n' * 400000 + b'\0\n' + b'foo end\n' * 9000); open('empty', 'wb').write(b'\n' * 2000000)
P
cat add add add > log
judge() { # NAME REAL-MS OURS-MS SAME
  if [ "$4" = same ] && [ $3 -le $(($2 * 3 / 2 + 60)) ]; then echo "ok   $1: the original $2 ms, ours $3"; else echo "BAD  $1: the original $2 ms, ours $3, $4"; bad=1; fi; }
both() { local n=$1 t=() i; shift; for g in "$real" "$ours"; do best=999999; for i in 1 2 3; do s=$(date +%s%N); G=$g bash -c "$1" > "out-${#t[@]}" 2>&1; e=$((($(date +%s%N) - s) / 1000000)); [ $e -lt $best ] && best=$e; done; sed -i "s#$g#grep#g" "out-${#t[@]}"; t+=($best); done; judge "$n" ${t[0]} ${t[1]} "$(cmp -s out-0 out-1 && echo same || echo different)"; }
for n in 6 50 100; do both "$n MB in one line, -c" "\$G -c foo line$n"; both "$n MB in one line, no hit" "\$G nothere line$n"; both "$n MB in one line, on one core" "taskset -c 0 \$G -c foo line$n"; done
both "50 MB in one line, -o" "\$G -o foo line50 | tail -n 3"; both "50 MB in one line, from a pipe" "cat line50 | \$G -c foo"
both "a zero byte late in a pipe" "cat zero | \$G foo"; both "a zero byte late in a file" "\$G foo < zero"; both "a zero byte late in a pipe, -n -C1" "cat zero | \$G -n -C1 foo"
sleep 300 & held=$!; both "files that the kernel gives out in pieces" "cd /proc/$held && \$G -r Size: --include=smaps ."; kill $held
# A disk with a bad block in a large and in a small file: the lines before it, the message once, and nothing from behind it. The
# kernel may refuse up to 128 KB around the block.
if sudo -n true 2> /dev/null && command -v dmsetup mkfs.ext4 filefrag > /dev/null; then
  dd if=/dev/zero of=disk bs=1M count=40 status=none; mkfs.ext4 -q -b 4096 disk; mkdir m; dev=$(sudo losetup -f --show disk); name=brep-bad-$$; sudo mount "$dev" m; sudo chown "$(id -u)" m; mkdir m/d
  seq -f 'foo %.0f' 700000 > m/d/large; seq -f 'foo %.0f' 9000 > m/d/small; cp m/d/large m/d/small .; sync
  first() { sudo filefrag -b4096 -v "m/d/$1" | awk '$1=="0:"{gsub(/\./,"",$4); print $4}'; }; printf '%s\n' $((($(first large) + 700) * 8)) $((($(first small) + 8) * 8)) | sort -n > bad; sudo umount m; end=$(sudo blockdev --getsz "$dev")
  { at=0; while read -r b; do echo "$at $((b - at)) linear $dev $at"; echo "$b 8 error"; at=$((b + 8)); done < bad; echo "$at $((end - at)) linear $dev $at"; } | sudo dmsetup create "$name"; sudo mount -o ro "/dev/mapper/$name" m
  for f in "large 700" "small 8"; do set -- $f; for o in "-h" "-rh" "-hn" "-rhn --include=$1"; do
    sudo sh -c 'echo 3 > /proc/sys/vm/drop_caches'; (cd m/d && "$ours" $o foo $1) > got 2> why; code=$?; head -c $(($2 * 4096)) $1 | grep foo | head -n -1 > want; case $o in *n*) grep -n foo want > w2; mv w2 want;; esac
    n=$(wc -l < got); cmp -s got <(head -n "$n" want) && [ $n -ge $(($(wc -l < want) - ($2 > 100 ? 14000 : 0))) ] && [ $code = 2 ] && [ "$(grep -c 'Input/output error' why)" = 1 ] && echo "ok   $o on a bad disk, $1" || { echo "BAD  $o on a bad disk, $1: $(wc -l < got) lines of $(wc -l < want), exit $code, $(head -c 200 why)"; bad=1; }; done; done
  sudo umount m; sudo dmsetup remove "$name"; sudo losetup -d "$dev"
else echo "skip the bad disk: no sudo, dmsetup or ext4"; fi
both "little memory, context" "ulimit -v 150000; \$G -C 2 '' empty"; both "little memory, many hits" "ulimit -v 150000; \$G -n '' empty"
t=(); for g in "$real" "$ours"; do cp log grows; t+=($(python3 - "$g" "out-${#t[@]}" <<'P'
import subprocess, sys, time
d = open('add', 'rb').read(); s = time.time(); p = subprocess.Popen([sys.argv[1], '-c', 'log'], stdin=open('grows', 'rb'), stdout=open(sys.argv[2], 'wb')); time.sleep(.002); open('grows', 'ab').write(d); p.wait(); print(int((time.time() - s) * 1000))
P
)); done; [ $(cat out-1) -ge 4200000 ] && [ $(cat out-1) -le 5600000 ]; judge "a file grows by 42 MB while it is read" ${t[0]} ${t[1]} "$([ $? = 0 ] && echo same || echo different)"
exit $bad
