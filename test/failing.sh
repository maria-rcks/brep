#!/bin/bash
# failing.sh OURS: one call to the kernel fails, each in turn, while find deletes. No folder that should stay may go.
# Needs strace.
export LC_ALL=C.UTF-8; d=$(mktemp -d -p /dev/shm); trap 'rm -rf "$d"' EXIT; f=$d/find; sed 's#/bin/find\x00#/nil/find\x00#g' "$1" > "$f"; chmod 755 "$f"; cd "$d" || exit 1; bad=0 n=0
for c in "newfstatat EIO" "newfstatat ENOMEM" "newfstatat EACCES" "fstat EIO" "openat EIO" "openat ENOMEM" "getdents64 EIO" "unlinkat EIO" "unlinkat EBUSY" "fchdir EIO"; do set -- $c
  for w in $(seq 14); do for a in "! -type d -exec rm -rf {} +" "! -type d -exec rm -rf {} ;" "-type f -name old* -delete" "-name old* ! -type d -execdir rm -rf {} ;" "! -type d ! -name keep* -delete"; do
    rm -rf t; mkdir -p t/dir/sub t/dir2/sub t/old-dir/sub; for p in t/dir/keep t/dir/sub/keep t/dir2/sub/keep2 t/old-dir/sub/keep; do echo k > $p; done; echo o > t/old1; echo o > t/dir/old2
    set -f; strace -f -qq -o /dev/null -e trace=$1 -e inject=$1:error=$2:when=$w "$f" t $a > /dev/null 2>&1; set +f; n=$((n + 1))
    [ -d t/dir/sub ] && [ -d t/dir2/sub ] && [ -d t/old-dir/sub ] || { echo "BAD  $1 $2, call $w: a folder is gone: find t $a"; bad=$((bad + 1)); }
    case $a in *keep*|*old*) [ $(find t -name 'keep*' | wc -l) = 4 ] || { echo "BAD  $1 $2, call $w: a kept file is gone: find t $a"; bad=$((bad + 1)); };; esac
  done; done; done; echo "$n runs, $bad bad"; [ $bad = 0 ]
