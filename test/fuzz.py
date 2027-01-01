#!/usr/bin/env python3
"""fuzz.py TOOL SECONDS SEED PROCESSES: random calls to our grep or find and to the real one.

Compares standard output, standard error and the exit code, and prints the smallest differences.
Run it as an ordinary user on Debian 13 or in the root that setup.sh makes, with
  REAL  the original (default /usr/bin/TOOL.real)
  OURS  the replacement
  PERL=1 only patterns for grep -P
  ODD=1 also makes folders that can be read but not searched, where a few messages may differ
Calls that ours says it does not support count as "deferred".
Everything it reads is made up and lives in /tmp.
"""
import os,random,subprocess,sys,time,multiprocessing as mp,collections,shutil
TOOL=sys.argv[1] if len(sys.argv)>1 else 'grep'
REAL=os.environ.get('REAL',f'/usr/bin/{TOOL}.real'); OURS=os.environ.get('OURS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../dist/linux-x86_64',TOOL))
W=f'/tmp/fz-{TOOL}-{os.getpid()}'
def run(exe,args,cwd,inp,env,log=None,out=None):
    e=dict(env); 
    if log: e['BT_LOG']=log
    try:
        p=subprocess.run([TOOL]+args,executable=exe,cwd=cwd,input=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=e,timeout=20)
        return p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired: return b'TIMEOUT',b'',-99
WORDS=['foo','bar','foobar','Foo','the','a','ab','abc','x','import','return','function','is','ss','kick','I','s','k','TODO','err_1','0','12','é','naïve','日本','ı','ſ','K','ǅ','_','-','--','.','*','(x)','{','}','[a]','\\','$HOME','^','|','a.b','foo(','){','"q"',"'",'/usr/bin','\t','  ','=','+','?','\r','\u0301','a\u0301b','‿','\u2003','٣']
def line(r):
    return r.choice(['',' ','','_','.']).join(r.choice(WORDS) for _ in range(r.choice([0,1,1,2,3,5,9])))
def text(r):
    n=r.choice([0,1,2,5,20,60]); b='\n'.join((few if os.environ.get('PERL') and r.random()<.4 else line)(r) for _ in range(n)).encode()
    if n and r.random()<.8: b+=b'\n'
    k=r.random()
    if k<.06 and b: i=r.randrange(len(b)); b=b[:i]+r.choice([b'\0',b'\0\0\0'])+b[i:]
    elif k<.14 and b: i=r.randrange(len(b)); b=b[:i]+r.choice([b'\xff',b'\xc3',b'\xe2\x82',b'\xed\xa0\x80',b'\xf4\x90\x80\x80'])+b[i:]
    elif k<.17: b=b*r.choice([50,400]) + r.choice([b'',b'\nfoo']); b=b if b'\0' not in b else b[:90000]
    return b
def odd(r,ere):
    """Repeats, braces, anchors and brackets anywhere, which GNU grep's automaton and glibc read in different ways."""
    t=['a','b','^','$','*','+','?','{1}','{','(',')','|','\\<','\\b','{0}','{2}','{,1}','.','[ab]']
    if not ere: t=['a','b','^','$','*','\\+','\\?','\\{1\\}','\\(','\\)','\\|','\\<','\\b','\\{0\\}','\\{2\\}','.','[ab]','{']
    return ''.join(r.choice(t) for _ in range(r.choice([1,2,3,4,6])))
