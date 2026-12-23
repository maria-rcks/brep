#!/bin/bash
# suites.sh GREP FIND: GNU's own tests for grep 3.11 and findutils 4.10.0, run on the originals and on
# ours, side by side. Fetches and builds their sources in /srv/deb/tmp/suites, so run setup.sh first.
set -eu
g=$(realpath "$1") f=$(realpath "$2"); root=/srv/deb; s=$root/tmp/suites; u=$(id -u):$(id -g)
in_root() { sudo chroot --userspec="$u" $root env -i HOME=/tmp PATH=/usr/bin:/bin LC_ALL=C.UTF-8 bash -c "$1"; }
mkdir -p "$s/src" "$root/tmp/gnu"
get() { [ -d "$s/src/$1-$2" ] || { curl -fsSL --retry 3 "https://ftp.gnu.org/gnu/$1/$1-$2.tar.xz" | tar xJ -C "$s/src"; in_root "cd /tmp/suites/src/$1-$2 && ./configure -q >/dev/null 2>&1 && make -j$(($(nproc) / 2)) >/dev/null 2>&1"; }; }
get grep 3.11 & a=$!; get findutils 4.10.0 & b=$!; wait $a; wait $b
cp "$s/src/grep-3.11/src/grep" "$s/src/findutils-4.10.0/find/find" "$root/tmp/gnu/"
# What ours hands over has to reach the same original: a path of the same length.
for t in "grep:$g" "find:$f"; do n=${t%%:*}; sed "s#/usr/bin/$n\x00#/tmp/gnu/$n\x00#g" "${t#*:}" > "$s/bin-$n"; chmod 755 "$s/bin-$n"; done
part() { # original|ours, name, tree, command
  local d=$s/$1-$2; rm -rf "$d"; cp -a "$s/src/$3" "$d"; [ "$1" = original ] || case $3 in grep*) cp "$s/bin-grep" "$d/src/grep" ;; *) cp "$s/bin-find" "$d/find/find" ;; esac
  in_root "cd /tmp/suites/$1-$2 && $4" > "$s/$1-$2.log" 2>&1 || true
}
for w in original ours; do
  part $w grep grep-3.11 'cd tests && make -j4 check' &
  part $w shell findutils-4.10.0 'make -j4 check SUBDIRS=.' &
  # sv-bug-24169 stops the whole run, for the original too.
  part $w find findutils-4.10.0 'cd find/testsuite && rm -f find.gnu/sv-bug-24169.exp && d=$PWD && runtest --tool find --srcdir . FTSFIND=${d%/testsuite}/find' &
done
wait; bad=0
for p in grep shell find; do
  for w in original ours; do grep -hE '^(PASS|FAIL|SKIP|XFAIL|XPASS|ERROR|UNRESOLVED)|^# of ' "$s/$w-$p.log" | sort > "$s/$w-$p.txt" || true; done
  if [ -s "$s/ours-$p.txt" ] && cmp -s "$s/original-$p.txt" "$s/ours-$p.txt"; then echo "$p: the same, $(cut -d: -f1 "$s/ours-$p.txt" | sort | uniq -c | tr -s ' \n\t' ' ')"
  else echo "$p: DIFFERS"; diff "$s/original-$p.txt" "$s/ours-$p.txt" | head; bad=1; fi
done
exit $bad
