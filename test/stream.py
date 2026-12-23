"""Slow and unusual standard input: when output appears, and what is left behind. REAL and OURS as in fuzz.py."""
import subprocess,os,sys,time,socket,fcntl
R,G=os.environ.get('REAL','/usr/bin/grep.real'),os.environ['OURS']
def timed(exe,args,feed,read_for):
    p=subprocess.Popen(['grep']+args,executable=exe,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE); got=[]
    os.set_blocking(p.stdout.fileno(),False); 
    for chunk,wait in feed:
        p.stdin.write(chunk); p.stdin.flush(); time.sleep(wait)
        try: d=os.read(p.stdout.fileno(),1<<20)
        except BlockingIOError: d=b''
        got.append(len(d))
    p.stdin.close(); os.set_blocking(p.stdout.fileno(),True); rest=p.stdout.read(); return got,len(rest),p.wait()
line=b'some foo text on a line\n'
for name,args,feed in [('slow lines',['foo'],[(line*20,.05)]*20),('one burst then wait',['foo'],[(line*2000,.2),(line,.1)]),('numbers',['-n','foo'],[(line*100,.05)]*8),('no match',['zip'],[(line*500,.05)]*3)]:
    a,b=timed(R,args,feed,0),timed(G,args,feed,0); print('ok  ' if a==b else 'DIFF',name,a if a!=b else '',b if a!=b else '')
def with_stdin(fd,exe,args): return subprocess.run(['grep']+args,executable=exe,stdin=fd,capture_output=True)
def cmp(name,mk,args=['foo']):
    o=[]
    for e in (R,G): fd,cl=mk(); r=with_stdin(fd,e,args); o.append((r.stdout,r.stderr,r.returncode)); cl()
    print('ok  ' if o[0]==o[1] else 'DIFF',name,'' if o[0]==o[1] else o)
def folder(): f=os.open('/tmp',os.O_RDONLY); return f,lambda:os.close(f)
def nonblock(): r,w=os.pipe(); os.write(w,b'foo 1\nbar\nfoo 2'); os.set_blocking(r,False); return r,lambda:(os.close(r),os.close(w))
def sock(): a,b=socket.socketpair(); b.sendall(b'foo 1\nbar\nfoo 2'); b.shutdown(socket.SHUT_WR); return a.fileno(),lambda:(a.close(),b.close())
def wronly(): f=os.open('/tmp/wo',os.O_WRONLY|os.O_CREAT); return f,lambda:os.close(f)
for n,m in (('folder',folder),('non-blocking pipe',nonblock),('socket',sock),('write-only',wronly)): cmp('stdin '+n,m); cmp('stdin '+n+' -c',m,['-c','foo']); cmp('stdin '+n+' -s',m,['-s','foo'])
import collections
for exe in (R,G):
    c=collections.Counter()
    for n in (300,900,3000,20000):
        for _ in range(60): c[(n,subprocess.run(f'yes "some foo text here" | head -n {n} | (exec -a grep {exe} foo) | head -1 >/dev/null; echo ${{PIPESTATUS[2]}}',shell=True,executable='/bin/bash',capture_output=True).stdout.decode().strip())]+=1
    print(exe[-22:],dict(c))
