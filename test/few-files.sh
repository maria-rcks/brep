#!/bin/bash
# few-files.sh FOLDER: ours, from FOLDER, with few open files allowed, in a container that forbids threads a table of their
# own (`unshare`), as Docker does by default. A tree of 60 branches of 70 folders. Needs docker.
new=$(realpath "$1"); d=$(mktemp -d); trap 'rm -r "$d"' EXIT; chmod 755 "$d"
for i in $(seq 60); do p=$d/b$i; for _ in $(seq 70); do mkdir -p $p; echo foo > $p/f; p=$p/d; done; done
sudo docker run --rm -v "$new:/new:ro" -v "$d:/t:ro" debian:13 bash -c 'cd /t; export LC_ALL=C.UTF-8; bad=0
for t in "grep -r foo ." "grep -rc foo ." "find ." "find . -depth" "find . -size +0"; do want=$($t | md5sum); for n in 6 7 8 9 10 12 14 16 20 24 40 100 1024; do for i in 1 2 3 4; do
  got=$( (ulimit -n $n; /new/$t 2>&1) | md5sum); [ "$got" = "$want" ] || { bad=$((bad+1)); echo "DIFF $n files: $t"; }; done; done; done; echo "$bad of 260 differ"; [ $bad = 0 ]'
