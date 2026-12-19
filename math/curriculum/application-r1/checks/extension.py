"""F1 新增数学检验，通用证明与发放条件另见 19、38 和外层解答。"""
from pathlib import Path
from collections import Counter
import csv
import sys
import sympy as s
import pymupdf as pdf

if not __debug__:
    raise RuntimeError('请启用断言')
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1])/'pdf'
rows=list(csv.DictReader(next(root.glob('21*csv')).open()))
assert {r['主族'] for r in rows}=={f'APP-SHELL-{j:02}' for j in range(1,11)}
assert [r['位置'] for r in rows]==[k+str(j+1) for k,n in zip('示引减独变迁',[3,4,4,4,3,2]) for j in range(n)]
print('十族与二十个训练位置通过')
counts=Counter(r['覆盖'] for r in csv.DictReader(next(root.glob('05*csv')).open()))
assert counts['COMPLETE']==335 and counts['MATHEMATICAL_CORRECTION_REQUIRED']==3
print(dict(counts))
x,a=s.symbols('x a',real=True)
Q=s.Rational
I=s.Interval
assert s.expand((2*x-3)*(x+4)-(x-1)**2)==x**2+7*x-13
assert s.expand((x+1)**2-3*(x+1)+1)==x**2-x-1
assert s.solve(x**2-5*x+6,x)==[2,3] and s.expand((x-3)*(x-4))==x**2-7*x+12
assert s.solveset((x-3)**2,x,s.S.Reals)=={3}
assert [((t-3)**2+2) for t in (2,4)]==[3,3]
assert [s.sin(t*s.pi/6) for t in (1,5,13,17)]==[Q(1,2)]*4
assert I(-4,2).intersect(I(-1,5))==I(-1,2)
print('库题运算、非单射见证、潮汐端点与参数交集通过')
assert s.solve(2*x+1-7,x)==[3] and s.solve(3*a+1-7,a)==[2]
assert s.solve(x-(2-2*x),x)==[Q(2,3)]
assert s.solve(x+2+3*x,x)==[-Q(1,2)]
assert s.solve((3*x-1)**2-4,x)==[-Q(1,3),1]
assert I(1,Q(5,3)).intersect(I.open(Q(3,2),s.oo))==I.Lopen(Q(3,2),Q(5,3))
assert s.solveset(x*x-1>0,x,s.S.Reals).intersect(s.solveset(x*x-1<2,x,s.S.Reals))==(
    I.open(-s.sqrt(3),-1)|I.open(1,s.sqrt(3)))
assert s.expand((x*x-2)**2-(a-2)**2-(x*x-a)*(x*x+a-4))==0
for v,n in zip([-1,0,1,2,3,4,5],[2,3,4,2,4,3,2]):
    assert len(s.solveset((x*x-2)**2-(v-2)**2,x,s.S.Reals))==n
print('参数角色、中心、独立题与迁移临界分支通过')
with pdf.open(out/'S3-key.pdf') as doc:
    answer=''.join(doc[1].get_text().split()).split('单发甲')[1].split('单发乙')[0]
    assert f'收到9就给{9-4}。' in answer
    assert {t*t-4*t for t in s.solve((x-2)**2-9,x)}=={5}
print('单发甲实际答案与两路原输入计算一致')
