#!/bin/bash
# Compare both programs with GNU, trapping even absolute handoffs in older builds.
set -eu
exec uv run --no-project python - "$1" <<'PY'
import os, subprocess, sys, tempfile, itertools, pwd, grp
from pathlib import Path
tools = Path(sys.argv[1]).resolve()
failed = False
with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    trap = Path(work, 'trap')
    env = dict(LC_ALL='C.UTF-8', PATH=work+':/usr/bin:/bin')
    for name in ['grep','find']:
        data = (tools/name).read_bytes()
        with tempfile.NamedTemporaryFile(dir='/tmp',prefix='',suffix='',delete=False) as f:
            f.write(b'#!/bin/sh\necho called >> '+os.fsencode(trap)+b'\nexit 99\n')
        try:
            os.chmod(f.name,0o755)
            Path(name).symlink_to(f.name)
            # /tmp/XXXXXXXX has exactly the length of /usr/bin/grep.
            old = os.fsencode('/usr/bin/'+name)+b'\0'
            assert len(os.fsencode(f.name))+1 == len(old)
            data = data.replace(old,os.fsencode(f.name)+b'\0')
            data = data.replace(os.fsencode("/bin/"+name)+b"\0",os.fsencode("./"+name)+b"\0"*4)
            exe = Path(work,'native')
            exe.write_bytes(data)
            exe.chmod(0o755)
            Path('tree/sub').mkdir(parents=True,exist_ok=True)
            for file,content in [('a','foo\nFOO\nÉté\nété\nſı\nbar\n'),('sub/b','foo\0bar\n'),('sub/-x\ny','foo'),('a*','Été foo\n')]:
                Path('tree',file).write_text(content)
            if name=='grep':
                Path('refs').write_text('aa\nbaaa\nababc\nfoo foo\nfoO fOO\nÉééé\nabab\nxxaa\naabbccddeeffgghhii\n')
                cases=[opts+[pat]+files for opts,pat,files in itertools.product(
                    [[],['-n'],['-v'],['-E'],['-c'],['-i'],['-A','1'],['-o'],['-q'],['-ino'],['-rl'],['-w'],['-iwno']],
                    ['foo','été',r'\<foo\>','s','missing',r'\Boo',r'\+',r'[a-z]\{0\}'],[['tree/a'],['tree/sub/b'],['tree/a','tree/sub/b'],['tree']])]
                cases += [['-F']+sum((['-e',str(i)] for i in range(80)),[])+['tree/a']]
                cases += [opts+[pat,'refs'] for opts,pat in itertools.product(
                    [['-E'],['-Eo'],['-Eic'],['-Eino'],['-Ex'],['-Ev']],
                    [r'(.)\1',r'(ab|a)\1',r'([a-z]+) \1',r'((a)b)\1',r'^(a+)\1$',r'(é)\1',
                     r'(a)(a)(b)(b)(c)(c)(d)(d)(e)\9',r'(a)?(b)\2',r'(a*)b\1',r'(a)\1+',r'(ab)(c|d)?\1'])]
                cases += [[r'\(.\)\1','refs'],[r'\1','refs'],['-i','[é]','refs']]
            else:
                Path('tree/link').symlink_to('a')
                Path('tree/dangling').symlink_to('missing')
                Path('tree/empty').touch()
                Path('tree/dir').mkdir()
                Path('alias').symlink_to('tree')
                Path('tree/other').symlink_to('sub')
                cases=[['tree']+d+t+a for d,t,a in itertools.product([[],['-maxdepth','1'],['-depth']],
                    [[],['-name','*'],['-name',r'a\*'],['-path','*/sub/*'],['-type','f'],['-type','f,d'],['-perm','-400'],['-perm','/111'],['-uid',str(os.getuid())],['-gid','+0'],['-inum','+1'],['-readable'],['-writable'],['-executable'],
                    ['-ctime','0'],['-amin','-5'],['-cmin','-5'],['-empty'],['-samefile','tree/a'],['-newer','tree/a'],
                    ['-xtype','f'],['-xtype','l'],['-lname','a'],['-ilname','MISS*'],['-xdev'],['-mount'],['-links','1'],['-ignore_readdir_race'],
                    ['-noignore_readdir_race'],['-warn'],['-nowarn'],['-false',',','-true'],['-user',pwd.getpwuid(os.getuid()).pw_name],['-group',grp.getgrgid(os.getgid()).gr_name],
                    ['-fstype','tmpfs'],['-fstype','ext4'],['-nouser'],['-nogroup'],['-daystart','-mtime','0'],['-newermt','2000-01-01'],['-newermt','@9999999999'],
                    ['-newermt','2020-02-29 16:30:00'],['-used','1'],['-used','-1'],['-used','+0'],['-regex','.*a'],['-iregex','.*A'],['-regex',r'.*/\(a\|link\)'],['-regextype','posix-extended','-regex','.*/(a|link)']],
                    [[],['-print0'],['-printf',r'%y%p%f%h%P%d%s\n'],['-printf',r'%f\033\r'],['-printf',r'%H%i%D%U%G%b%k%m%l%n%T@%C@%u%g\n'],
                     ['-printf',r'%F %M %t %TY-%Tm-%Td %TH:%TM:%TS %T+ %T@\n'],['-ls']])]
                cases += [[flag,'alias']+test+[act,fmt] for flag,test,act,fmt in itertools.product(
                    ['-L','-H','-P'],[[],['-xtype','l'],['-type','f'],['-empty'],['-depth']],['-printf'],[r'%p %y %Y %l\n'])]
                cases += [['tree','-follow','-print'],['tree','-maxdepth','1','-exec','true',';','-depth','-print']]
                cases += [['tree','-type','f',cmd,'printf',r'%s\0','a{}b{}',';'] for cmd in ['-exec','-execdir']]
                cases += [['tree','-type','f',cmd,prog,'{}',end] for cmd,prog,end in itertools.product(
                    ['-exec','-execdir'],['true','false','no-such-command'],[';','+'])]
                cases += [['tree','-fls','out'],['tree','-fprint','out'],['tree','-fprint0','out'],['tree','-fprintf','out',r'%y %p %s %l\n'],
                          ['tree','-false','-fprint','out'],['tree','-fprint','missing/out']]
                cases += [['tree','-printf',fmt] for fmt in [r'%f\q',r'%p\cignored',r'\141\42\7\0777','end\\']]
                if not Path('/sys/fs/selinux/enforce').exists(): cases.append(['tree','-context','*'])
                Path('many').mkdir()
                for i in range(720): Path('many',str(i)+'x'*200).touch()
                cases += [['many','-type','f',cmd,'sh','-c','echo "$#"','_', '{}','+'] for cmd in ['-exec','-execdir']]
                Path('modes').mkdir()
                for mode in [0,0o400,0o644,0o755,0o600,0o777,0o1777,0o4755,0o2755,0o555,0o444]:
                    entry=Path('modes',str(mode));entry.touch();entry.chmod(mode)
                cases += [['modes','-perm',prefix+mode] for prefix,mode in itertools.product(['','-','/'],
                    ['a+r','u=rw,g=r,o=r','u+r-w','u+x','u+s','g+s','+t','a+X','u=rx,go=u','o=w','u=rwx,g=rx,o=rx','a=rw','u=rw,g=u,o=g','u=','000','644','u=rwX,go=rX'])]
                cases += [['tree','-printf',fmt] for fmt in ['%S %B@ %B+ %BZ %y\\n','%04m %08s %05d %#m %.2f %y %10y %.0s %010i\\n','%#m %+.2d %-.3p %15.8f %7.3S\\n','%q','%Z\\n','%T+ %TT %TS %TZ %Tz %T@\\n']]
                cases += [['tree','-newermt',date] for date in ['now','today','yesterday','tomorrow','1 day ago','-2 weeks','last month','3 hours ago','10 minutes ago','@-0.25','2001-01-01T00:00:00.123Z','2001-01-01 00:00:00+01:00','2020-02-30','invalid']]
                cases += [['tree','-newer'+a+b,'tree/a'] for a,b in itertools.product('acm',repeat=2)]
                cases += [['tree','-regextype',syntax,'-regex',pat] for syntax,pat in itertools.product(
                    'findutils-default ed emacs gnu-awk grep posix-awk awk posix-basic posix-egrep egrep posix-extended posix-minimal-basic sed'.split(),
                    [r'.*',r'.*/a+',r'.*/(a|link)',r'.*/\(a\|link\)',r'.*/a{1}',r'.*/a\{1\}',r'.*/a\+',r'.*/[a-z]*'])]
                cases += [[flag,'alias','-type','f',cmd,'printf',r'%s\0','{}',end] for flag,cmd,end in itertools.product(['-H','-L'],['-exec','-execdir'],[';','+'])]
                cases += [[flag,'remove-link','-print','-delete'] for flag in ['-L','-H']]
                cases += [['tree',flag,arg] for flag,arg in [('-type','f,f'),('-xtype','D'),('-mtime','nope'),('-mmin','nan'),('-newerBm','tree/a'),('-newerxy','tree/a')]]
                cases += [['delete','-depth','-print','-delete']]
                Path('roots').write_bytes(b'tree/a\0tree/sub/-x\ny\0')
                cases.append(['-files0-from','roots','-print0'])
            if name=='grep':
                for pattern in [r'\C',r'(*CRLF)b',r'(*NOTEMPTY)a']:
                    p=subprocess.run([name,'-P',pattern],executable=exe,env=env,input=b'x\n',capture_output=True,timeout=10)
                    assert p.returncode==2 and p.stderr and not p.stdout
                cases += [[*flag,pattern,'tree/a'] for flag,pattern in itertools.product([['-P'],['-inP'],['-oP'],['-cwP'],['-vxP']],[r'(?=x)',r'(?<=o)o',r'\bfoo\b',r'(o)\1',r'f\Ko+',r'\d+?',r'(?i)FOO',r'\p{L}+',r'(',r'[z-a]'])]
            bad=0
            extras=[]
            if name=='grep':
                Path('records').write_bytes('ab\ncd\0\0foo\0foo\nbar\0Été\nfoo\0bar'.encode())
                Path('links').mkdir()
                Path('links/file').symlink_to('../tree/a')
                Path('links/folder').symlink_to('../tree/sub')
                Path('links/cycle').symlink_to('.')
                Path('links/missing').symlink_to('missing-target')
                cases += [[flag,'foo','links'] for flag in ['-R','-r','-Rn','-Rl','--dereference-recursive']]
                cases += [[flag,pat,'records'] for flag,pat in itertools.product(
                    ['-z','--null-data','-zv','-zno','-zo','-zvo','-zc','-ziv','-zE','-zA1','-zB1','-zq','-zx'],
                    ['foo','^foo','foo$','^$','^ab.cd$','[[:space:]]','^','bar$','Été','.*'])]
                Path('classes').write_text('ABCabc_01 9\t\r!\nÉté ſıΠπ中٣ßǅ\n\u2003€😀\n\x01\x7f\n')
                for cls,locale,option,form in itertools.product(
                        'upper lower alpha alnum digit xdigit blank space cntrl graph print punct'.split(),
                        ['C','C.UTF-8'],['-o','-Eo','-Eio','-in'],['[[:%s:]]','[^[:%s:]]','[[:%s:][:digit:]_]']):
                    repeat = '+' if 'E' in option else r'\+'
                    extras.append(([option,form%cls+repeat,'classes'],dict(LC_ALL=locale)))
                extras += [(['--color=always','-ino','foo','tree/a'],settings) for settings in
                           [dict(GREP_COLOR='36'),dict(GREP_COLORS='mt=01;36:ne:ln=35'),dict(GREP_COLOR='33',GREP_COLORS='mt=32')]]
                extras += [(['foo','-n','tree/a'],dict(POSIXLY_CORRECT='1')),(['-f','-','tree/a'],{})]
            else:
                extras += [(['tree',flag,'nosuchuser'],dict(LC_ALL=locale)) for flag,locale in itertools.product(
                    ['-user','-group','-uid','-gid','-inum','-links','-used','-regextype','-perm','-newermt','-maxdepth','-type','-size'], ['C','C.UTF-8'])]
                extras += [(['tree','-maxdepth','0','-execdir','true','{}',';'],dict(PATH=path)) for path in
                           ['','.:/usr/bin','/usr/bin:','/usr/bin::/bin','relative:/bin']]
            for args,settings in extras:
                got=[]
                for path in ['/usr/bin/'+name,exe]:
                    p=subprocess.run([name]+args,executable=path,env=env|settings,input=b'foo\n',capture_output=True,timeout=10)
                    got.append((p.returncode,p.stdout,p.stderr))
                if got[0]!=got[1]: bad+=1; print(args,settings,got)
            for args in cases:
                def run(path):
                    if 'remove-link' in args:
                        Path('victim/sub').mkdir(parents=True,exist_ok=True)
                        Path('victim/sub/-name\n').touch()
                        if not Path('remove-link').is_symlink(): Path('remove-link').symlink_to('victim')
                    if args[0]=='delete':
                        Path('delete/sub').mkdir(parents=True)
                        Path('delete/sub/-a\nb').touch()
                        Path('delete/link').symlink_to('../tree',target_is_directory=True)
                    if 'out' in args: Path('out').write_bytes(b'old contents')
                    p=subprocess.run([name]+args, executable=path,env=env,capture_output=True,timeout=10)
                    if 'remove-link' in args: assert Path('remove-link').is_symlink() and not list(Path('victim').iterdir())
                    if 'out' in args: return p.returncode,p.stdout,p.stderr,Path('out').read_bytes()
                    if args[0]=='delete': assert not Path('delete').exists() and Path('tree/a').exists()
                    return p.returncode,p.stdout,p.stderr
                a,b=run('/usr/bin/'+name),run(exe)
                if a!=b:
                    bad+=1
                    if bad<=4: print(args,a,b)
            pipe_cases = [['-n','foo','tree/a'],['-r','foo','tree'],['-q','foo','tree/a']] if name=='grep' else [['tree'],['tree','-printf','%f']]
            for args in pipe_cases:
                rd,wr=os.pipe()
                os.close(rd)
                actual=[]
                for path in ['/usr/bin/'+name,exe]:
                    p=subprocess.run([name]+args, executable=path,env=env,stdout=wr,stderr=subprocess.PIPE,timeout=10)
                    actual.append((p.returncode,p.stderr))
                os.close(wr)
                if actual[0]!=actual[1]: bad+=1; print('pipe',args,actual)
            print(name,len(cases)+len(pipe_cases)+len(extras),'differences',bad,'handoffs',len(trap.read_bytes().splitlines()) if trap.exists() else 0,flush=True)
            if bad or trap.exists(): failed=True
            trap.unlink(missing_ok=True)
        finally: os.unlink(f.name)
sys.exit(failed)
PY
