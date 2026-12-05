"""配套教师稿第 1 章「复合函数」的两段无声投放动画。

CompositionChain 先接两段箭头，停在 u，检查后一步的定义域。
CompositionGraphEffects 先固定输入比较运算顺序，再固定旧点比较作用层。
"""
from manim import *

FONT = "Noto Sans CJK SC"
INK = "#F4F6FB"
MUTED = "#ADB9C9"
BG = "#101827"
CYAN = "#62D9E8"
GOLD = "#FFD175"
GREEN = "#A2E6A3"
RED = "#FF8181"


def cn(text, size=30, color=INK):
    return Text(text, font=FONT, font_size=size, color=color)


def title(text):
    return cn(text, 36).to_edge(UP, buff=0.32)


def math_at(expr, x, y, size=34, color=INK):
    return MathTex(expr, font_size=size, color=color).move_to([x, y, 0])


def card(role, value, x, color=CYAN, blocked=False):
    box = RoundedRectangle(corner_radius=0.14, width=3.45, height=1.02,
                           stroke_color=color, fill_color=color, fill_opacity=0.085)
    box.move_to([x, 1.35, 0])
    label = cn(role, 27, MUTED).next_to(box, UP, buff=0.2)
    val = (cn(value, 30, color) if blocked else
           MathTex(value, font_size=44, color=color)).move_to(box)
    return VGroup(box, label, val)


def arrow(left, right, label, color=CYAN):
    a = Arrow(left[0].get_right(), right[0].get_left(), buff=0.12,
              stroke_width=4, color=color)
    return VGroup(a, MathTex(label, font_size=32, color=color).next_to(a, UP, buff=0.15))


class CompositionChain(Scene):
    def construct(self):
        self.camera.background_color = BG
        heading = title("复合函数 · 先追中间值")
        a = card("输入集合", r"x=1", -4.55)
        b = card("中间集合", r"u=1", 0, GOLD)
        c = card("目标集合", r"y=2", 4.55, GREEN)
        q, s = arrow(a, b, "q"), arrow(b, c, "s")
        rules = math_at(r"q(x)=x^2,\qquad s(u)=u+1", 0, 2.77)
        pair_a = math_at(r"(x,u)=(1,1)", -2.6, 0.15)
        pair_b = math_at(r"(u,y)=(1,2)", 2.6, 0.15)
        link = cn("两段用的是同一个中间值", 27, GOLD).move_to([0, -0.45, 0])
        self.play(FadeIn(heading), FadeIn(rules), FadeIn(a))
        self.play(GrowArrow(q[0]), FadeIn(q[1]), FadeIn(b), FadeIn(pair_a))
        self.wait(0.8)
        self.play(GrowArrow(s[0]), FadeIn(s[1]), FadeIn(c), FadeIn(pair_b))
        self.play(FadeIn(link))

        axes = Axes(x_range=[0, 1.72, 1], y_range=[0, 4.15, 1],
                    x_length=3.05, y_length=2.45,
                    axis_config={"color": MUTED, "include_ticks": False}).move_to([3.7, -2.05, 0])
        ax = VGroup(
            MathTex("x", font_size=26).next_to(axes.x_axis.get_end(), UR, buff=0.1),
            MathTex("y", font_size=26).move_to(axes.y_axis.get_end() + 0.21 * LEFT + 0.22 * DOWN),
        )
        curve = axes.plot(lambda x: x * x + 1, x_range=[0, 1.65], color=GREEN)
        dot = Dot(axes.c2p(1, 2), radius=0.075, color=GOLD)
        dot_name = MathTex("(1,2)", font_size=28, color=GOLD).next_to(dot, RIGHT, buff=0.14)
        summary = VGroup(cn("复合图象只记录起点和终点", 28),
                         MathTex(r"(x,y)=(1,2)", font_size=44, color=GOLD)).arrange(DOWN, buff=0.24)
        summary.move_to([-2.45, -2.1, 0])
        self.play(FadeIn(axes), FadeIn(ax), Create(curve), FadeIn(summary))
        self.play(FadeIn(dot), FadeIn(dot_name))
        self.wait(2)

        self.play(*[FadeOut(m) for m in (heading, a, b, c, q, s, rules, pair_a, pair_b,
                                        link, axes, ax, curve, dot, dot_name, summary)])
        heading = title("能走到中间，不一定能走完")
        rules = math_at(r"s(x)=x+1,\qquad r(u)=\sqrt{u}\quad(u\geq 0)", 0, 2.77)
        a = card("输入", r"x=-2", -4.55)
        b = card("中间值", r"u=-1", 0, GOLD)
        c = card("终点", "不能接入", 4.55, RED, blocked=True)
        first = arrow(a, b, "s")
        gate = cn("停在中间：平方根不接收负数", 34, RED).move_to([0, -0.35, 0])
        question = cn("暂停：如果把输入改成 −1 呢？", 28, GOLD).move_to([0, -1.6, 0])
        self.play(FadeIn(heading), FadeIn(rules), FadeIn(a))
        self.play(GrowArrow(first[0]), FadeIn(first[1]), FadeIn(b))
        self.play(FadeIn(c), FadeIn(gate))
        self.play(FadeIn(question))
        self.wait(2.6)

        new_a = card("输入", r"x=-1", -4.55)
        new_b = card("中间值", r"u=0", 0, GOLD)
        new_c = card("终点", r"y=0", 4.55, GREEN)
        second = arrow(new_b, new_c, "r", GREEN)
        self.play(ReplacementTransform(a, new_a), ReplacementTransform(b, new_b),
                  ReplacementTransform(c, new_c), FadeOut(gate), FadeOut(question))
        self.play(GrowArrow(second[0]), FadeIn(second[1]))
        domain = math_at(r"x+1\geq 0\quad\Longleftrightarrow\quad x\in[-1,+\infty)", 0, -0.5, 37, GOLD)
        takeaway = cn("只保留能走完两步的输入", 30).move_to([0, -1.75, 0])
        self.play(Write(domain), FadeIn(takeaway))
        self.wait(3)


