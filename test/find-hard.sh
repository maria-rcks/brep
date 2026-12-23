# The same for find. Run grep-hard.sh first: it makes the files in /tmp/h.
G=${OURS:?}; R=${REAL:-/usr/bin/find.real}; cd /tmp/h; chmod -R u+rwx t; for i in 1 2 3; do chmod 0 t/a/x$i; done
r(){ (exec -a find $R "$@"); }; o(){ (exec -a find $G "$@"); }
same(){ local n=$1; shift; "$1" > /tmp/h1 2>/tmp/h1e; echo $? >> /tmp/h1; "$2" > /tmp/h2 2>/tmp/h2e; echo $? >> /tmp/h2; if cmp -s /tmp/h1 /tmp/h2 && cmp -s /tmp/h1e /tmp/h2e; then echo "ok   $n"; else echo "DIFF $n"; diff /tmp/h1 /tmp/h2 | head -4; diff /tmp/h1e /tmp/h2e | head -4; fi; }
chk(){ local n=$1 c=$2; eval "a(){ g(){ r \"\$@\"; }; $c; }; b(){ g(){ o \"\$@\"; }; $c; }"; same "$n" a b; }
chk "order 2>&1" 'g t 2>&1; g t many -name "*9" 2>&1'; chk "12000" 'g many; g many -size +0; g . -name n77'; chk "deep" 'g deep; g deep -type f -size +0; g deep -maxdepth 50 -name f'
chk "full" 'g many > /dev/full; echo $?'; chk "pipe" 'g . | head -1; echo ${PIPESTATUS[@]}'; chk "null" 'g . nope >/dev/null; echo $?'
chk "roots" 'g /tmp/h/t/a -maxdepth 1; g / -maxdepth 0; g // -maxdepth 0; g /usr -maxdepth 1 -name "l*"; g t/a t/a/ -name a; g -L t -maxdepth 1; g /usr/bin/../lib -maxdepth 0 -name lib; g .. -maxdepth 0; g t/a/.. -maxdepth 0 -name ..; g / -maxdepth 1 -name / '
chk "errors" 'g -nope; g . -name; g . foo -name x bar; g -type z; g "("; g . -maxdepth x; g . -o; g . !; g --version | head -1; g . -name a/b; g -name x -maxdepth 1; g ""; g . -size 1x; g . -regex ".*f7$"; g t -name f3 -exec echo {} \;; g . -maxdepth 1 -newer big -print | sort'
# A thread that met -quit behind the place where the output ends must not end the piece it takes next.
# In a tmpfs, because there the chain, made last, comes first.
late=$(mktemp -d -p /dev/shm); (cd $late; for i in $(seq 40); do mkdir -p s$i/a s$i/b; touch s$i/a/f.ts s$i/b/f.ts s$i/x$i; done; p=.; for i in $(seq 0 49); do p=$p/deep; mkdir $p; [ $((i % 40)) = 0 ] && touch $p/f.ts; done)
for i in $(seq 30); do chk "late quit $i" 'cd $late; g . -name "*.ts" -print -quit; g . nofile -name "*.ts" -print -quit; g ./s1 . -mindepth 2 -name "*.ts" -print -quit; cd /tmp/h'; done; rm -r $late
