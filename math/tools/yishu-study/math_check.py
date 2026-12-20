"""独立建立数学模型，不执行识别文字。用纸面核准片段检查符号回归。"""

import sys
from pathlib import Path

import sympy as s

from verify import consistent, require, tables

x, t, a, b, m, k = s.symbols("x t a b m k", real=True)
R = s.S.Reals
I = s.Interval
oo = s.oo


def eq(left, right):
    require(s.simplify(left - right) == 0, f"不等 {left} {right}")


def solution(expr):
    return s.solve_univariate_inequality(expr, x, relational=False)


def check():
    f = lambda x: 2 * x + 1
    p = lambda x: 3 * x - 2
    r = lambda x: 3 * x + 2
    assert p(-1) == -5 and [f(v) for v in (2, 3, -2, -3, 0, -1)] == [
        5,
        7,
        -3,
        -5,
        1,
        -1,
    ]
    eq(f(b), 2 * b + 1)
    eq(f(a + 1), 2 * a + 3)
    eq(f(a) + 1, 2 * a + 2)
    eq(f(2 * a - 1), 4 * a - 1)
    assert [f(z) for z in (-1, 0, 3) if z in I(0, 3)] == [1, 7]
    eq(f(f(x)), 4 * x + 3)
    assert (f(1), f(f(1)), f(f(-1))) == (3, 7, -1)
    assert s.solve(f(t) - t, t) == [-1]
    eq(2 * (b - 3), 2 * b - 6)
    eq((a + 1) ** 2 + (a + 1), a * a + 3 * a + 2)
    assert (f(0), f(f(0)), f(-1), f(f(-1))) == (1, 3, -1, -1)
    for rule, delta, zeros in [
        (f, 1, s.S.EmptySet),
        (lambda t: t + 3, 0, R),
        (lambda t: t**2 + 1, 2 * a, s.FiniteSet(0)),
    ]:
        diff = rule(a + 1) - (rule(a) + 1)
        eq(diff, delta)
        assert s.solveset(diff, a, domain=R) == zeros
    assert s.solve_univariate_inequality(2 * a < 0, a, relational=False) == I.open(
        -oo, 0
    )
    assert s.solve_univariate_inequality(2 * a > 0, a, relational=False) == I.open(
        0, oo
    )
    print("分配律、两处替换、三种加一、非不动点和不动点通过")
    eq((x + 1) + 3, (x + 3) + 1)
    assert r(-2) == -4
    eq(r(a + 1), 3 * a + 5)
    eq(r(a) + 1, 3 * a + 3)
    assert -1 in I.Ropen(-1, 2) and -1 + 4 == 3 and 2 not in I.Ropen(-1, 2)
    q = lambda v: 3 * v - 1
    assert (q(0), q(q(0))) == (-1, -4)
    eq(q(2 * a), 6 * a - 1)
    eq(q(a + 1), 3 * a + 2)
    eq(q(a) + 1, 3 * a)
    eq(2 * (b + 1) - 3, 2 * b - 1)
    assert 2 * (-2) - 3 == -7
    assert I.Ropen(0, 2).contains(-2) == False
    assert (solution(x + 1 >= 0) & solution(x + 1 < 2)) == I.Ropen(-1, 1)
    print("首答、两版、受限输入、共同出口与跟进题通过")
    assert (-4 + 7, (-3) ** 2, -(3**2), 5 - 2 * (-1)) == (3, 9, -9, 7)
    eq(3 * (2 * a - 1), 6 * a - 3)
    assert s.solve(2 * x - 3 - 7, x) == [5]
    assert {4: 9}[4] == 9 and 4 - (-2) == 6
    eq(2 * (a + 2) - 5, 2 * a - 1)
    assert s.calculus.util.continuous_domain(1 / (x - 3), x, R) == R - s.FiniteSet(3)
    assert solution(x + 1 >= 0) == I(-1, oo) and s.sqrt(-1 + 1) == 0
    print("诊断10项数式与输入输出方向通过，第6题的语言需另读")
    assert (f(0), f(1), f(100)) == (1, 3, 201)
    eq(f(2 * m), 4 * m + 1)
    eq(f(x * x + 1), 2 * x * x + 3)
    eq((t + 1) ** 2 - 2 * (t + 1), t**2 - 1)
    rev = t / (1 - t)
    eq(rev / (rev + 1), t)
    eq((rev - 1).subs(t, x / (x + 1)), x - 1)
    assert (rev - 1).subs(t, 0) == -1
    assert s.calculus.util.continuous_domain(rev - 1, t, R) == R - s.FiniteSet(1)
    assert s.imageset(x, x + 2, I(-3, 2)) == I(-1, 4)
    assert 2 * s.Rational(5, 2) - 1 == 4
    assert not s.solve(s.Eq(x / (x + 1), 1), x)
    h = lambda z: z * z + z
    eq(h(f(x)), 4 * x**2 + 6 * x + 2)
    eq(f(h(x)), 2 * x**2 + 2 * x + 1)
    assert s.solve(
        s.Poly((2 * x + a) ** 2 + 3 - 4 * (x * x - x + 1), x).all_coeffs(), a, dict=True
    ) == [{a: -1}]
    assert solution(2 * x + 3 >= 0) == I(-s.Rational(3, 2), oo)
    assert solution(3 * x - 5 >= 0) == I(s.Rational(5, 3), oo)
    assert solution(-(x**2) + x + 6 >= 0) == I(-2, 3)
    assert s.solve((x - 1) * (2 * x - 1), x) == [s.S.Half, 1]
    for low, high, result in [
        (-3, 2, I(-1, s.Rational(3, 2))),
        (-1, 4, I(0, s.Rational(5, 2))),
    ]:
        assert solution(2 * x - 1 >= low) & solution(2 * x - 1 <= high) == result
    assert set(s.solve([k * k - 4, (k + 1) * b + 3], (k, b))) == {(2, -1), (-2, 3)}
    diff = lambda x: x * x - x + 1
    eq(diff(x + 1) - diff(x), 2 * x)
    assert diff(0) == 1
    print("C、D 正逆代入、复合、恒等系数、根式和双层原像通过")
    for c in (b, -b):
        eq((a + c) ** 3, a**3 + 3 * a * a * c + 3 * a * c * c + c**3)
        eq(a**3 + c**3, (a + c) * (a * a - a * c + c * c))
    eq(27 * a - a**4, a * (3 - a) * (9 + 3 * a + a * a))
    for inside, root in [
        (5 - 2 * s.sqrt(6), s.sqrt(3) - s.sqrt(2)),
        (4 - s.sqrt(15), (s.sqrt(10) - s.sqrt(6)) / 2),
    ]:
        assert root > 0
        eq(root**2, inside)
    assert solution(x * x - 5 * x - 6 < 0) == I.open(-1, 6)
    assert solution(2 * x * x + x - 6 >= 0) == I(-oo, -2) | I(s.Rational(3, 2), oo)
    assert solution((x - 2) / (x + 1) > 0) == I.open(-oo, -1) | I.open(2, oo)
    assert solution((4 * x + 3) / (1 - x) >= 0) == I.Ropen(-s.Rational(3, 4), 1)
    assert s.solve(1 / x - x, x) == [-1, 1]
    eq(x * x - 4 * x + 5, (x - 2) ** 2 + 1)
    assert solution(-x / 2 <= 3) == I(-6, oo)
    assert solution(1 - x * x >= 0) & solution(x * x - 1 >= 0) == s.FiniteSet(-1, 1)
    assert solution(x * x - 1 > 0) == I.open(-oo, -1) | I.open(1, oo)
    even = lambda x: abs(x**3 + x) / s.sqrt(x * x - 1)
    eq(even(-x), even(x))
    print("A1、A2、A4、A19、A21 因式、符号、端点、奇偶通过")
    eq((a + 1) ** 2 - (a + 1), a**2 + a)
    eq((1 - a) ** 2 - (1 - a), a**2 - a)
    eq(3 * (x - 2), 3 * x - 6)
    eq(x**3 - 4 * x, x * (x - 2) * (x + 2))
    eq(8 - x**3, (2 - x) * (4 + 2 * x + x * x))
    eq((s.sqrt(2) - 1) ** 2, 3 - 2 * s.sqrt(2))
    assert solution(x / (x - 2) > 0) == I.open(-oo, 0) | I.open(2, oo)
    assert solution(2 * x >= 1) & solution(2 * x <= 5) == I(s.S.Half, s.Rational(5, 2))
    assert s.solve(4 * b - 8, b) == [2]
    assert not s.solve([2 * a - 4, a * a - 5], a)
    print("降阶题中的平方、位移、因式、二次根和漏点通过")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("不可用优化模式跳过断言")
    check()
    data = tables(Path(sys.argv[1]))[2]
    for i, formula, condition in [
        (
            16,
            r"f(x)=2x+a,\ g(u)=\frac{u^2+3}{4},\ g(f(x))\equiv x^2-x+1\Rightarrow a=-1",
            "实轴恒等，4a=−4且a²+3=4，代回两者皆符",
        ),
        (36, r"\frac{x-2}{x+1}>0", "x≠−1，乘正数(x+1)²，解得x<−1或x>2"),
        (18, r"f(m)=\sqrt m", "m≥0，负数不能直接换入"),
    ]:
        consistent(data[i - 1], {"规范LaTeX": formula, "独立计算与条件": condition})
    print("已与07表核准的三个敏感项逐字规范比对")