class CompositionGraphEffects(Scene):
    def construct(self):
        self.camera.background_color = BG
        heading = title("先固定输入：交换两步会怎样？")
        rules = math_at(r"q(x)=x^2,\qquad s(x)=x+1", 0, 2.7, 39)
        l = math_at(r"1\xrightarrow{\ q\ }1\xrightarrow{\ s\ }2", -3.5, 0.75, 51, CYAN)
        r = math_at(r"1\xrightarrow{\ s\ }2\xrightarrow{\ q\ }4", 3.5, 0.75, 51, GREEN)
        question = cn("同一个输入，两种顺序不必得到同一个值", 30, GOLD).move_to([0, -1.25, 0])
        self.play(FadeIn(heading), FadeIn(rules))
        self.play(Write(l), Write(r))
        self.play(FadeIn(question))
        self.wait(2.2)
        self.play(*[FadeOut(m) for m in (heading, rules, l, r, question)])

        heading = title("再固定旧点：两种图象怎样变？")
        base = cn("虚线是原图，追踪旧点 (1,1)", 27, MUTED).move_to([0, 2.74, 0])
        self.play(FadeIn(heading), FadeIn(base))
        panels = []
        for side, label in [(-1, r"(s\circ q)(x)=x^2+1"), (1, r"(q\circ s)(x)=(x+1)^2")]:
            xpos = side * 3.55
            ax = Axes(x_range=[-2.55, 2.1, 1], y_range=[-0.3, 4.35, 1],
                      x_length=4.72, y_length=4.3,
                      axis_config={"color": MUTED, "include_ticks": False})
            ax.move_to([xpos, -0.43, 0])
            labels = VGroup(
                MathTex("x", font_size=29).next_to(ax.x_axis.get_end(), UR, buff=0.1),
                MathTex("y", font_size=29).move_to(ax.y_axis.get_end() + 0.24 * LEFT + 0.24 * DOWN),
            )
            original = DashedVMobject(ax.plot(lambda x: x * x, x_range=[-1.96, 1.96],
                                                  color=MUTED), num_dashes=29)
            p = Dot(ax.c2p(1, 1), radius=0.068, color=MUTED)
            p_text = MathTex("(1,1)", font_size=25, color=MUTED).next_to(p, DOWN + RIGHT, buff=0.07)
            equation = math_at(label, xpos, 2.05, 35, CYAN if side < 0 else GREEN)
            panels.append((ax, labels, original, p, p_text, equation))
        self.play(*[FadeIn(m) for panel in panels for m in panel])
        ask = cn("内层：要让平方仍收到 1，新输入应该是多少？", 28, GOLD).move_to([0, -3.1, 0])
        self.play(FadeIn(ask))
        self.wait(3)

        left, right = panels[0][0], panels[1][0]
        lcurve = left.plot(lambda x: x * x + 1, x_range=[-1.75, 1.75], color=CYAN)
        rcurve = right.plot(lambda x: (x + 1)**2, x_range=[-2.48, 0.98], color=GREEN)
        lp, rp = left.c2p(1, 2), right.c2p(0, 1)
        la = Arrow(left.c2p(1, 1), lp, buff=0.11, color=GOLD, stroke_width=4)
        ra = Arrow(right.c2p(1, 1), rp, buff=0.11, color=GOLD, stroke_width=4)
        ln = MathTex("(1,2)", font_size=28, color=CYAN).next_to(lp, RIGHT, buff=0.13)
        rn = MathTex("(0,1)", font_size=28, color=GREEN).next_to(rp, UP + LEFT, buff=0.1)
        ldot, rdot = Dot(lp, color=CYAN, radius=0.08), Dot(rp, color=GREEN, radius=0.08)
        self.play(FadeOut(ask), Create(lcurve), Create(rcurve), GrowArrow(la), GrowArrow(ra))
        self.play(FadeIn(ln), FadeIn(rn), FadeIn(ldot), FadeIn(rdot))
        lnote = cn("外层改输出：图向上", 30, CYAN).move_to([-3.55, -3.05, 0])
        rnote = VGroup(cn("内层找输入：图向左", 30, GREEN),
                       MathTex(r"x+1=1\ \Rightarrow\ x=0", font_size=33, color=GOLD))
        rnote.arrange(DOWN, buff=0.16).move_to([3.55, -3.2, 0])
        self.play(FadeIn(lnote), FadeIn(rnote))
        self.wait(3.2)
