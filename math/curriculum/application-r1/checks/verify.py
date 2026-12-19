"""精确算式、边界与反例。对连续域的全称推理还须配合 03、09、10、15、25。"""
import csv
from pathlib import Path
import sympy as s

if not __debug__:
    raise RuntimeError("不能禁用断言")
root = Path(__file__).resolve().parents[1]
x, t, u, v, a, b, c, d = s.symbols("x t u v a b c d", real=True)
Q = s.Rational
I = s.Interval
oo = s.oo


def eq(z):
    return s.simplify(z) == 0


def region(*rules):
    return s.reduce_inequalities(list(rules), x).as_set()


def ok(name, *conditions):
    for j, condition in enumerate(conditions):
        assert condition, (name, j+1, condition)
    print("通过", name)


def table(n):
    with next(root.glob(n+'_*.csv')).open() as f:
        return list(csv.DictReader(f))


def orbit(f, start, n):
    seq = [s.sympify(start)]
    for _ in range(n):
        seq.append(s.cancel(f(seq[-1])))
    return seq


def R(z):
    return 1/(1-z)


def H(z):
    return (z-1)/(z+1)


def P(z):
    return z*(z-1)


def distance(z):
    r = z % 2
    return min(r, 2-r)


def signed(z):
    return (-s.Integer(1))**(z//2)*(1+z%2)


ok("例1、C反射", s.solve([2*u+v-2*x, u+2*v+2*x], [u,v]) == {u:2*x,v:-2*x},
   eq(2*(2*x)-2*x-2*x))
ok("例2", eq(2*(x+1)-(3-x)-(3*x-1)), eq(x+1+3-x-4), 2*2-2 != 3+1)
trip = orbit(R,2,3)
F = lambda z:(4*z-2*R(z)+R(R(z)))/9
ok("例3、C循环", trip == [2,-1,Q(1,2),2], eq(R(R(R(x)))-x),
   [F(i) for i in trip[:3]] == [Q(7,6),-Q(1,3),-Q(1,3)], eq(2*F(x)+F(R(x))-x),
   s.Matrix([[2,1,0],[0,2,1],[1,0,2]]).det()==9)
ok("例4", eq(2*(s.sin(x)**2-Q(1,3))+s.cos(x)**2-Q(1,3)-s.sin(x)**2))
grid = [Q(j,8) for j in range(-128,129)]
ok("例5修正与B", all(distance(z)==distance(2-z)==distance(4-z) for z in grid),
   all(distance(z)==z for z in grid if 0<=z<=1), distance(2027)**2-1==0,
   eq((x+1)*(5-x)-(5-x)*(1+x)), (-1)*(-3)*2==6, 3*1*10==30)
# 真正的最小性依靠取值 1 的原像，非网格排除。
ok("例6", signed(11)==-2, all(signed(z+2)==-signed(z) for z in grid),
   all((signed(z)==1)==(z%4==0) for z in grid), region(x>=0,x<2,x+1<=1)==s.FiniteSet(0))
ok("例7、D递推", [P(j)+2 for j in range(1,6)]==[2,4,8,14,22],
   eq(P(x+1)-P(x)-2*x),eq(s.summation(2*t,(t,1,x-1))-P(x)),
   eq(s.sin(2*s.pi*(x+1))-s.sin(2*s.pi*x)),P(Q(1,2))+2==Q(7,4))
ok("例8", 1<=Q(10,8)<2, 27*Q(10,8)==Q(135,4))
ok("例9、补例15", region(x>3,x*(x-3)<=4)==I.Lopen(3,4),
   region(x>3,x*(x-3)<=1)==I.Lopen(3,(3+s.sqrt(13))/2),s.log(4,2)==2)
ok("例10、A与补例08", eq((u-v)*2+u-v-3*(u-v)),eq(2*(x-1)+2-2*x),
   region(x-1>1)==I.open(2,oo),eq((3-2*(x-1))+2*x-5),2-1==1,
   eq((4*x-4)-3*x-(x-4)),region(x-4<=-2)==I(-oo,2),
   eq(c*(x-d)+c*d-c*x))
ok("例11及A乘积", region(x-1>0,x-1<2)==I.open(1,3),
   s.log(4,2)==2,region(x>0,x>4)==I.open(4,oo),2*3==6)
f = a*x**3+b*s.sin(x)+2
ok("例12",eq(f+f.subs(x,-x)-4),4-7==-3)
ok("例13",region(abs(x-1)<2)==I.open(-1,3))
ok("例14",region(abs(x-1)<2,abs(2*x-1)<2,x-1<1-2*x)==I.open(-Q(1,2),Q(2,3)))
ok("例15",region(x-1>0,x-1<=2)==I.Lopen(1,3))
ok("例16与补例07", eq(2*(4-x)-8+2*x),s.solve(x-(4-x),x)==[2],
   3**2+4==13, [3**j+2*j-3**(4-j)-9+2*j for j in [2,3]]==[-1,27],eq(c/2-(c-c/2)))
ok("例17",9>8,Q(9,4)>2,Q(1,2)>Q(3,10)>0)
ok("例18",s.solve(c-s.integrate((1+c)*t**2,(t,0,1)),c)==[Q(1,2)],
   eq(x+s.integrate(x*t*3*t/2,(t,0,1))-3*x/2))
f = s.cosh(x)
ok("例19",eq((f.diff(x)+f.subs(x,-x)).rewrite(s.exp)-s.exp(x)),f.subs(x,0)==1)
V = s.Matrix([[a,1,1,0],[1,a,0,1],[1,0,a,1],[0,1,1,a]])
J = lambda z:(4*z+1/z)/3
ok("例20",s.factor(V.det())==a**2*(a-2)*(a+2),V.subs(a,3).det()==45,
   V.subs(a,2).rank()==3,eq(3*J(x)+J(-x)+J(1/x)-3*x-2/x),
   s.Matrix([[4,1],[1,4]]).det()==15)
ok("例21",orbit(H,2,4)==[2,Q(1,3),-Q(1,2),-3,2],
   s.Matrix([[2,-1,0,0],[0,2,-1,0],[0,0,2,-1],[-1,0,0,2]]).inv()[0,0]==Q(8,15))
six = [x,1-x,1/x,R(x),(x-1)/x,x/(x-1)]


def matrix(z):
    pts=list(dict.fromkeys(s.cancel(e.subs(x,z)) for e in six))
    A=3*s.eye(len(pts))
    for j,p in enumerate(pts):
        for y in (1-p,1/p):
            A[j,pts.index(s.cancel(y))]+=1
    return A


B=lambda y:y+R(y)
ok("例22",eq(B(1-x)+B(1/x)-(1-x+2/x+x/(x-1))),
   matrix(2).rank()==3,matrix(x).rank()==6,
   all(any(eq(g.subs(x,h)-w) for w in six) for g in six for h in six))
ok("练1、补例02",region(2*x-1>3)==I.open(2,oo),region(2*x-1>-1)==I.open(0,oo))
ok("练2",region(abs(x+1)<3,abs(2*x-1)<3)==I.open(-1,2),
   region(abs(x+1)<3,abs(2*x-1)<3,x+1<2*x-1)==s.EmptySet)
ok("练3",region(x-2<=6-3*x)==I(-oo,2))
ok("练4",region(abs(x+1)<=3)==I(-4,2))
ok("练5",region(x-2>0,x-2>4)==I.open(6,oo))
ok("练6",eq(3*(6-x)-18+3*x), s.solve(x-(6-x),x)==[3],2**3+9==17)
rec=lambda z:(2*z+1/z)/3
ok("C倒数、奇部",eq(2*rec(x)-rec(1/x)-x),rec(s.Integer(2))==Q(3,2),
   rec(Q(1,2))==1,eq(x**2+x+(-x)**2-x-2*x**2))
ok("补例01与限域",region(2*x-1>x+3)==I.open(4,oo),
   region(2*x-1<x+3)==I.open(-oo,4),
   region(2*x-1>=0,2*x-1<=7,x+3>=0,x+3<=7)==I(Q(1,2),4))
ok("补例03",region(x-1>1-2*x)==I.open(Q(2,3),oo),eq(3+x+3-x-6))
ok("补例04",region(abs(x-1)<abs(2*x+3))==I.open(-oo,-4).union(I.open(-Q(2,3),oo)),
   region(abs(x-1)>abs(2*x+3))==I.open(-4,-Q(2,3)))
for axis,lo in [(2,2),(1,Q(4,3))]:
    z=(2*x-3-axis)**2-(x+1-axis)**2
    ok("补例05与变轴"+str(axis),eq(z-3*(x-4)*(x-lo)),
       region(z<0)==I.open(lo,4),s.solve(z,x)==[lo,4])
ok("补例06及变底",region(x+1>0,x+1<=4**2)==I.Lopen(-1,15),
   region(x+1>0,x+1>=Q(1,16))==I(-Q(15,16),oo),region(x+1>0,x+1<=4)==I.Lopen(-1,3))
ok("补例09",s.solve((2*x-1)**2-(x+3)**2,x)==[-Q(2,3),4],
   s.solve((2*x-1)**2-(x-Q(1,2))**2,x)==[Q(1,2)])
ok("补例10甲乙",region(2*x-1<=0,x+3<=0)==I(-oo,-3),
   region(1/(x-1)>1/(x+2))==I.open(-oo,-2).union(I.open(1,oo)),
   region(1/(x-1)<1/(x+2))==I.open(-2,1))
q=(x+1)*(5-x)
ok("补例11",eq(q-9+(x-2)**2),s.calculus.util.function_range(q,x,I(-1,5))==I(0,9),
   eq(q.subs(x,2+t)-(9-t**2)),s.solve(q-9,x)==[2],s.solve(q,x)==[-1,5])
ok("补例12",eq(x+4/x-4-(x-2)**2/x),eq(x+4/x+4-(x+2)**2/x))
ok("补例13、14与参数化",eq((x**2+c*x)+((-x)**2-c*x)-2*x**2),
   eq(P(x+1)+b-P(x)-b-2*x),P(Q(1,2))+c+Q(1,4)==c)
ok("原题与推广",region(3*x-1>=0,3*x-1<=4,5-x>=0,5-x<=4,3*x-1<5-x)==I.Ropen(1,Q(3,2)),
   region(abs(2*x)>abs(x-3))==I.open(-oo,-3).union(I.open(1,oo)),
   eq((x+t)**2-x*x-t*t-2*x*t),eq(a*(x-b/(1-a))+b/(1-a)-(a*x+b)),
   eq(s.tan(s.pi/5)**2-(5-2*s.sqrt(5))),
   eq(s.diff(s.log(1+x)-x+x*x/2,x)-x**2/(1+x)))
for n in [4,5,6]:
    z=s.tan(s.pi/n)
    T=s.Matrix([[1,-z],[z,1]])
    power=(T**n).applyfunc(s.simplify)
    ok("射影阶"+str(n),power[0,1]==0,power[0,0]==power[1,1],
       all(s.simplify((T**j)[0,1])!=0 for j in range(1,n)))
M=s.Matrix([[a,b],[b,a]])
ok("行列式及退化",eq(M.det()-a*a+b*b),
   s.Matrix([[1,1,2],[1,1,-2]]).rank()==2,
   s.Matrix([[1,-1],[-1,1]]).rank()==1,M.subs({a:0,b:0}).rank()==0)
ok("负测01 初始段冲突",0**2-1!=2**2-1)
ok("负测02 周期未必最小",all(z%2==(z+4)%2==(z+2)%2 for z in range(6)),0%2!=1%2)
ok("负测03 跨段", -1<1,(-1)+3>1-3,1/(-1)<1/1)
ok("负测04 不可消去",(-1)**2==1**2,max(-9,0)==max(-1,0))
ok("负测05 漏域", 0<Q(3,2),3*0-1<0)
ok("负测06 非法代入",s.denom(R(x)).subs(x,1)==0, R(s.Integer(0))==1)
ok("负测07 回返不定解",eq(x**2+x+(-x)**2-x-2*x**2),1+1!=1)
ok("负测08 奇异仍相容",s.ones(2,2).rank()==s.Matrix([[1,1,2],[1,1,2]]).rank()==1)
ok("负测09 整数样本",s.sin(2*s.pi*s.Symbol("k",integer=True))==0,s.sin(2*s.pi/4)==1)
ok("负测10 短轨",len(set(e.subs(x,2) for e in six))==3,len(six)==6)
audit=table('05')
def eligible(r):
    return r['可独立选法']=='有条件' and '指定' not in r['方法提示与情境'] and r['证据上限或用途'].startswith(('E3','E4','E5'))
r=next(row for row in audit if row['索引']=='F29')
ok("负测11 方法泄露",not eligible(r),not eligible(dict(r,可独立选法="有条件",证据上限或用途="E3")),
   eligible(next(row for row in audit if row['索引']=='PC11')))
from build import independent
ok("负测12 答案隔离",independent("独立作答　写出理由"),not independent("独立作答　教师讲解　答案"))
assert [r["题"] for r in table("04")]==["例"+str(i) for i in range(1,23)]+["练"+str(i) for i in range(1,7)]
for name,key,count in [('04','题',28),('05','索引',438),('12','暂号',44),('24','编号',17)]:
    rows=table(name)
    ok(name+" 行数与唯一键",len(rows)==len({r[key] for r in rows})==count,
       all(all(r.values()) and None not in r for r in rows) if name!="05" else all(r["题源"] and r["边界"] for r in rows))
print("检查结束。全称结论、变式教学层级与首答情境须结合人工审读。")

from hashlib import sha256
assert sha256(next(root.glob('05_*.csv')).read_bytes()).hexdigest()==(
    'd1b89c07ce12007330abdb447ee99697d9728bebd884146fdfc7b837d94eb32b'
), '审定矩阵有变，须重新对读源题及答案'
assert '(x_2-x_1)>0' in r['条件与原题'] and r['主法']=='正差商还原输入'
print("通过 审定矩阵及 F29 方向")