def rx(r,d,ere):
    if r.random()<.03: return odd(r,ere)
    k=r.random()
    if d<=0 or k<.38:
        w=r.choice(WORDS)
        if r.random()<.75: 
            for c in '\\.*[^$': w=w.replace(c,'\\'+c)
            if ere:
                for c in '(){}|+?': w=w.replace(c,'\\'+c)
        if r.random()<.04: w='\\'+w
        return w
    o,c,b=('(',')','|') if ere else ('\\(','\\)','\\|')
    if k<.50: return rx(r,d-1,ere)+b+rx(r,d-1,ere)
    if k<.62: return o+rx(r,d-1,ere)+c
    if k<.76:
        q=r.choice(['*','*','+','?','{2}','{1,3}','{2,}','{,2}','{0}'])
        if not ere: q=q if q=='*' else ('\\'+q if q in '+?' else '\\'+q[:-1]+'\\}')
        a=r.choice(['.','[a-z]','x','a','\\w','\\s',o+rx(r,d-1,ere)+c,'[^a]','é'])
        return a+q
    if k<.86: return r.choice(['.','[abc]','[9-x]','[^A-z]','[^a-z]','[A-Za-z_]','[[:space:]]','[[:alpha:]]','[[:digit:]]','[^[:alnum:]]','\\w','\\W','\\s','\\S','[]a]','[^]a]','[a-]','[é-ü]','[.*]','[\\n]','[[:upper:]]','.*','[^ ]*'])
    if k<.93: return r.choice(['\\b','\\B','\\<','\\>','^','$','^','$'])
    return rx(r,d-1,ere)+rx(r,d-1,ere)
PERL=[r'\bfoo\b',r'\d+',r'(?<=a)b',r'a\Kb',r'(?i)k',r'^\s*$',r'(\w)\1',r'(?<n>b)\k<n>',r'\p{Lu}\w*',r'a++b',r'x*?',r'(?>a|ab)c',r'fo(?!o)',r'(?(?=f)foo|\w)',r'\Qa.b\E',r'\w+(?=\()',r'[^\W\d]+',r'(?x) f o # o',r'\x{e9}',r'(?:(a)|b)(?(1)b|a)',r'(a|b(?1)?)x',r'\S+$',r'(?<!\w)the',r'\p{Greek}|\p{Han}+',r'(',r'(?<=a*)b',r'[b-a]',r'a{2,1}',r'\p{No}',r'(?s:.)$',r'a{,2}b',r'x{ 1, 2 }',r'(?<=a?|fo{1,2})\w',r'(?<!ab?)b',r'(?<=(a|ab)x?)b',r'(?<=a*|b)x',r'(?r)k',r'(?i)\p{Lu}+',r'(*UCP)\w+',r'(*UCP)(?aW)\w+\b',r'(*UCP)(?i)[[:lower:]]',r'(*UCP)[[:xdigit:]]+',r'\x',r'[\w-]',r'[\d-a]',r'\x{ e9 }',r'\p{ ^Lu }',r'(*CASELESS_RESTRICT)(?i)s+',r'\X',r'^\X{2}',r'.+\R',r'\S+\h',r'(*sr:\w+)',r'(*asr:\w{2})',r'\w+(*SKIP)\d',r'a(*COMMIT)b|k',r'(?:f(*THEN)x|foo)',r'fo(*ACCEPT)x|k',r'(*MARK:m)b(*SKIP:m)a|.',r'(\w+)(*scs:(1)fo+$)',r'(?[ \w - [a-k] ])+',r'(?[ [a-z] & ![aeiou] ]){2}',r'(?*(a+))\1b',r'(?<*a|ab)c',r'a(?C1)b',r'(?<=\s)\d+(?=\s|$)',r'(?<!_)\bfoo',r'(\w)\1\1?',r'(\w+\s*)+$',r'(a|aa)+$',r'(?:(a)|b)*?(?(1)c|d)$',r'((?:\w|\s)+)+;',r'\d{2}:\d{2}',r'^\S+ \S{3}',r'(a|b(?1)*)x']
def back(r):
    """A group of any length whose text comes again, with what can take a part of it in between. Long searches remember dead
    ends, and have to tell apart where such a group began."""
    g=lambda:r.choice([r'\S{2,}','.+',r'\w*','(?:a|b|ab)+',r'\w+',r'\S+','[abx]+?','a|ab|b',r'\w{1,3}','(?:ab?)*',r'[^-]+'])
    between=r.choice(['.*',r'(?:\w*\W)*','',r'\W+',' ','.*?','(?:x|-)*',r'(?=.*b)',r'(?>\w*)',r'(?<=\w)',r'(?:\w|(?=-)-| )*','(?:x?(?=.*a))*','(?:(%s).*)?'%g()])
    return r.choice(['','','^',r'\b'])+'('+g()+')'+between+r.choice([r'\1',r'\1$',r'(?:\1)+',r'(?=\1)',r'(?>\1)',r'(?i)\1',r'\1\b',r'(?!\1)\w$',r'\K\1',r'(?(1)\1|x)$',r'(?1)\1',r'(?:\1\W?){2,}$',r'(?<=\1)x'])
