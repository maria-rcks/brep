#!/bin/bash
# original.sh FOLDER: ours, from FOLDER, with everything that may lie where the original should be. It has to find an
# original that is there, say so and end with 127 when there is none, and never start itself without end. As root in a
# mount namespace of its own, so /usr/bin of the system stays as it is.
new=$(realpath "$1"); [ "${2:-}" = inside ] || exec sudo unshare -m bash "$0" "$new" inside
d=$(mktemp -d); mkdir "$d/up" "$d/work" "$d/other"; mount -t tmpfs none "$d/up"; mkdir "$d/up/u" "$d/up/w"
mount -t overlay overlay -o "lowerdir=/usr/bin,upperdir=$d/up/u,workdir=$d/up/w" /usr/bin || exit 1
cd /; bad=0; chmod 755 "$d" "$d/other"; nobody="setpriv --reuid 65534 --regid 65534 --clear-groups"
say() { if [ "$1" = 1 ]; then echo "ok   $2"; else echo "BAD  $2: exit $code: ${out:0:200}"; bad=1; fi; }
run() { out=$(BLOOD_TOOLS_OFF=1 timeout 5 "$@" 2>&1 < /dev/null); code=$?; }
none() { local w=$1; shift; run "$@"; say "$([ $code = 127 ] && [ "$(echo "$out" | wc -l)" = 1 ] && [[ $out == *"no original at /usr/bin/"* ]] && echo 1)" "$w"; }
found() { local w=$1; shift; run "$@"; say "$([ $code = 0 ] && [ "$out" = "$right" ] && echo 1)" "$w"; }
put() { rm -f "/usr/bin/$t"; cat > "/usr/bin/$t"; chmod "${1:-755}" "/usr/bin/$t"; }
for t in grep find; do
  o=$([ $t = grep ] && echo find || echo grep); arg=$([ $t = grep ] && echo "root /etc/passwd" || echo "/etc -maxdepth 0"); ours="$d/other/$t"
  cp "/usr/bin/$t" "$d/real-$t"; chmod 755 "$d/real-$t"; cp "$new/$t" "$ours"; right=$("$d/real-$t" $arg)
  # An original is there.
  found "$t, the original" "$ours" $arg
  put 711 < "$d/real-$t"; found "$t, an original that can't be read" $nobody "$ours" $arg
  put <<< $'#!/bin/bash\n# in place of a blood-tool, not brep\nexec '"$d/real-$t"' "$@"'; found "$t, behind a script" "$ours" $arg
  put <<< $'#!/bin/bash\n'"$d/real-$t"' "$@"; exit $?'; found "$t, behind a script that waits for it" "$ours" $arg
  put <<< $'#!/bin/bash\n[ -n "$INNER" ] && exec '"$d/real-$t"$' "$@"\nINNER=1 '"$ours"' "$@"'; found "$t, a script that comes back once" "$ours" $arg
  put < /usr/bin/printenv; run "$ours" BLOOD_TOOLS_ASKED; say "$([ $code = 1 ] && [ -z "$out" ] && echo 1)" "$t, no note for a plain original"
  run env BLOOD_TOOLS_ASKED="$t 1 3" "$ours" BLOOD_TOOLS_ASKED; say "$([ $code = 1 ] && [ -z "$out" ] && echo 1)" "$t, an old note is taken out"
  # None is there.
  rm /usr/bin/$t; none "$t, no original" "$ours" $arg
  put < "$new/$t"; none "$t in its place" /usr/bin/$t $arg; (cd /usr/bin; none "$t by a relative path" ./$t $arg; exit $bad) || bad=1
  none "$t, a second copy" "$ours" $arg; none "$t by name" env PATH=/usr/bin $t $arg
  ln -s /usr/bin/$t "$d/other/link-$t"; none "$t through a link" "$d/other/link-$t" $arg
  none "$t without /proc" unshare -m bash -c 'umount -l /proc; exec "$@"' _ "$ours" $arg
  strip /usr/bin/$t; none "$t, a stripped copy" "$ours" $arg
  objcopy -R .note.blood-tool /usr/bin/$t; head -c 1024 /usr/bin/$t | grep -q blood-tool 2> /dev/null; none "$t, a copy without its mark" "$ours" $arg
  put 711 < "$new/$t"; chmod 711 "$ours"; none "$t, a copy that can't be read" $nobody "$ours" $arg; chmod 755 "$ours"
  rm /usr/bin/$t; ln -s "$ours" /usr/bin/$t; none "$t, a link to it" "$ours" $arg
  put < "$new/$o"; none "$t, another tool of ours" "$ours" $arg
  put <<< "#!$d/other/$t"; none "$t, a script that it runs" "$ours" $arg
  put <<< $'#!/bin/bash\nexec '"$ours"' "$@"'; none "$t, a script that leads back" "$ours" $arg
  put <<< $'#!/bin/bash\n'"$ours"' "$@"; exit $?'; none "$t, a script that leads back as a child" "$ours" $arg
  if command -v qemu-x86_64 > /dev/null; then
    old() { run qemu-x86_64 -cpu Nehalem "$ours" $arg; }
    put < "$new/$t"; old; say "$([ $code = 127 ] && [[ $out == *"lacks AVX2"* ]] && echo 1)" "$t, no original, on an old processor"
    put < "$d/real-$t"; old; say "$([ $code = 0 ] && [ "$out" = "$right" ] && echo 1)" "$t, the original, on an old processor"
  else echo "skip $t on an old processor: no qemu-x86_64"; fi
  put < "$d/real-$t"
done
cd /; umount -l /usr/bin "$d/up"; rm -r "$d"; exit $bad
