"""补充核验。可选参数为本地公开预览索引缓存，绝不下载媒体。"""
import csv
import hashlib
import itertools
from pathlib import Path
import struct
import sys
import sympy as s

if not __debug__:
    raise RuntimeError("请启用断言")
root=Path(__file__).resolve().parents[1]
x,t,u,a=s.symbols("x t u a",real=True)
Q=s.Rational
I=s.Interval
oo=s.oo


def zero(expr):
    return s.simplify(expr)==0


def ok(label,*items):
    for i,item in enumerate(items,1):
        assert item,(label,i,item)
    print("通过",label)


def table(n):
    return list(csv.DictReader(next(root.glob(n+"_*.csv")).open()))


def region(*items):
    return s.reduce_inequalities(items,x).as_set()


def f(z):
    return z**2+2*z+3


def q(z):
    return z**2+1


def b(z):
    return 2*z+1


ok("01 同步改名",zero((a*x+1).subs(x,t)-a*t-1),2**2+1!=2*3+1,
   zero(f(t).subs(t,a)-f(a)),len(table("28"))==20)
ok("02 方框与漏代", [f(z) for z in (2,-1,0,f(0))]==[11,2,3,18],
   zero(f(x+1)-x**2-4*x-6),zero(f(2*x-3)-4*x**2+8*x-6),
   zero(f(x-1)-x**2-2),f(1)!=1**2+2*0+3,s.log(4,2)==s.sqrt(4)==Q(6,3))
ok("03 输入输出五反例",q(2)!=q(1)+1,q(0)!=2*q(0),q(0)!=-q(0),
   q(1)!=q(1)**2,q(q(0))!=q(0)**2,[q(1),q(1)**2,q(q(1))]==[2,4,5],
   zero(x+1+3-(x+3)-1),zero(3*(2*x)-2*(3*x)),zero((-x)**3+x**3),
   zero((x**2)**3-(x**3)**2),zero((x**2)**2-x**4))
ok("04 量词",s.solve(b(x)-7,x)==[3],s.solve(2*a+1-7,a)==[3],s.solve(3*a+1-7,a)==[2],
   zero(a*x+1-b(x)-(a-2)*x),zero((a*x+1).subs(x,-a)-1+a**2),
   zero((a*x+1).subs(a,-x)-1+x**2),zero((a*x).subs(x,0)),zero((a*x).subs(a,0)))
ok("05 接续域与换序",b(3)**2==49,b(1)**2==9,b(1**2)==3,region(b(x)-1>=0)==I(0,oo),
   s.calculus.util.function_range(b(x),x,I(0,oo))==I(1,oo),
   q(-1)==q(1),zero(q(s.sqrt(t-1))-t),s.solveset(q(x),x,domain=s.S.Reals)==s.EmptySet)
pairs={1:2,2:5,3:4,4:7}
ok("06 有限图与实际像",{i-1:pairs[i] for i in pairs}=={0:2,1:5,2:4,3:7},
   Q(1,2) not in pairs,pairs[s.sqrt(4)]==pairs[1+1]==5,zero(b(x+1)-2*x-3),
   zero((2*t-1).subs(t,x+1)-b(x)),region(x-1>=0)==I(1,oo),2*2-1==3)
ok("07 甲与限域",zero((b(x)-1)/2-x),zero(b((t-1)/2)-t),
   s.calculus.util.function_range(b(x),x,I(0,oo))==I(1,oo))
ok("08 乙丙及补支",s.calculus.util.function_range(x**2,x,s.S.Reals)==I(0,oo),
   zero((-x)**2+1-(x**2+1)),zero(s.sqrt(x**2)-abs(x)),abs(-2)==abs(2),abs(0)+1!=0,
   zero(s.sqrt((x-1)**2)-abs(x-1)),zero(abs(x)**2-x**2))
ok("09 丁冲突与限制",(-1)**2==1**2,-1!=1,(0-1)**2==(2-1)**2,0!=2,
   s.refine(s.sqrt(x**2),s.Q.nonnegative(x))==x)
ok("10 不得像外定值",s.calculus.util.function_range(3-2*x,x,I(0,2))==I(-1,3),
   zero((11-(3-2*x))/2-(x+4)),Q(12,2)+Q(8,2)==10,4 not in I(-1,3),
   Q(11,2)+1!=Q(11,2),zero((x-2)**2-4-(x**2-4*x)),9-4==5,
   s.calculus.util.function_range((x-2)**2,x,s.S.Reals)==I(0,oo))
ok("11 不可消去",q(-2)==q(2),-2!=2,abs(-3)==abs(3))
ok("12 未知对应与题链甲",f([2,0,2][0])==f([2,0,2][2])==11,
   f(0) not in range(3),2+9==11,3+9!=11)
domain=[3*x-1>=0,3*x-1<=4,5-x>=0,5-x<=4]
ok("题链乙",region(*domain)==I(1,Q(5,3)),region(*domain,3*x-1<5-x)==I.Ropen(1,Q(3,2)),
   region(*domain,3*x-1>5-x)==I.Lopen(Q(3,2),Q(5,3)),-1>-2,1>-2)
z=(x+1)*(5-x)
ok("题链丙", [z.subs(x,j) for j in (-1,5,1,3)]==[0,0,8,8],zero(z.subs(x,4-x)-z),
   4-4==0,7%2==1,8%2==0,all(i%2==(2-i)%2==(4-i)%2 for i in range(2)))