def few(r):
    """Short lines of few words, often with the first one again at the end."""
    w=[r.choice(['a','b','ab','x','-','_']) for _ in range(r.randint(2,14))]
    return r.choice([' ',' ','']).join(w+w[:1]*(r.random()<.35))
def px(r):
    if r.random()<.3: return back(r)
    k=r.random(); p=r.choice(PERL) if k<.6 else rx(r,r.choice([1,2,3]),True) if k<.9 else r.choice(PERL)+r.choice(['','|'])+r.choice(PERL)
    return p.replace('\n','')
OPTS=['-z','-n','-i','-v','-c','-l','-L','-q','-o','-h','-H','-s','-a','-I','-x','-Z','-w','-b','-T']
MORE=['-U','-u','-y','-2','-m0','-dskip','-dread','-drecurse','-Dskip','--no-ignore-case','--label=in','--group-separator=##','--group-separator=','--no-group-separator','--binary-files=text','--binary-files=binary','--binary-files=without-match','--line-buffered','--byte-off','--init','--only','--color=always','--exclude-from=/dev/null']
def case(r,files):
    a=[]; ere=False
    m=r.random()
    if m<.45: a.append('-E'); ere=True
    elif m<.55: a.append('-F')
    for _ in range(r.choice([0,0,1,1,2,3])):
        o=r.choice(OPTS+['-n','-i','-o','-n']); 
        if o=='-w' and r.random()<.8: continue
        a.append(o)
    for _ in range(r.choice([0,0,0,1,2])): a.append(r.choice(['-A','-B','-C'])+str(r.choice([0,1,2,5])))
    if r.random()<.08: a+=['-m',str(r.choice([1,2,5]))]
    if r.random()<.25: a+=[r.choice(MORE)]
    if r.random()<.06: a+=['--include='+r.choice(['*.txt','f*','*.[a-c]*','?1*','g1.txt','[[:alpha:]]*','[]f]*','[^[:digit:]]?.*','[f\\]]*','[!g-z]*.txt','f1.txt\\','*.txt\\','[[.f.]]*','[f'])]
    if r.random()<.06: a+=['--exclude='+r.choice(['*.txt','f*','*2*'])]
    if r.random()<.05: a+=['--exclude-dir='+r.choice(['d1','d*','.'])]
    pats=[rx(r,r.choice([0,1,2,3]),ere) for _ in range(r.choice([1,1,1,1,1,2]))]
    if os.environ.get('PERL') or r.random()<.1: a=[x for x in a if x not in ('-E','-F')]+['-P']; pats=[px(r)]
    rec=r.random()<.3
    if rec: a.append('-r')
    r.shuffle(a) if not any(x=='-m' for x in a) else None
    if len(pats)==1 and r.random()<.9: a+=[pats[0]] if not pats[0].startswith('-') else ['-e',pats[0]]
    else:
        for p in pats: a+=['-e',p]
    inp=b''
    if rec: a+=r.sample(['.','d0','d0/','d1','./d1//','f0.txt','nope','lnk','lnkd'],r.choice([0,1,1,2]))
    else:
        k=r.choice([0,0,1,1,1,2,3]); 
        if k==0 or True: inp=text(r)
        if len(inp)>60000 and b'\0' in inp: inp=inp[-50000:]
        a+=[r.choice(files+['nope','d0','lnk','-']) for _ in range(k)]
    return a,inp
