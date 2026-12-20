"""四次各从同一干净源码副本出发，先跑未污染对照。"""
import subprocess as sp
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

source=Path(sys.argv[1]).resolve()
old=sys.argv[2]=='父版'
cases=[
 ('05*csv','x_2-x_1)>0','x_2-x_1)<0','F29,'),
 ('prototypes/S3-1-response.typ','说明理由。','先把右式写成 $(t-2)^2-4$ 再作答。',''),
 ('prototypes/S3-key.typ','收到 9 就给 5','收到 9 就给 6',''),
 ('33*csv','FORMULA_UNCERTAIN','VERIFIED_VISUAL','"A16"')]
for n,case in enumerate([None]+cases):
 with TemporaryDirectory() as tmp:
    root=Path(tmp)/'src'
    shutil.copytree(source,root)
    if case:
        pattern,a,b,tag=case
        p=next(root.glob(pattern))
        lines=p.read_text().splitlines(True)
        matches=[i for i,l in enumerate(lines) if l.startswith(tag) and a in l]
        assert len(matches)==1,(a,matches)
        i=matches[0]
        lines[i]=lines[i].replace(a,b,1)
        p.write_text(''.join(lines))
    for test in ('verify','supplement','sheets'):
        args=[sys.executable,'-B','checks/'+test+'.py']
        if test=='sheets':args.append(tmp+'/out')
        r=sp.run(args,cwd=root,text=True,capture_output=True)
        if r.returncode:break
    print('原样ABCD'[n+1] if n else '原样', '通过' if not r.returncode else r.stderr.splitlines()[-1],flush=True)
    assert (r.returncode==0)==(old or n==0)
    if r.returncode:assert '审定' in r.stderr
