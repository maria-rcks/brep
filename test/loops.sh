#!/bin/bash
# loops.sh FOLDER [ROOT]: folders mounted somewhere below themselves, where a walk without end or a -delete through the
# loop would do harm, and one that doesn't say what a file is. Ours, from FOLDER, against the originals, in ROOT (/srv/deb)
# and in a mount namespace of its own.
new=$(realpath "$1") root=${2:-/srv/deb}
if [ "${3:-}" != in ]; then
  t=$(mktemp -d); for n in find grep; do sed "s#/bin/$n\x00#/nil/$n\x00#g" "$new/$n" > "$t/$n"; done; chmod -R a+rx "$t"; s=$(realpath "$0"); bad=0
  run() { sudo unshare -m bash -c 'mount --make-rprivate /; mount --rbind "$0" "$0"; mkdir -p "$0/tmp/ours"; mount --bind "$2" "$0/tmp/ours"; cp "$1" "$0/tmp/loops.sh"; rm -f "$0/tmp/no-types"; truncate -s 16M "$0/tmp/no-types"; mkfs.ext4 -q -O ^filetype "$0/tmp/no-types"; chroot "$0" env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin bash /tmp/loops.sh "$3" "" in' "$root" "$s" "$1" "$2" 2>&1; }
  run "$t" /usr/bin > "$t/real"; for d in "$t" "$new"; do run "$d" /tmp/ours > "$t/out"; diff "$t/real" "$t/out" > "$t/diff" && echo "ok   ${d/#$t/without an original}" || { echo "BAD  $d"; head -20 "$t/diff"; bad=1; }; done
  rm -r "$t"; exit $bad
fi
F=$1/find G=$1/grep; for n in F G; do [ -x "${!n}.real" ] && declare $n="${!n}.real"; done
export LC_ALL=C.UTF-8; w=$(mktemp -d); mount -t tmpfs none $w; cd $w; f(){ (exec -a find $F "$@"); }; g(){ (exec -a grep $G "$@"); }
new(){ cd /; umount -R $w/t/a/m $w/t/x/n $w/t/other 2>/dev/null; cd $w; rm -rf --one-file-system t o; mkdir -p t/a/m t/x/n t/other o/deep; echo foo > t/precious; echo foo > t/a/f; echo foo > t/x/n/under; echo foo > o/deep/g; mount --bind t t/a/m; mount --bind t/x t/x/n; mount --bind o t/other; }
t(){ echo "\$ $*"; "$@" 2>&1 < /dev/null | sort; echo "= ${PIPESTATUS[0]}, left $(ls t t/a t/x o/deep 2>/dev/null | wc -l)"; }
new; t f t; t f t -depth; t f t -name m; t f t -maxdepth 2; t f t -maxdepth 1; t f t -mindepth 2; t f t -name a -prune -o -print; t f t -name m -prune -o -print; t f t/; t f ./t/a/; t f t/a/m; t f t/x -type d; t f . -name f; t f t -path 't/a/m/*' -print; t f t -name m -quit; t f t t/a
t f t -path 't/a/m/*' -delete; new; t f t -type f -delete; new; t f t -name '*' -exec echo {} \; ; t f t -type f -exec rm {} +; new; t f t -depth -execdir echo {} \; ; t f t -delete; new
t g -r foo t; t g -rs foo t; t g -rl foo t; t g -rc foo .; t g -rq nope t; t g -rh nope t/a; t g -r foo t/a/m
# ext4 that doesn't say what a file is, with a folder that may be read but not entered, for somebody who isn't root.
u(){ local n=$1 p=$F; [ $n = find ] || p=$G; shift; setpriv --reuid=65534 --regid=65534 --clear-groups bash -c 'exec -a "$0" "$@"' "$n" "$p" "$@"; }
mkdir e; mount -o loop /tmp/no-types e 2> /dev/null || echo "no ext4 here"; mkdir -p e/t/a e/t/r/sub; for x in a/f r/f r/c.c r/sub/g; do echo foo > e/t/$x; done; ln -s f e/t/r/l; chmod 444 e/t/r; chmod 755 $w; cd e
for a in "" "-type f" "-name *.c" "-size -9 -print" "-maxdepth 1" "-mindepth 2 -type d" "-name f -prune -o -print"; do set -f; t u find t $a; set +f; done; for a in -r -rc -rs "-r --include=*.c" "-r --exclude-dir=sub"; do set -f; t u grep $a foo t; set +f; done; cd ..; umount e; rm /tmp/no-types
cd /; umount -R $w; rmdir $w
