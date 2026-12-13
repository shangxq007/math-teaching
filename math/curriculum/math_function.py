"""独立枚举与符号核对。区间全称证明另见审阅包。"""
from itertools import product, combinations
from sympy import symbols, solveset, Interval, S, FiniteSet, sqrt, expand, Union
x=symbols('x', real=True)
def check(i,actual,expect):
    assert actual==expect,(i,actual,expect)
    print(i,actual)
def valid(p,a,b):
    return set(p)<=set(product(a,b)) and all(sum(i==u for i,j in p)==1 for u in a)
a={1,2,3}
b={0,1,2}
ab=set(product(a,b))
r={(1,1),(2,1),(3,0)}
check('九点与三图',(len(ab),[valid(s,a,b) for s in (r|{(2,2)},r,r-{(3,0)},r-{(3,0)}|{(3,4)})]),(9,[False,True,False,False]))
check('F01',set(product([-1,1],[0,2])),{(-1,0),(-1,2),(1,0),(1,2)})
check('F02',{p for p in ab if sum(p)==3},{(1,2),(2,1),(3,0)})
c={-1,0,1}
check('F03',{p for p in product(c,{0,1}) if valid({(-1,1),(0,0),p},c,{0,1})},{(1,0),(1,1)})
check('F04',[valid({(-1,2),(0,2),(2,0)},d,b) for d in ({-1,0,2},{-1,0,1,2},{-1,0})],[True,False,False])
check('F05',[valid([(u,u+1) for u in d],d,t) for d,t in ((b,b),({0,1},b),(b,a))],[False,True,True])
check('F06',valid({(v,u) for u,v in r},b,a),False)
points={(0,1),(2,1),(2,2)}
check('F07',{p for p in points if valid(points-{p},{0,2},{1,2})},{(2,1),(2,2)})
check('F08',[(len(a)*len(t),valid([(u,v) for u,v in product(a,t) if v==1],a,t)) for t in (b,a|b,{0,2})],[(9,True),(12,True),(6,False)])
check('F09',r & set(product({1,3},b)),{(1,1),(3,0)})
def sol(expr,domain=S.Reals):return solveset(expr,x,domain)
check('F10',sol(x+1<3,Interval(0,2)),Interval.Ropen(0,2))
check('F11',[sol(x*x-k,Interval(-2,2)) for k in (0,1,4)],[FiniteSet(0),FiniteSet(-1,1),FiniteSet(-2,2)])
check('F12',(expand((x-2)**2),sqrt((-1)**2)),(x*x-4*x+4,1))
check('F13',(expand((x-2)*(x+2)),sol(x-2)),(x*x-4,FiniteSet(2)))
check('F14',[{2,0,2}<=t for t in ({0,2},b,{1,2})],[True,True,False])
check('F15',[(u*u,1-u*u) for u in sorted(c)],[(1,0),(0,1),(1,0)])
check('互译',{(i,1-(i-1)*(i-2)//2) for i in a},r)
def receives(v):return sol(v>=1)&sol(v<=4)
check('F16',(receives(x-2),5-2),(Interval(3,6),3))
check('F17',(receives(4-x*x),sol(4-x*x-3)),(Interval(-sqrt(3),sqrt(3)),FiniteSet(-1,1)))
check('F18',receives(sqrt(x-1)),Interval(2,17))
check('F19',(receives(x*x),receives(S(3))),(Union(Interval(-2,-1),Interval(1,2)),S.Reals))
check('F20',sol(x+2-x),S.EmptySet)
check('F21',sol(x+2-1,Interval(-2,0))|sol(1-x-1,Interval.Lopen(0,1)),FiniteSet(-1))
check('F22',sol(-x-2,Interval.Ropen(-3,-1))|sol(S.Zero,Interval(0,2)),FiniteSet(-2)|Interval(0,2))
check('F23',Interval.Lopen(0,10)-Interval.Lopen(0,5),Interval.Lopen(5,10))
u=dict(enumerate([1,3,0]));v=dict(enumerate([2,0,1]))
check('查表',[(v.get(u[i]),u.get(v[i])) for i in range(3)],[(0,0),(None,1),(2,3)])
check('X01',set(product([-2,4],[0,5,7]))-{(-2,5),(4,5),(4,0),(-2,7)},{(-2,0),(4,7)})
cards={(1,0),(2,1),(2,0),(3,2),(3,1)}
check('X02',{frozenset(cards-set(q)) for q in combinations(cards,3) if valid(q,a,{0,1})},{frozenset({(3,2),(2,j)}) for j in (0,1)})
check('X03',[(i*i-i,(i+1)*i*(i-2)) for i in [2,-1,0,1]],[(2,0),(2,0),(0,0),(0,-2)])
u={-1:1,0:-1,1:0};v={-1:0,0:2,1:-1}
check('X04',[(v.get(u[i]),u.get(v[i])) for i in [0,1]],[(0,None),(2,1)])
