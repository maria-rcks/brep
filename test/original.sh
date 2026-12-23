#!/bin/bash
# original.sh FOLDER: ours, from FOLDER, with everything that may lie where the original should be. It has to find an
# original that is there, say so and end with 127 when there is none, and never start itself without end. As root in a
# mount namespace of its own, so /usr/bin of the system stays as it is.
new=$(realpath "$1"); [ "${2:-}" = inside ] || exec sudo unshare -m bash "$0" "$new" inside
d=$(mktemp -d); mkdir "$d/up" "$d/work" "$d/other"; mount -t tmpfs none "$d/up"; mkdir "$d/up/u" "$d/up/w"
mount -t overlay overlay -o "lowerdir=/usr/bin,upperdir=$d/up/u,workdir=$d/up/w" /usr/bin || exit 1
cd /; bad=0; chmod 755 "$d" "$d/other"; nobody="setpriv --reuid 65534 --regid 65534 --clear-groups"
say() { if [ "$1" = 1 ]; then echo "ok   $2"; else echo "BAD  $2: exit $code: ${out:0:200}"; bad=1; fi; }
run() { out=$(BLOOD_TOOLS_OFF=1 timeout 15 "$@" 2>&1 < /dev/null); code=$?; }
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
  put <<< $'#!/bin/bash\n[ ${N:-0} -lt 300 ] && N=$((N + 1)) exec "$0" "$@"\nexec '"$d/real-$t"' "$@"'; found "$t, a script that starts itself 300 times first" "$ours" $arg
  put <<< $'#!/bin/bash\n# exec brep\n  #exec '"$ours"$' "$@"\nbreps=1 libbrep2=1\nexec '"$d/real-$t"' "$@"'; found "$t, a script that only mentions us" "$ours" $arg
  put <<< $'#!/bin/bash\nexec brep '"$t"' "$@"'; none "$t, a script that names brep" "$ours" $arg
  if [ $t = find ]; then # Calls inside each other are no circle, however deep.
    put <<< $'#!/bin/bash\nexec '"$d/real-$t"' "$@"'; right_was=$right; right=$("$d/real-$t" /etc -maxdepth 0 -exec echo {} \;)
    # Each call is part of the words of the one around it. Its `;` is written as E and a number until its turn.
    words=("$ours" /etc -maxdepth 0)
    for k in 1 2 3 4 5 6 7 8 9 10 11 12; do words=("$ours" /etc -maxdepth 0 -exec sh -c 'for a do shift; [ "$a" = E'$((k - 1))' ] && a=";"; set -- "$@" "$a"; done; exec "$@"' _ "${words[@]}" E$k); done
    words[-1]=";"
    found "find, twelve inside each other behind a script" "${words[@]}"; right=$right_was
  fi
  put < /usr/bin/env; run env -i BLOOD_TOOLS_OFF=yes "$ours"; say "$([ $code = 0 ] && [ "$out" = BLOOD_TOOLS_OFF=yes ] && echo 1)" "$t, the original gets no other environment"
  put < /usr/bin/cat; cat > "$d/slack.py" <<< $'import ctypes,subprocess,sys,time\nc=ctypes.CDLL(None)\nS=[1,16,1000,3216,4000,4095,13300,50000,53216,53300,54095,1003500]\nwrong=set()\nfor r in range(5):\n for k in range(9):\n  for s in S:\n   o=subprocess.run([sys.argv[1],"/proc/self/timerslack_ns"],capture_output=True,preexec_fn=lambda:c.prctl(29,ctypes.c_ulong(s),0,0,0)).stdout\n   if o!=b"%d\\n"%s: wrong.add((s,o))\n time.sleep(.9)\nprint(sorted(wrong) or "right")'
  run python3 "$d/slack.py" "$ours"
  say "$([ "$out" = right ] && echo 1)" "$t, a plain original keeps the caller's timer slack, whatever it is"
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
  if command -v upx > /dev/null; then upx -qq -o "$d/packed-$t" "$new/$t" > /dev/null; put < "$d/packed-$t"; none "$t, a packed copy" "$ours" $arg; else echo "skip $t, a packed copy: no upx"; fi
  put < "$new/$o"; none "$t, another tool of ours" "$ours" $arg
  put <<< "#!$d/other/$t"; none "$t, a script that it runs" "$ours" $arg
  put <<< $'#!/bin/bash\nexec '"$ours"' "$@"'; none "$t, a script that leads back" "$ours" $arg
  put <<< $'#!/bin/bash\n'"$ours"' "$@"; exit $?'; none "$t, a script that leads back as a child" "$ours" $arg
  put <<< $'#!/bin/bash\nexec env -i BLOOD_TOOLS_OFF=1 '"$ours"' "$@"'; none "$t, a script that leads back with an empty environment" "$ours" $arg
  put <<< $'#!/bin/bash\nexec setsid -w '"$ours"' "$@" one more'; none "$t, a script that leads back with more words" "$ours" $arg
  if command -v qemu-x86_64 > /dev/null; then
    old() { run qemu-x86_64 -cpu Nehalem "$ours" $arg; }
    put < "$new/$t"; old; say "$([ $code = 127 ] && [[ $out == *"lacks AVX2"* ]] && echo 1)" "$t, no original, on an old processor"
    put < "$d/real-$t"; old; say "$([ $code = 0 ] && [ "$out" = "$right" ] && echo 1)" "$t, the original, on an old processor"
  else echo "skip $t on an old processor: no qemu-x86_64"; fi
  put < "$d/real-$t"
done
cd /; umount -l /usr/bin "$d/up"; rm -r "$d"; exit $bad