NM=['a','b.txt','c.ts','D.TXT','.hid','.git','node_modules','src','x y','n\nl','é.md','İx','K','tab\tz','q\'s','b\\s','[z]','*','-n','foo.test.ts','index.js','Makefile','日本.txt','new','\u2019r']
def ffix(r,d):
    subprocess.run(['chmod','-R','u+rwx',d],stderr=subprocess.DEVNULL); shutil.rmtree(d,ignore_errors=True); os.makedirs(d); ds=['']; now=time.time()
    for _ in range(r.choice([3,15,60,300])):
        b=r.choice(ds); n=r.choice(NM)+r.choice(['','','1','.ts','.b'])
        q=os.fsencode(f'{d}/{b}{n}')+(b'\xff' if r.random()<.03 else b''); k=r.random()
        if os.path.lexists(q): continue
        try:
            if k<.35: os.mkdir(q); ds.append(b+n+'/') if b'\xff' not in q else None
            elif k<.42: os.symlink(r.choice(['a','nope','..','src']),q)
            elif k<.44: os.mkfifo(q)
            else: open(q,'wb').write(b'x'*r.choice([0,0,1,511,512,513,1024,5000,1048577])); t=now-r.choice([0,30,90,3000,86000,86800,200000,900000]); os.utime(q,(t,t))
        except OSError: pass
    for x in r.sample(ds,min(2,len(ds))):
        try: x and r.random()<.5 and os.chmod(d+'/'+x,r.choice([0,0o111]+([0o444] if os.environ.get('ODD') else [])))
        except OSError: pass
DATES=['2020-09-15','2020-09-15 12:34:56.5','2020-09-15T12:34Z','@1600000000','@-5.5','Sep 15 2020','15 September 2020 10:00','Tue, 15 Sep 2020 10:00:00 +0200','9/15/20','20200915 1234','2020-09-15 10am','2020-09-15 EST','2 days ago','3 weeks ago 1 hour','last monday','yesterday 10:00','tomorrow','now','today','','nonsense','TZ="America/New_York" 2020-09-15 10:00','2020-02-30','12:00','a week ago','next year','1 day','noon']
TYPES=['emacs','findutils-default','ed','sed','grep','posix-basic','posix-minimal-basic','awk','posix-awk','gnu-awk','egrep','posix-egrep','posix-extended']
BITS=['.*','.*/','.','a','b','c','ts','\\.','/','*','+','?','\\+','\\?','(',')','\\(','\\)','|','\\|','\n','{','}','{1,2}','{,2}','{2}','\\{1,2\\}','\\{1','[a-c]','[^/]','[^/]*','[]a]','[a\\.]','[[:alpha:]]','[[:upper:]x]','[[:foo:]]','[[.a.]-c]','[[=a=]]','[c-a]','[---]','[a-','[','^','$','\\w','\\W*','\\s','\\S','\\b','\\B','\\<','\\>','\\`',"\\'",'\\1','\\2','\\','\u00e9','\\\u00e9','[\u00e9-\u00ea]','[\u00e9x]']
def fpat(r): return ''.join(r.choice(BITS) for _ in range(r.choice([1,2,3,3,4,5,7]))) if r.random()<.5 else '.*'+''.join(r.choice(BITS) for _ in range(r.choice([1,2,3])))+r.choice(['','.*'])
def fset(r):
    one=lambda:r.choice(['a','b-','[:alpha:]','[:upper:]','[:punct:]','[:digit:]','[:foo:]','[.a.]','[=b=]','\\]','a-c','A-Z','\u00e9','\u65e5','.','_','s','!','^','-'])
    return '['+r.choice(['','','!','^',']'])+''.join(one() for _ in range(r.choice([1,1,2,3])))+r.choice([']']*9+[''])
def fnum(r): return r.choice(['','','+','-'])+r.choice(['0','1','2','0.5','1.25','.01','3','1e1','0x2','40','1000','1e30'])
def fform(r):
    one=lambda:'%'+r.choice(['']*6+['5','-12','.2','#','010','+4','-9.3',' '])+r.choice(list('pfhPHdylmMsnuUgGkbYFSD%')+['T'+r.choice('YmdHIklMSpPaAbBjUuwGVyCDFTXxcreRsZz@+%nq')]*4)
    return ''.join(one()+r.choice([' ','|','\\t','\\101','é','\\\\']) for _ in range(r.choice([1,2,4])))+'\\n'
