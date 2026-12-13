"""用原式或等价方程复算。有限采样只补充解析中的全称证明。"""
from sympy import (symbols, sqrt, Interval, Union, oo, S, solveset, simplify,
                   Rational as Q, expand, Abs, log, FiniteSet)
x, t = symbols('x t', real=True)
R = S.Reals
def roots(expr, domain=R):
    return solveset(expr, x, domain)
def check(name, result, expected):
    assert result == expected, (name, result, expected)
    print(name, result)

check('PC01', ((-2+1)**2,(-2)**2+1), (1,5))
check('PC02', expand(1+(2*x-3)**2),4*x**2-12*x+10)
check('PC03',roots(Abs(x-1)<=3),Interval(-2,4))
check('PC04',sorted([(u-1)**2 for u in [-1,2,4]]),[1,4,9])
check('PC05',[(2*u+1)**2 for u in [-3,Q(-1,2),3]],[25,0,49])
check('PC06',Abs((-x)**3)-Abs(x**3),0)
check('PC07', [(-1)**n*2 for n in range(3)],[2,-2,2])
check('PC08',expand(((x+1)-1)**2),x*x)
check('PC09',roots(3-2*x>=0)&roots(3-2*x<=2),Interval(Q(1,2),Q(3,2)))
for k,n in [(-1,0),(0,2),(1,4),(2,3),(3,2)]:
    check('PC10 k='+str(k),len(roots(Abs(x*x-2)-k)),n)
def preimage(y):
    return roots(1-x-y,Interval.open(-oo,0))|roots(x-2-y,Interval(0,oo))
check('PC11 第一层',preimage(0),FiniteSet(2))
check('PC11 两次原像',Union(*(preimage(v) for v in preimage(0))),FiniteSet(-1,4))
check('PC12 真数等于1',roots(4-2**x-1),FiniteSet(log(3,2)))
check('PT01',S.One/(1-0),1)
a=[2,0,3,1]
check('PT02',[a[u] for u in a],[3,2,1,0])
check('PT03',roots(x*x>=4),Union(Interval(-oo,-2),Interval(2,oo)))
check('PT04',roots(x>=0)&roots(x<=1),Interval(0,1))
check('PT05',roots((x-2)/(x+1)>0),Union(Interval.open(-oo,-1),Interval.open(2,oo)))
check('PT06',roots(1-1/x>=-2)&roots(1-1/x<1),Interval(Q(1,3),oo))
check('PT07',roots(2*x-3>=-1)&roots(2*x-3<=4),Interval(1,Q(7,2)))
check('PT08',Interval(1,oo)-Interval(-1,1),Interval.open(1,oo))
check('PT09',[abs(u*u-4) for u in [-3,-2,0,2,3]],[5,0,4,0,5])
check('PT10',roots((sqrt(x)-2)**2-4,Interval.Lopen(0,9)),S.EmptySet)
check('PT11',[sqrt(3-u) for u in [0,3,3,-1]],[sqrt(3),0,0,2])
check('PT12',roots((Abs(x)-1)**2-1),FiniteSet(-2,0,2))
check('PT13',roots(x*x-1-2*(x-1))-FiniteSet(1),S.EmptySet)
check('PT14',expand(x*(2-x)+(x-1)**2),1)
check('PT15',expand(((2*x+1)-2)**2/4-Q(1,4)),x*x-x)
for k in [-1,0,1]:
    check('PT16 a='+str(k),roots(k*(x*x-1)**2),R if k==0 else FiniteSet(-1,1))
check('PT17 两左支在1处',[c*(2-1) for c in [1,2]],[1,2])
for k,n in [(-1,0),(0,1),(1,1),(sqrt(3),1),(Q(7,4),2),(2,1),(3,0)]:
    check('PT18 m='+str(k),len(roots(sqrt(4-x*x)-k,Interval.Ropen(-2,1))),n)
for k,n in zip(range(-2,3),range(5)):
    check('PT19 a='+str(k),len(roots(x**4-2*k*x*x+k*k-1)),n)
