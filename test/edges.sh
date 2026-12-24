#!/bin/bash
# edges.sh REAL_FIND REAL_GREP FOLDER: what surrounds a call: signals the caller ignores, questions that can't be asked, paths and
# names too long for a call, folders that a program moves away, ranges in `[...]`, failed output. Ours, from FOLDER and
# without an original, has to do as the originals, or say that it can't. Then threads that can't start (needs strace).
if [ "$3" != in ]; then
  t=$(mktemp -d); chmod 755 $t; for n in find grep; do sed "s#/bin/$n\x00#/nil/$n\x00#g" "$3/$n" > $t/$n; done; chmod 755 $t/*; bad=0
  (bash "$0" "$1" "$2" in | sed "s#$1#F#g; s#$2#grep#g" > $t/a) & (bash "$0" $t/find $t/grep in | sed "s#$t/find#F#g; s#$t/grep#grep#g" > $t/b) & wait
  diff $t/a $t/b | grep "^>" | grep -v "can't do this itself" > $t/d; if [ -s $t/d ]; then bad=1; cut -c1-300 $t/d; fi; echo "$(wc -l < $t/a) lines compared, $(wc -l < $t/d) differ"
  if command -v strace > /dev/null; then
    mkdir $t/t; for i in $(seq 60); do mkdir -p $t/t/d$i/e; for k in 1 2 3 4 5 6 7 8; do echo foo > $t/t/d$i/e/f$k; done; done
    for c in "$t/find $t/t -type f" "$t/grep -r foo $t/t"; do for w in 1 2 3 1+; do n=$(timeout 9 strace -f -qq -o /dev/null -e trace=clone,clone3 -e inject=clone,clone3:error=EAGAIN:when=$w $c 2> /dev/null | wc -l); [ $n = 480 ] || { echo "BAD  ${c%% *}, thread $w can't start: $n of 480 lines"; bad=1; }; done; done
    # One folder that is gone when it is looked at costs only what it holds, and that is said.
    rm -rf $t/t; for i in 1 2 3 4 5 6; do mkdir -p $t/t/d$i/e; echo foo > $t/t/d$i/e/f; done
    for c in "$t/find $t/t -type f" "$t/find $t/t -name f -size +0" "$t/grep -r foo $t/t"; do for w in 2 3 4 5; do for how in openat2:error=ENOSYS:when=1+ openat2:error=ENOENT:when=$((w - 1)); do
      n=$(timeout 9 strace -f -qq -o /dev/null -e trace=lstat,openat2 -e inject=lstat:error=ENOENT:when=$w -e inject=$how $c 2> $t/why | wc -l); [ $n -ge 5 ] && { [ $n = 6 ] || [ -s $t/why ]; } || { echo "BAD  $(basename ${c%% *}), look $w at a folder fails: $n lines of 6"; bad=1; }; done; done; done
  else echo "skip the threads: no strace"; fi
  rm -rf $t; exit $bad
fi
F=$1 G=$2
export LC_ALL=C.UTF-8; w=$(mktemp -d -p /dev/shm); cd $w; f() { (exec -a find $F "$@"); }; g() { (exec -a grep $G "$@"); }
new() { cd $w; rm -rf t out; mkdir -p t/s out; echo a > t/a; echo b > t/b; echo c > t/s/c; }
t() { local o; o=$(eval "$1" 2>&1 < /dev/null); echo "$1 => $? [$(echo "$o" | tr '\n' '|')] left $(cd $w; find t -type f 2>/dev/null | wc -l)" | sed -E 's/(d{100,}[/]?)+/LONG/g; s/n{200,}/NNN/g' | cut -c1-420; }
echo "## SIGCHLD"; for a in "-exec false \\; -delete" "-exec true \\; -print" "-execdir false \\; -delete" "-ok false \\; -delete" "-exec grep SigIgn /proc/self/status \\; -quit" "-exec false {} +" "-exec false {} + -delete"; do new; o=$(yes | bash -c "trap '' CHLD; exec -a find $F t -type f $a" 2>&1); echo "$a => $? [$(echo "$o" | tr '\n' '|')] left $(find t -type f | wc -l)"; done; new; bash -c "trap '' CHLD PIPE INT; exec -a find $F t -name a -exec grep Sig[BI] /proc/self/status \\;"
echo "## -ok prompt"; for to in "2>/dev/full" "2>&-" "2>/dev/full >/dev/null"; do for a in "-ok rm {} \\;" "-okdir rm {} \\;" "-print -ok rm {} \\;" "-name a -ok rm {} \\; -o -print" "-type d -print -o -ok rm {} \\;"; do new; o=$(eval "yes | f t -type f $a $to"); echo "$a $to => ${PIPESTATUS[1]} $? [$(echo "$o" | tr '\n' '|')] left $(find t -type f | wc -l)"; done; done
echo "## ranges"; for p in 'a-z-a' 'a-z-9' 'a-z-z' 'a-z-' 'a-a-z' 'a--' '--a' '--' '---' 'a-z-A-Z' 'a-c-e-g' '+--' '+--/' 'a-c--' '[:digit:]-z' '[:digit:]-' 'a-[:digit:]' '[.a.]-c' '[.a.]-c-e' '[=a=]-c' 'a-[=c=]' 'a-[.c.]' 'a-[.c.]-e' ']-a' ']-a-z' '^a-z-a' '^-a' '^--a' 'z-a' 'a-\]' '0-9-x' 'é-ü-z' 'a-b-' 'x0-9-' '%--' '[.-.]-a' 'a-[.-.]'; do for o in "" -E -i -o; do printf 'x5a-\nZZ\n]q\n+,-./\né\n' | (g $o "[$p]" > o 2> e; echo -n "$? $(cat o e | tr '\n' '|') ; "); done; echo "<- [$p]"; done
echo "## long start path"; cd $w; rm -rf t; mkdir t; cd t; n=$(printf 'd%.0s' $(seq 250)); for i in $(seq 20); do mkdir $n; cd $n; : > f; done; cd $w; s=t$(for i in $(seq 18); do printf "/$n"; done); s16=t$(for i in $(seq 16); do printf "/$n"; done)
for a in "" "-delete" "-depth" "-name f -exec echo x \\;" "-maxdepth 0"; do t "f $s $a"; done; t "f $s16 -name f -print -delete | wc -c"; t "f t -name f -exec echo {} \\; | wc -c"; t "f t -type f -exec true {} +"
echo "## name too long for +"; for lim in 256 512; do new; rm -rf t; mkdir t; cd t; for i in $(seq 40); do mkdir $n; cd $n; done; : > end; cd $w; t "ulimit -s $lim; f t -type f -exec echo {} + | wc -c"; done; big=$(printf 'n%.0s' $(seq 131000)); new; t "f t -type f -exec true $big$big {} +"; t "f t -type f -exec true $big {} + -exec echo {} \\;"; t "f t -type f -exec true $big$big {} \\; -print"
echo "## a folder moves away"; for k in "20 10" "150 60" "150 148" "150 2" "6 2"; do set -- $k; for act in "-exec mv SRC out/ \\; -o -delete" "-exec mv SRC out/ \\; -o -type f -exec rm {} \\;" "-exec mv SRC out/ \\; -o -print"; do cd $w; rm -rf t out; mkdir t out; p=t; src=; for i in $(seq $1); do p=$p/d; [ $i = $2 ] && src=$p; mkdir $p; echo > $p/f; done; echo > $p/end; echo "$k ${act:0:60} => $(eval "f t -name end ${act/SRC/$src}" 2>&1 | tail -n 2 | sed -E 's#(d/){20,}#MANY#g' | cut -c1-200 | tr '\n' '|') left in t $(find t | wc -l), in out $(find out | wc -l)"; done; done
echo "## down more than 100 folders, up and down again"; for order in "long shut files" "shut files long" "files shut long" "shut long files" "long files shut"; do for a in "-depth -name zz" "-type f -name 'f*' -execdir rm {} +" "-type f -name 'f*' -execdir echo {} + -delete" "-depth -type f -execdir echo {} \\;"; do for lim in 1024 60; do
  chmod -R u+rwx $w/t; rm -rf $w/t; mkdir $w/t; cd $w/t; for i in $(seq 99); do mkdir p; cd p; done; for k in $order; do case $k in long) (mkdir long; cd long; for i in $(seq 110); do mkdir d; cd d; done; : > f8);; shut) mkdir shut; : > shut/f9; chmod 400 shut;; files) : > zz; : > f1; : > f2;; esac; done
  cd $w; echo "$order, $lim files"; t "ulimit -n $lim; f t $a"; done; done; done; chmod -R u+rwx $w/t
echo "## one name of more than 128 KB"; cd $w; rm -rf t; mkdir t; cd t; for i in $(seq 560); do mkdir $n; cd $n; done; : > end; cd $w; unset OLDPWD; for a in "-exec true {} +" "-exec true {} \\;" "-exec true {} + -print" "-execdir true {} +"; do o=$(eval "f t -name end $a" 2>&1); echo "$a => $? [$(echo "$o" | sed -E 's/(d{100,}[/]?)+/LONG/g' | cut -c1-200 | tr '\n' '|')]"; done
echo "## output lines"; for to in ">/dev/full" ">&-"; do for a in "-print -exec true {} +" "-print" "-print -exec true {} \\;" "-print -delete"; do new; o=$(eval "f t -type f $a 2>&1 $to"); new; eval "f t -type f $a $to 2> $w/e"; echo "$a $to => $? [$(tr '\n' '|' < $w/e)]"; done; done
cd /; rm -rf $w
