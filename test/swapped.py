#!/usr/bin/env python3
"""swapped.py FIND WHO SECONDS: folders are swapped for links to a second tree, over and over, while find deletes. Nothing
in the second tree may change. The attacker holds its folders open and never goes through a link itself. WHO is ours,
gnu, nobody (the attacker alone), or paths (find | rm, which goes by path, and shows that the attack works). Then find and
the grep beside it only look, while folders are swapped, moved and deleted: nothing from the second tree may be printed, and
nothing may be missing from the folders that nobody touches."""
import os,shutil,subprocess,sys,tempfile,threading,time
f0,who,secs=sys.argv[1],sys.argv[2],float(sys.argv[3]); b=open(f0,'rb').read(); f=tempfile.mkdtemp()+'/find'; open(f,'wb').write(b.replace(b'/bin/find\0',b'/nil/find\0')); os.chmod(f,0o755)
exe=f if who=='ours' else '/usr/bin/find.real'; top=tempfile.mkdtemp(prefix='swap.',dir='/dev/shm'); E={'LC_ALL':'C.UTF-8','PATH':'/usr/bin:/bin'}
def fill(d,k):
    for i in range(6):
        p=f'{d}/s{i}'; os.makedirs(p); [open(f'{p}/k{j}','w').close() for j in range(12)]
        if k: fill(p,k-1)
os.mkdir(top+'/out'); fill(top+'/out',1); state=lambda: sorted(os.path.join(d,x) for d,a,c in os.walk(top+'/out') for x in a+c); want=state(); lost=swaps=runs=0; end=time.time()+secs
while time.time()<end:
    t=top+'/t'; shutil.rmtree(t,ignore_errors=True); os.mkdir(t); fill(t,1); stop=False
    R=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW; T=os.open(t,R); D=[(T,f's{i}',f'{top}/out/s{i}') for i in range(6)]+[(os.open(f'{t}/s{i}',R),f's{i}',f'{top}/out/s{i}/s{i}') for i in range(6)]
    def swap(part):
        global swaps
        while not stop:
            for d,n,o in part:
                try: os.rename(n,n+'.w',src_dir_fd=d,dst_dir_fd=d)
                except OSError: continue
                try: os.symlink(o,n,dir_fd=d); swaps+=1; os.unlink(n,dir_fd=d)
                except OSError: pass
                try: os.rename(n+'.w',n,src_dir_fd=d,dst_dir_fd=d)
                except OSError: pass
    th=[threading.Thread(target=swap,args=(D[k::2],)) for k in range(2)]; [x.start() for x in th]
    if who=='nobody': time.sleep(.01); runs+=1
    elif who=='paths': subprocess.run(['sh','-c','find.real "$1" -type f -print0 | xargs -0 rm -f --','_',t],env=E,capture_output=True); runs+=1
    else:
        for a in (['-delete'],['-type','f','-delete'],['-depth','-execdir','rm','-f','--','{}',';','-delete']): subprocess.run(['find',t]+a,executable=exe,env=E,capture_output=True); runs+=1
    stop=True; [x.join() for x in th]; [os.close(d) for d in {x[0] for x in D}]
    now=state()
    if now!=want: lost+=1; shutil.rmtree(top+'/out'); os.mkdir(top+'/out'); fill(top+'/out',1)
print(who,'runs',runs,'swaps',swaps,'second tree changed',lost); shutil.rmtree(top,ignore_errors=True)
if who!='ours': sys.exit(lost>0)
g=os.path.dirname(f)+'/grep'; open(g,'wb').write(open(os.path.dirname(f0)+'/grep','rb').read().replace(b'/bin/grep\0',b'/nil/grep\0')); os.chmod(g,0o755)
top=tempfile.mkdtemp(prefix='look.',dir='/dev/shm'); t=top+'/t'; os.makedirs(top+'/out/in'); open(top+'/out/in/outside','w').write('foo outside\n'); left=short=runs=0; stop=False
for i in range(8):
    for d in (f'still{i}/a/b',f'move{i}/in'): os.makedirs(f'{t}/{d}'); open(f'{t}/{d}/f','w').write('foo\n')
# Folders so large that several threads share them: each has to find its way there again, while a link may be in it.
os.makedirs(top+'/far/in'); [open(f'{top}/far/in/f{j}','w').write('foo outside\n') for j in range(1500)]
for i in range(8): os.makedirs(f'{t}/large{i}/in'); [open(f'{t}/large{i}/in/f{j}','w').write('foo\n') for j in range(1500)]
def stir(k):
    while not stop:
        for i in range(k,8,2):
            p=f'{t}/move{i}'; os.rename(p+'/in',p+'/was'); os.symlink(top+'/out/in',p+'/in'); os.unlink(p+'/in'); os.rename(p+'/was',p+'/in')
            os.rename(p,p+'.w'); os.symlink(top+'/out',p); os.unlink(p); os.rename(p+'.w',p); os.mkdir(p+'/new'); os.rmdir(p+'/new'); os.mkdir(f'{t}/gone{k}'); os.rmdir(f'{t}/gone{k}')
            p=f'{t}/large{i}'; os.rename(p,p+'.w'); os.symlink(top+'/far',p); time.sleep(5e-5); os.unlink(p); os.rename(p+'.w',p)
th=[threading.Thread(target=stir,args=(k,)) for k in range(2)]; [x.start() for x in th]; end=time.time()+secs
while time.time()<end:
    for x,n,a in ((f,'find',[t]),(f,'find',[t,'-type','f']),(f,'find',[t,'-size','+0']),(f,'find',[t,'-type','f','-size','+4c']),(g,'grep',['-r','foo',t]),(g,'grep',['-rc','foo',t])):
        o=subprocess.run([n]+a,executable=x,env=E,capture_output=True).stdout; runs+=1; left+=b'outside' in o or ('+4c' in a and b'/large' in o); short+='+4c' not in a and any(f'{t}/still{i}/a/b/f'.encode() not in o for i in range(8))
stop=True; [x.join() for x in th]; shutil.rmtree(top,ignore_errors=True); print('looking: runs',runs,'left the tree',left,'missed what stood still',short); sys.exit(lost+left+short>0)