check('PT20',expand((x+t)+(-x+t)),2*t)
check('PT21',sqrt(x*x),Abs(x))
check('PT22',[u*u for u in [-2,-1]],[4,1])
check('PT23',roots((x+1)*(x+2),Interval.open(-oo,0))|roots(x*x,Interval(0,oo)),FiniteSet(-2,-1,0))
for b,n in [(-1,0),(0,4),(Q(3,16),6),(Q(1,4),3),(1,0)]:
    result=S.EmptySet
    for j in [-1,0,1,2]:
        result=result|roots((x-j)*(1-x+j)-b,Interval.Ropen(j,j+1)&Interval(-1,2))
    check('PT24 b='+str(b),len(result),n)

# F1 新增边界核对。全称结论参看配套逐题论证。
from itertools import combinations
check('入口', [dict(zip([1,2],[5,0])).get(u) for u in (2,4,1)], [0,None,5])
check('例1',roots((x+1)**2-(x**2+1)),FiniteSet(0))
first=(1/(1+t)).subs(t,x**2)
second=(1/t).subs(t,1+x**2)
check('例2 两种拆法',simplify(first-second),0)
check('例2 两个分母均非零',roots(1+x*x),S.EmptySet)
allowed=roots(4-x*x>=0)-roots(sqrt(4-x*x)-1)
check('例3',allowed,Interval(-2,2)-FiniteSet(-sqrt(3),sqrt(3)))
check('例4',[(3-v)**2 for v in (0,3,5)],[9,0,4])
check('例5 局部',expand((-x)**2-x**2),0)
check('例6 变号',simplify(-(1+(x+1)-(t+1))+(1+x-t)),0)
check('例7',roots((x*x-1)*(x*x-4)),FiniteSet(-2,-1,1,2))
check('例8', (roots(Abs(x)-1,Interval(-2,2)),roots(Abs(x-1),Interval(0,2))),
      (FiniteSet(-1,1),FiniteSet(1)))
check('PC09 两点',[(Q(3-u,2),v,u,3-2*v) for u,v in [(2,1),(0,-1)]],
      [(Q(1,2),1,2,1),(Q(3,2),-1,0,5)])
check('双轴',expand(8-(2-x)),6+x)
check('探针',expand(-4-(6-x)),x-10)
check('D1A',roots(x*x<=4),Interval(-2,2))
def records(ok):
    return [c for size in range(7) for c in combinations(range(1,7),size)
            if [i for i,v in enumerate((4,2,4,6,1,2),1) if v in c]==ok]
check('D1B 一',records([1,3,4]),[(4,6),(3,4,6),(4,5,6),(3,4,5,6)])
check('D1B 二',records([1,4]),[])
for k,count in [(-1,0),(0,oo),(1,2),(sqrt(3),2),(Q(7,4),1),(2,1),(3,0)]:
    solution=roots(sqrt(3-(3+3*x/2))-k, Interval(-2,0)) | roots(sqrt(2*x-2)-k, Interval(1,3))
    if k==0:
        check('D2A 平台',solution|Interval(0,1),Interval(0,1))
    else:
        check('D2A '+str(k),len(solution),count)
for k,count in [(-1,0),(0,2),(Q(1,2),4),(1,oo),(Q(3,2),2),(2,2),(Q(5,2),1),(3,1),(4,0)]:
    solution=roots(Abs(2*x-3)-k,Interval(0,2))|roots(Abs(4-x)-k,Interval(3,6))
    if k==1:
        check('D2B 停留',solution|Interval(2,3),Interval(2,3)|FiniteSet(1,5))
    else:
        check('D2B '+str(k),len(solution),count)
check('D3A 逆移',0-2,-2)
def observed(n):
    return None if n%3==0 else n%2
check('D3B 模六穷尽',[k for k in range(1,7) if all(observed(n)==observed(n+k) for n in range(6))],[6])
print('算例及边界复核通过')