ok("题链丁",{j for j in range(-2,3) if j*j==4}=={-2,2},zero(abs(-x)+1-(abs(x)+1)),
   4+1==5,0+1!=0)


def maps(n,m):
    return list(itertools.product(range(m),repeat=n))


count=0
for i,j,k in itertools.product(range(4),repeat=3):
    for g,h in itertools.product(maps(i,j),maps(i,k)):
        consistent=all(g[r]!=g[v] or h[r]==h[v] for r,v in itertools.product(range(i),repeat=2))
        actual=sum(tuple(l[y] for y in g)==h for l in maps(j,k))
        assert actual==(k**(j-len(set(g))) if consistent else 0)
        count+=1
print("含空集及单元素目标的穷举，输入映射与指定输出对",count)
ok("扩展与参数",zero((2*x**2+1).subs(x,-x)-(2*x**2+1)),
   zero(((x**2+a*x+1).subs(x,2+t)-(x**2+a*x+1).subs(x,2-t))-(8+2*a)*t),
   zero((1+t)-2/t+1-t+2/t-2),zero((t+1)*2**t/2**t-t-1),
   zero((x**2-1)**2+3-(x**4-2*x**2+4)),region(x>0,x<=Q(1,2),1-2*x+3*x*x>=1)==s.EmptySet,
   zero((x/(x+1))/(1-x/(x+1))-x))
rows=table('31')
refs={r['来源']:r for r in rows}
seen={k for k,r in refs.items() if r['证据']=='VERIFIED_VISUAL'}
ok("公开目录",len(refs)==len(rows)==29,seen=={'A'+str(i) for i in [15,16,19,20,21,22,23,24,25]},
   all(r['发布者']=='一数 14229967' and r['证据'] in ['VERIFIED_VISUAL','CATALOGUE_ONLY'] for r in rows),
   [int(refs['A'+str(i)]['秒']) for i in range(15,26)]==[1473,3090,2299,2430,2632,819,2300,3022,2488,2243,2979])
steps=table('33')
assert len(steps)==23 and {r['来源'] for r in steps}==seen
for r in steps:
    k=r['来源']
    assert r['证据'] in ('VERIFIED_VISUAL','FORMULA_UNCERTAIN','DIAGRAM_REQUIRED')
    assert 0<=int(r['甲附近秒'])<int(r['乙附近秒'])<int(refs[k]['秒'])
    if len(sys.argv)>1:
        raw=(Path(sys.argv[1])/(k[1:]+'-0')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==refs[k]['预览索引SHA256']
        for end in '甲乙':
            assert struct.unpack_from('>H',raw,2*int(r['格'+end]))[0]==int(r[end+'附近秒'])
print("过渡记录证据及范围通过",len(steps),"已核原索引" if len(sys.argv)>1 else "未附预览缓存，不重验索引")
ok("新增编号隔离",not {r['暂号'] for r in table('12')}&{r['索引'] for r in table('05')})
ok("反推单元与练2", s.solveset(s.Eq(x**2,(2*x)**2),x,domain=s.S.Reals)=={0},
   s.solveset(s.Eq((1+s.sqrt(x)-2)**2,4),x,domain=s.S.Reals)=={9},
   s.solveset((s.sqrt(x)-1)**2<=4,x,domain=I(0,oo))==I(0,9),
   (1+s.sqrt(1)-2)**2!=4,-(3+1)>-(2*3-1),not (0>0))
ok("指对数及乘商",zero(x*(t**2+t)-t*(x**2+x)-x*t*(t-x)),2**2+2==6,
   zero((s.log(t,2)+t-4).subs(t,4)-2),
   zero((2**t*(t+1))/2**t-(t+1)),zero((x-1)**2+1-x**2+2*x-2),
   zero((a*x-1)/(x+2)-a+(2*a+1)/(x+2)),Q(101,100)**69<2<Q(101,100)**70)
ok("极点和变换",s.cancel((x-1)/(x+1)).subs(x,-1)==s.zoo,
   zero((x-1-x-1)/(x+1)+2/(x+1)),zero(((x-1)/(x+1)-1)/((x-1)/(x+1)+1)+1/x),
   zero(1/(1-1/x)-x/(x-1)),zero(1/(1-(1-x))-1/x),
   s.solve(s.Eq(x,x/(x-1)),x)==[0,2],s.solve(s.Eq(x,1-x),x)==[Q(1,2)])
ok("增量与迭代",zero(1/(x-x**2)-1/x-1/(1-x)),
   zero(1/(x-x**3)**2-1/x**2-(2-x**2)/(1-x**2)**2),
   zero((t+1)*t*(t-1)-t*(t-1)*(t-2)-3*t*(t-1)),
   zero(s.diff(s.exp(-x**-2),x)-2*x**-3*s.exp(-x**-2)))
ok("例与练去向",all(r['最终去向'] in {'学生教学复用','修正后学生教学复用','改为引导练习','改为独立练习','教师补充例集','保留给HV教师材料'} for r in table('04')))

assert hashlib.sha256(next(root.glob('33_*.csv')).read_bytes()).hexdigest()==(
    'e2f3e42d75e194fb58a5943ce2c3ebb99ec0cabb3aee0272492f54c4cd469c97'
), '审定观察记录变化，须补支持证据并重新审查'
print('通过 观察记录与冻结证据等级一致')