def fnew(r):
    k=r.choice
    return k([lambda:['-regextype',k(TYPES),k(['-regex','-regex','-iregex']),fpat(r)],lambda:['-regextype',k(TYPES),k(['-regex','-regex','-iregex']),fpat(r)],lambda:[k(['-name','-iname','-path','-lname','-ilname']),k(['','*','?','a'])+fset(r)+k(['','*','*','.ts'])],lambda:['-iname',k(['\u00c9*','*\u00e9*','*\u65e5*'])],
      lambda:[k(['-mtime','-mmin','-atime','-cmin','-used']),fnum(r)],lambda:['-daystart',k(['-mtime','-mmin']),fnum(r)],lambda:['-newermt',k(DATES)],lambda:[k(['-newer','-samefile','-newerma','-newercm','-anewer']),k(['a','b.txt','src','nope'])],lambda:['-printf',fform(r)],lambda:['-printf',fform(r)],
      lambda:['-perm',k(['','-','/'])+k(['644','755','0','111','u+w','g=u','u=rwx,g=rx','a+X','+t','o-r','-w','u=s,g=s'])],lambda:['-links',k(['1','2','+1','-3'])],lambda:['-type',k(['f,d','d,l','f,l,p','f,f','l'])],lambda:['-xtype',k(['f','d','l','f,l'])],lambda:['-empty'],lambda:[k(['-readable','-writable','-executable'])],lambda:['-user','root'],lambda:['-lname',k(['*','n*','a'])]])()
def fexp(r,d):
    k=r.random()
    if (d<=0 or k<.62) and r.random()<.5: return fnew(r)
    if d<=0 or k<.62:
        return r.choice([lambda:['-name',r.choice(['*.ts','*','a*','.*','*.t[sx]t','[!a]*','?','??*','src','*é*','.git','node_modules','*.TXT','-n','[a-c]*','*\u65e5*'])],
          lambda:['-iname',r.choice(['*.txt','K*','i*','*S','[A-C]*','make*'])],lambda:['-path',r.choice(['*/src/*','./a*','*node_modules*','*/.git','d*','*/*/*'])],lambda:['-ipath','*SRC*'],
          lambda:['-type',r.choice('ffddlp')],lambda:['-size',r.choice(['0','+0','1','-2','+1k','512c','-1M','+1M','2b','1k'])],lambda:['-mtime',r.choice(['0','1','+1','-1','-3','+0'])],lambda:['-mmin',r.choice(['-2','+5','-60','50'])],
          lambda:[r.choice(['-path','-ipath']),r.choice(['*/','src/','./','A/'])],lambda:['-true'],lambda:['-prune'],lambda:['-print'],lambda:['-print0'],lambda:['-printf',r.choice(['%p\\n','%f %s\\n','%h|%P|%d|%y\\n','%%x\\t%p\\0'])],lambda:['-false']]+([lambda:['-quit']] if r.random()<.15 else []))()
    if k<.72: return fexp(r,d-1)+['-o']+fexp(r,d-1)
    if k<.82: return [r.choice(['!','-not'])]+fexp(r,d-1)
    if k<.9: return ['(']+fexp(r,d-1)+[')']
    return fexp(r,d-1)+r.choice([[],['-a']])+fexp(r,d-1)
def fcase(r):
    a=r.choice([[],['.'],['.'],['.'],['a'],['src','.'],['nope','.'],['./'],['src/'],['src//'],['a/'],['a//','./a/'],['./src/','../t'],['/dev/null','src/a/'],['..//x','b.txt'],['.','.git']])
    e=[]
    if r.random()<.3: e+=['-maxdepth',str(r.choice([0,1,1,2,3]))]
    if r.random()<.1: e+=['-mindepth',str(r.choice([1,1,2]))]
    if r.random()<.95: e+=fexp(r,r.choice([0,1,2,3]))
    return r.choice([[]]*12+[['-L'],['-L'],['-H'],['-P'],['--'],['-O1'],['-L','--']])+a+e,b''
