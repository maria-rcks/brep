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
                cases += [['delete','-depth','-print','-delete']]
                Path('roots').write_bytes(b'tree/a\0tree/sub/-x\ny\0')
                cases.append(['-files0-from','roots','-print0'])
            if name=='grep':
                for flag in ['-P','--perl-regexp','-inP']:
                    p=subprocess.run([name,flag,'(?=x)'],executable=exe,env=env,input=b'x\n',capture_output=True,timeout=10)
                    assert p.returncode==2 and b'Perl-compatible' in p.stderr and not p.stdout
            else:
                for args in [['-L','alias','-delete'],['-H','alias','-exec','true','{}',';']]:
                    p=subprocess.run([name]+args,executable=exe,env=env,capture_output=True,timeout=10)
                    assert p.returncode==1 and b'unsupported' in p.stderr and Path('tree/a').exists()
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
                    if args[0]=='delete':
                        Path('delete/sub').mkdir(parents=True)
                        Path('delete/sub/-a\nb').touch()
                        Path('delete/link').symlink_to('../tree',target_is_directory=True)
                    if 'out' in args: Path('out').write_bytes(b'old contents')
                    p=subprocess.run([name]+args, executable=path,env=env,capture_output=True,timeout=10)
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
