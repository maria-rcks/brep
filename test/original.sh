#!/bin/bash
# original.sh FOLDER: ours, from FOLDER, where the original should be. It must say so and end with 127, and never
# start itself. As root in a mount namespace of its own, so /usr/bin of the system stays as it is.
new=$(realpath "$1"); [ "${2:-}" = inside ] || exec sudo unshare -m bash "$0" "$new" inside
d=$(mktemp -d); mkdir "$d/up" "$d/work" "$d/other"; mount -t tmpfs none "$d/up"; mkdir "$d/up/u" "$d/up/w"
mount -t overlay overlay -o "lowerdir=/usr/bin,upperdir=$d/up/u,workdir=$d/up/w" /usr/bin || exit 1
bad=0
try() { # what, program, arguments
  local what=$1 out code; shift; out=$(BLOOD_TOOLS_OFF=1 timeout 3 "$@" 2>&1 < /dev/null); code=$?
  if [ $code = 127 ] && [ "$(echo "$out" | wc -l)" = 1 ] && [[ $out == *"no original at /usr/bin/"* ]]; then echo "ok   $what"; else echo "BAD  $what: exit $code: ${out:0:200}"; bad=1; fi
}
for t in grep find; do
  arg=$([ $t = grep ] && echo "root /etc/passwd" || echo "/etc -maxdepth 0")
  cp "$new/$t" "$d/other/$t"
  rm /usr/bin/$t; try "$t, no original" "$d/other/$t" $arg
  cp "$new/$t" /usr/bin/$t; try "$t in its place" /usr/bin/$t $arg; (cd /usr/bin; try "$t by a relative path" ./$t $arg)
  try "$t, a second copy" "$d/other/$t" $arg; try "$t by name" env PATH=/usr/bin $t $arg
  ln -s /usr/bin/$t "$d/other/link-$t"; try "$t through a link" "$d/other/link-$t" $arg
  rm /usr/bin/$t; ln -s "$d/other/$t" /usr/bin/$t; try "$t, the original's place is a link to it" "$d/other/$t" $arg
done
cd /; umount -l /usr/bin "$d/up"; rm -r "$d"; exit $bad
