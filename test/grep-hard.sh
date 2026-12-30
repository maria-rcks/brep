# Cases a random test rarely reaches: message order, huge folders, long paths, holes, closed pipes,
# full disks, signals and shared input. Prints DIFF where our grep and the real one part.
# One is a race: after `| head` closes the pipe, how many errors still appear varies.
G=${OURS:?}; R=${REAL:-/usr/bin/grep.real}; rm -rf /tmp/h; mkdir -p /tmp/h; cd /tmp/h
r(){ (exec -a grep $R "$@"); }; o(){ (exec -a grep $G "$@"); }
same(){ local n=$1; shift; "$1" > /tmp/h1 2>/tmp/h1e; echo $? >> /tmp/h1; "$2" > /tmp/h2 2>/tmp/h2e; echo $? >> /tmp/h2; if cmp -s /tmp/h1 /tmp/h2 && cmp -s /tmp/h1e /tmp/h2e; then echo "ok   $n"; else echo "DIFF $n"; diff /tmp/h1 /tmp/h2 | head -4; diff /tmp/h1e /tmp/h2e | head -4; fi; }
chk(){ local n=$1 c=$2; eval "a(){ g(){ r \"\$@\"; }; $c; }; b(){ g(){ o \"\$@\"; }; $c; }"; same "$n" a b; }
mkdir -p t/{a,b,c}; for i in $(seq 1 400); do printf 'foo %d\nbar\nfoo bar\n' $i > t/$(echo a b c | cut -d' ' -f$((i%3+1)))/f$i; done; for i in 1 2 3 4 5 6; do mkdir t/a/x$i; chmod 0 t/a/x$i; done; chmod 0 t/b/f1 t/c/f2 2>/dev/null
mkdir many; (cd many; seq 1 12000 | sed 's/^/n/' | xargs touch; echo foo > n77; echo foo > n9000; echo foo > n11999)
p=deep; mkdir deep; ( cd deep; for i in $(seq 1 60); do d=$(printf 'd%.0s' $(seq 1 90)); mkdir $d; cd $d; echo foo > f; done ) 2>/dev/null
truncate -s 300000 hole; printf 'foo\n' | dd of=hole conv=notrunc 2>/dev/null; seq 1 2000000 > big; (seq 1 60000; printf '\0'; seq 1 60000) > late0; printf 'foo\0bar\n' > nul
# Scan each file independently. A short near miss must not hide a later or more distant match.
printf 'KEY15y\nKEY9y KEY4x\n' > later
printf 'KEY%040dx\n' 1 > distant
printf 'KEY7X\n' > folded
printf 'KEY3\n' > optional
chk "required suffix" 'g -nE "[A-Z]{3}[0-9]+x" later distant'
chk "folded suffix" 'g -inE "[A-Z]{3}[0-9]+x" folded'
chk "optional suffix" 'g -onE "[A-Z]{3}[0-9]+x?" optional'
chk "2>&1 order tree" 'g -rn foo t 2>&1'
chk "2>&1 files" 'g foo t/a/f3 nope t/b/f1 t/c/f2 t t/a/f6 2>&1'
chk "12000 entries" 'g -r foo many; g -rl . many; g -rc foo many'
chk "deep path" 'g -rc foo deep; g -r foo deep 2>&1'
chk "hole" 'g foo hole; g -c foo hole; g -a foo hole | cksum'
# Cross eight 384 KiB reads, then end the next match without a newline.
{ printf 'line\n'; head -c 3145728 /dev/zero | tr '\0' z; printf 'needle_here\nneedle_here'; } > long
chk "long line" 'g -n needle_here long; g -no needle_here long; g -n absent long'
chk "long line order" 'g -n needle_here long nope long 2>&1'
chk "long line write error" 'g -n needle_here long > /dev/full'
chk "late nul" 'g 9999 late0; g -c 9999 late0; g -n 59999 late0; g -l 7 late0; g -v 1 late0 | cksum; g -A2 5999 late0'
chk "big" 'g 77 big | cksum; g -c 1 big; g -vc 1 big; g -n "99$" big | cksum; g -C3 12345 big | cksum; g -o "[0-9]*7" big | cksum; g -m3 5 big; g -E "(1|2)3+4" big | cksum'
chk "dev full" 'g foo t/a/f3 > /dev/full; g -r foo t > /dev/full'
chk "dev null" 'g foo t/a/f3 nope > /dev/null; echo $?; g zip t/a/f3 >/dev/null; echo $?; g -r foo t >/dev/null; echo $?; g -c foo t/a/f3 >/dev/null; echo $?; g -l zip t/a/f3 > /dev/null; echo $?; g -L foo t/a/f3 >/dev/null; echo $?'
chk "out in tree" 'cd t; g -r foo . > out.txt; echo $?; wc -l < out.txt; rm out.txt; cd ..'
chk "append self" 'cp t/a/f3 s; g foo s >> s; echo $?; cat s; rm s'
chk "closed pipe" 'g -r foo t | head -1; echo ${PIPESTATUS[@]}; g 1 big | head -2; echo ${PIPESTATUS[@]}; seq 1 9999999 | g -m1 5; echo ${PIPESTATUS[@]}; seq 1 9999999 | g -q 5; echo ${PIPESTATUS[@]}'
chk "ignored pipe" 'trap "" PIPE; g 1 big | head -2; echo ${PIPESTATUS[@]}; trap - PIPE'
chk "stdin offset" '(g -m2 foo; cat) < t/a/f3; (g -q foo; cat) < t/a/f3; (g -c foo; cat) < t/a/f3; (g -l foo; cat) < t/a/f3; (g -A1 -m1 foo; cat) < t/a/f3; (read x; g -n foo) < t/a/f3'
chk "closed stdin/out" 'g foo <&-; g foo t/a/f3 >&-; g foo - <&-'
chk "dir args" 'g foo t; g -s foo t nope; g -r foo t/a/f3; g -rh foo t/a/f3 t/b | head -3; g -r foo t/ | head -2; g -r foo t// | head -2; cd t/a; g -r foo | head -2; g -r foo . | head -2; g foo; cd ../..' 
chk "stdin names" 'echo foo | g -H foo; echo foo | g -r foo - ; echo foo | g -c foo - t/a/f3; echo foo | g -l foo'
chk "kill" 'timeout -s TERM 0.3 bash -c "sleep 9 | cat" ; (sleep 5 | g foo) & p=$!; sleep .2; pkill -TERM -P $p; wait $p; echo $?' 
chk "errors" 'g; echo $?; g -E "a(" big; g "a\{1" big; g -E "a{2,1}" big; g "[" big; g -e; g --nope x; g -E "*a" big|head -1; g -y 7777 big|head -1; g --help|head -3; g -V | head -1; g "[:space:]" big; g -A x y; g -P "\d{6}5$" big | head -2'
chk "newline pat" "g 'foo
bar' t/a/f3; g -F 'foo 3
zz' t/a/f3; g '' t/a/f3; g -v '' t/a/f3; g -e '' -e x t/a/f3; g -x '' big; g -cx 77 big; g -xF 'bar
q' t/a/f3"