def fixture(r,d):
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d); fs=[]
    for i in range(6): fs.append(f'f{i}.txt'); open(f'{d}/f{i}.txt','wb').write(text(r))
    for i in range(3):
        p=f'd{i}'; os.makedirs(f'{d}/{p}/sub/.hid')
        for j in range(r.choice([2,5,30])):
            q=r.choice([p,p+'/sub',p+'/sub/.hid'])+f'/g{j}.'+r.choice(['txt','c','b\xff'.encode('latin1').decode('utf8','surrogateescape'),'n l'])
            open(os.fsencode(f'{d}/{q}'),'wb').write(text(r))
    os.symlink('f1.txt',d+'/lnk'); os.symlink('d1',d+'/lnkd'); os.mkfifo(d+'/d2/pipe')
    open(d+'/noperm','w').write('foo\n'); os.chmod(d+'/noperm',0); os.mkdir(d+'/d0/locked'); os.chmod(d+'/d0/locked',0)
    return fs+['noperm']
def worker(a):
    seed,secs,quiet=a; r=random.Random(seed); d=f'{W}/{seed}/t'; end=time.time()+secs; n=0; bad=[]; defer=0; log=f'{W}/log{seed}'
    while time.time()<end:
        subprocess.run(['chmod','-R','u+rwx',d],stderr=subprocess.DEVNULL); files=ffix(r,d) if TOOL=='find' else fixture(r,d)
        for _ in range(60):
            args,inp=fcase(r) if TOOL=='find' else case(r,files); lc=r.choice(['C.UTF-8']*4+['en_US.UTF-8']*2+['C'])
            env={'LC_ALL':lc,'PATH':'/usr/bin'}
            try: args=[x.encode('utf8') for x in args]
            except Exception: continue
            if os.path.exists(log): os.unlink(log)
            g=run(REAL,args,d,inp,env); o=run(OURS,args,d,inp,env,log); n+=1
            if os.path.exists(log): defer+=1
            if o[2]==(1 if TOOL=='find' else 2) and b'unsupported' in o[1] and not o[0]: defer+=1; continue
            if g!=o:
                if any(run(REAL,args,d,inp,env)==run(OURS,args,d,inp,env) for _ in range(4)): continue
                if b'-r' in args and TOOL=='grep':
                    hit=None
                    for root,_,fs in os.walk(os.fsencode(d)):
                        for f in fs:
                            q=os.path.join(root,f)
                            if not os.path.isfile(q) or not os.access(q,os.R_OK): continue
                            a2=[x for x in args if x!=b'-r']; k=len(a2)
                            while k and (os.path.lexists(os.path.join(os.fsencode(d),a2[k-1])) or a2[k-1]==b'nope'): k-=1
                            a2=a2[:k]+[q]; g2,o2=run(REAL,a2,d,b'',env),run(OURS,a2,d,b'',env)
                            if g2!=o2 and (hit is None or os.path.getsize(q)<len(hit[1])): hit=(a2,open(q,'rb').read(),g2,o2)
                    if hit: args,inp,g,o=hit[0][:-1]+[b'FILE'],b'F:'+hit[1][:300],hit[2],hit[3]
                bad.append((lc,args,inp[:200],g,o))
                if len(bad)>=8: return n,defer,bad
    return n,defer,bad
if __name__=='__main__':
    secs,seed,procs=float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); os.makedirs(W,exist_ok=True)
    with mp.Pool(procs) as p: R=p.map(worker,[(seed*1000+i,secs,0) for i in range(procs)])
    subprocess.run(['chmod','-R','u+rwx',W],stderr=subprocess.DEVNULL); shutil.rmtree(W,ignore_errors=True)
    n=sum(x[0] for x in R); b=[y for x in R for y in x[2]]
    print('cases',n,'deferred',sum(x[1] for x in R),'mismatches',len(b))
    b.sort(key=lambda x:len(b' '.join(x[1]))+len(x[2]))
    for lc,a,i,g,o in b[:int(os.environ.get('SHOW','12'))]:
        print('---',lc,b' '.join(a).decode('utf8','replace'),'| in',i[:260]); 
        for k,(x,y) in zip(('out','err','rc'),zip(g,o)):
            if x!=y:
                if isinstance(x,bytes):
                    X,Y=x.split(b'\n'),y.split(b'\n'); j=next((j for j in range(min(len(X),len(Y))) if X[j]!=Y[j]),min(len(X),len(Y)))
                    print('  ',k,'line',j,'real',X[j:j+2],'ours',Y[j:j+2])
                else: print('  ',k,'real',x,'ours',y)
