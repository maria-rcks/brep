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
  o=$([ $t = grep ] && echo find || echo grep); rm /usr/bin/$t; cp "$new/$o" /usr/bin/$t; try "$t, another tool of ours in its place" "$d/other/$t" $arg
  cp "$new/$t" /usr/bin/$t; strip /usr/bin/$t 2> /dev/null; try "$t, a stripped copy" "$d/other/$t" $arg
  rm /usr/bin/$t; printf '#!/bin/bash\n# starts a blood-tool\nexec %s "$@"\n' "$d/other/$t" > /usr/bin/$t; chmod 755 /usr/bin/$t; try "$t, a script that starts it" "$d/other/$t" $arg
  cp "$new/$t" /usr/bin/$t; chmod 711 /usr/bin/$t "$d/other/$t"; chmod 755 "$d" "$d/other"; try "$t, a copy that can't be read" setpriv --reuid 65534 --regid 65534 --clear-groups "$d/other/$t" $arg
  try "$t without /proc" unshare -m bash -c 'umount -l /proc; exec "$@"' _ "$d/other/$t" $arg
  if command -v qemu-x86_64 > /dev/null; then q=$(timeout 9 qemu-x86_64 -cpu Nehalem /usr/bin/$t $arg 2>&1); c=$?; [ $c = 127 ] && [[ $q == *"lacks AVX2"* ]] && echo "ok   $t on an old processor" || { echo "BAD  $t on an old processor: $c $q"; bad=1; }; else echo "skip $t on an old processor: no qemu-x86_64"; fi
done
cd /; umount -l /usr/bin "$d/up"; rm -r "$d"; exit $bad
