#!/bin/bash
# What grep and find say when their output can't be written, in order, against the original:
#   failed-output.sh REAL OURS, for example failed-output.sh /usr/bin/find ../dist/linux-x86_64/find
# Standard output is a full disk, closed, only readable, or a pipe nobody reads while SIGPIPE is
# ignored. Run it as a plain user, or no folder is unreadable. The pipe is a race: what fits into
# it before the reader is gone counts as written.
real=$1 ours=$2; tool=$(basename "$ours"); export LC_ALL=C.UTF-8; unset LANGUAGE
d=$(mktemp -d); trap 'chmod -R u+rwX "$d"; rm -r "$d"' EXIT; cd "$d" || exit 1
one() { # program, kind of output, arguments
  local v=$1 o=$2; shift 2
  case $o in
    full) "$v" "$@" > /dev/full; echo "exit $?" ;;
    closed) "$v" "$@" >&-; echo "exit $?" ;;
    readable) "$v" "$@" 1< /dev/null; echo "exit $?" ;;
    pipe) (trap '' PIPE; sleep 0.02; "$v" "$@" 2> e; echo "exit $?" >> e) | true; cat e ;;
  esac 2>&1 | sed "s#^$v:#$tool:#"
}
t() { for o in full closed readable pipe; do
  if [ "$(one "$real" $o "$@")" = "$(one "$ours" $o "$@")" ]; then ok=$((ok + 1)); else echo "DIFF $n files, $o: $tool $*"; diff <(one "$real" $o "$@") <(one "$ours" $o "$@") | head -6; fi
done; }
ok=0
for n in 3 100; do
  mkdir $n; cd $n || exit 1
  for i in 1 2 3; do mkdir -p big/d$i/no; for k in $(seq $n); do echo "foo some words $k" > big/d$i/some_longer_file_name_$k; done; chmod 0 big/d$i/no; done
  if [ "$tool" = find ]; then
    t big; t big -print0; t big -printf '%p\n'; t big -name nope; t big nofile; t nofile big/d1; t big/d1/some_longer_file_name_1
    t big -name '*_1' -print -quit; t big -print -exec true {} +; t big -ls
  else
    seq -f 'foo line %.0f' 3000 > long
    for a in -r -rn -rl -rc -rL -rq -rs; do t $a foo big; done; t -r nope big
    t foo nofile long; t foo long nofile; t -m2 foo long nofile; t --line-buffered foo long nofile; t -c foo nofile long nofile
  fi
  cd ..
done
echo "$ok same"
