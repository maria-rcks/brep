#!/bin/bash
# loops.sh FOLDER [ROOT]: folders mounted somewhere below themselves, where a walk without end or a -delete through the
# loop would do harm. Ours, from FOLDER, against the originals, in ROOT (/srv/deb) and in a mount namespace of its own.
new=$(realpath "$1") root=${2:-/srv/deb}
if [ "${3:-}" != in ]; then
  t=$(mktemp -d); for n in find grep; do sed "s#/bin/$n\x00#/nil/$n\x00#g" "$new/$n" > "$t/$n"; done; chmod -R a+rx "$t"; s=$(realpath "$0"); bad=0
  run() { sudo unshare -m bash -c 'mount --make-rprivate /; mount --rbind "$0" "$0"; mkdir -p "$0/tmp/ours"; mount --bind "$2" "$0/tmp/ours"; cp "$1" "$0/tmp/loops.sh"; chroot "$0" env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin bash /tmp/loops.sh "$3" "" in' "$root" "$s" "$1" "$2" 2>&1; }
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
cd /; umount -R $w; rmdir $w
