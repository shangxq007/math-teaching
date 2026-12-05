"""第 1 章的连续舞台与选点动画。

先用 A=B=[0,2] 构造并画出 A×B，再在同一舞台上按条件筛点。
末尾的抛物线粗带为选讲，只改变不等式的容许误差，不增加采样。
保留场景名 GraphOrderFromChaos，兼容既有渲染指令。
"""
from manim import *
import numpy as np

FONT = "Noto Sans CJK SC"
BG = "#101827"
INK = "#F4F6FB"
MUTED = "#B5C0CE"
CYAN = "#63D9E8"
GREEN = "#A4E6AC"
GOLD = "#FFD175"
BLUE = "#4C91FF"


def cn(message, size=28, color=INK):
    return Text(message, font=FONT, font_size=size, color=color)


def math_at(expr, x, y, size=35, color=INK):
    return MathTex(expr, font_size=size, color=color).move_to([x, y, 0])


def stage_title(message):
    return cn(message, 35).to_edge(UP, buff=0.32)


def interval(y, name, sample, tex, color):
    start, end = np.array([-5.45, y, 0]), np.array([-2.74, y, 0])
    chosen = interpolate(start, end, sample / 2)
    return VGroup(
        Line(start, end, stroke_width=5, color=color),
        Dot(start, radius=0.047, color=color), Dot(end, radius=0.047, color=color),
        MathTex(name, font_size=34, color=color).next_to(start, LEFT, buff=0.23),
        MathTex("0", font_size=24).next_to(start, DOWN, buff=0.08),
        MathTex("2", font_size=24).next_to(end, DOWN, buff=0.08),
        Dot(chosen, radius=0.078, color=GOLD),
        MathTex(tex, font_size=27, color=GOLD).next_to(chosen, UP, buff=0.1),
    )


def ruler(axes):
    labels = VGroup(
        MathTex("x", font_size=26).next_to(axes.x_axis.get_end(), DOWN, buff=0.08),
        MathTex("y", font_size=26).next_to(axes.y_axis.get_end(), LEFT, buff=0.13),
    )
    for k in [0, 1, 2]:
        labels.add(MathTex(str(k), font_size=23).next_to(axes.c2p(k, 0), DOWN, buff=0.12))
        if k:
            labels.add(MathTex(str(k), font_size=23).next_to(axes.c2p(0, k), LEFT, buff=0.13))
    return labels


class GraphOrderFromChaos(Scene):
    def construct(self):
        self.camera.background_color = BG
        self.build_and_filter()
        self.parabolic_extension()

    def build_and_filter(self):
        header = stage_title("先给 A 和 B，再写有序数对")
        roles = cn("A 给第一项，B 给第二项", 26, MUTED).move_to([-3.9, 2.6, 0])
        a = interval(1.73, "A", 1, "1", CYAN)
        b = interval(0.65, "B", 1.5, r"\tfrac32", GREEN)
        sample = math_at(r"\left(1,\tfrac32\right)", -3.9, -0.39, 43, GOLD)
        cart = VGroup(
            MathTex(r"A\times B=\{(x,y)\mid x\in A,\ y\in B\}", font_size=31, color=CYAN),
            cn("暂时不规定哪个输入对应哪个输出", 23, MUTED),
        ).arrange(DOWN, buff=0.24).move_to([-3.9, -1.67, 0])
        self.play(FadeIn(header), FadeIn(roles))
        self.play(FadeIn(a), FadeIn(b))
        self.play(Indicate(a[-2], color=GOLD), Indicate(b[-2], color=GOLD))
        self.play(Write(sample), FadeIn(cart))
        self.wait(1)

        nxt = stage_title("把数对描成点，再固定第一项")
        ax = Axes(x_range=[-0.27, 2.52, 0.5], y_range=[-0.22, 2.47, 0.5],
                  x_length=5.12, y_length=4.94,
                  axis_config={"color": MUTED, "include_ticks": False})
        ax.move_to([3.54, -0.13, 0])
        labels = ruler(ax)
        P = ax.c2p(1, 1.5)
        dot = Dot(P, color=GOLD, radius=0.075)
        dp = MathTex(r"\left(1,\tfrac32\right)", font_size=30, color=GOLD).next_to(dot, UR, buff=0.10)
        hseg = DashedLine(ax.c2p(0, 1.5), P, color=MUTED, stroke_width=2)
        vseg = DashedLine(ax.c2p(1, 0), P, color=MUTED, stroke_width=2)
        self.play(ReplacementTransform(header, nxt), FadeIn(ax), FadeIn(labels))
        self.play(Create(hseg), Create(vseg), FadeIn(dot), TransformFromCopy(sample, dp))

        prompt = cn("暂停：若第一项不变，第二项能取哪些值？", 26, GOLD).to_edge(DOWN, buff=0.30)
        self.play(FadeIn(prompt))
        self.wait(2.2)
        col = Line(ax.c2p(1, 0), ax.c2p(1, 2), color=GREEN, stroke_width=5)
        ends = VGroup(Dot(ax.c2p(1, 0), color=GREEN, radius=0.055),
                      Dot(ax.c2p(1, 2), color=GREEN, radius=0.055))
        answer = VGroup(MathTex(r"\{(1,y)\mid 0\leq y\leq 2\}", font_size=36, color=GREEN),
                        cn("固定 1，第二项取遍 B", 25)).arrange(DOWN, buff=0.25)
        answer.move_to([-3.9, -1.67, 0])
        self.play(FadeOut(prompt), FadeOut(hseg), FadeOut(vseg), FadeOut(cart),
                  Create(col), FadeIn(ends), FadeIn(answer))
        self.wait(0.9)

        head3 = stage_title("第一项取遍 A，所有列铺满正方形")
        track = ValueTracker(0.002)
        fill = always_redraw(lambda: Polygon(ax.c2p(0, 0), ax.c2p(track.get_value(), 0),
                                              ax.c2p(track.get_value(), 2), ax.c2p(0, 2),
                                              color=BLUE, stroke_width=2,
                                              fill_color=BLUE, fill_opacity=0.22))
        sweep = always_redraw(lambda: Line(ax.c2p(track.get_value(), 0), ax.c2p(track.get_value(), 2),
                                           color=CYAN, stroke_width=3))
        foundation = VGroup(MathTex(r"[0,2]\times[0,2]", font_size=40, color=CYAN),
                            cn("全是候选数对，还没有指定输出", 23)).arrange(DOWN, buff=0.24)
        foundation.move_to([-3.9, -1.67, 0])
        self.play(ReplacementTransform(nxt, head3), ReplacementTransform(answer, foundation))
        self.add(fill, sweep)
        self.play(track.animate.set_value(2), run_time=2, rate_func=linear)
        self.remove(sweep)
        fill.clear_updaters()
        self.wait(1.25)

        head4 = stage_title("舞台不变，开始按条件筛数对")
        band = Polygon(*[ax.c2p(x, y) for x, y in
                         [(0, 0), (.5, 0), (2, 1.5), (2, 2), (1.5, 2), (0, .5)]],
                       color=BLUE, stroke_width=2.4, fill_color=BLUE, fill_opacity=.24)
        square = DashedVMobject(
            Polygon(*[ax.c2p(x, y) for x, y in [(0, 0), (2, 0), (2, 2), (0, 2)]],
                    color=MUTED, stroke_width=1.8), num_dashes=28)
        bandcol = Line(ax.c2p(1, .5), ax.c2p(1, 1.5), color=GREEN, stroke_width=5)
        band_ends = VGroup(Dot(ax.c2p(1, .5), color=GREEN, radius=.055),
                           Dot(ax.c2p(1, 1.5), color=GREEN, radius=.055))
        condition = VGroup(MathTex(r"|y-x|\leq\tfrac12", font_size=39, color=CYAN),
                           MathTex(r"x=1:\quad \tfrac12\leq y\leq\tfrac32", font_size=31),
                           cn("留下一段，仍不唯一", 24, GOLD)).arrange(DOWN, buff=.22)
        condition.move_to([-3.9, -1.68, 0])
        self.play(ReplacementTransform(head3, head4), Create(square), ReplacementTransform(fill, band),
                  Transform(col, bandcol), Transform(ends, band_ends),
                  ReplacementTransform(foundation, condition))
        self.wait(1.8)
        diag = Line(ax.c2p(0, 0), ax.c2p(2, 2), color=GREEN, stroke_width=4)
        edge = VGroup(Dot(ax.c2p(0, 0), radius=.05, color=GREEN),
                      Dot(ax.c2p(2, 2), radius=.05, color=GREEN))
        only = Dot(ax.c2p(1, 1), radius=.08, color=GOLD)
        final = VGroup(MathTex(r"y=x,\quad 0\leq x\leq2", font_size=35, color=GREEN),
                       cn("每个规定输入都恰好留一个输出", 24, GOLD)).arrange(DOWN, buff=.24)
        final.move_to([-3.9, -1.68, 0])
        pick = MathTex(r"x=1:\quad (1,1)", font_size=35, color=GOLD).move_to(sample)
        self.play(FadeOut(col), FadeOut(ends), FadeOut(dot), FadeOut(dp),
                  FadeOut(band), Create(diag), FadeIn(edge), FadeIn(only),
                  ReplacementTransform(condition, final), ReplacementTransform(sample, pick))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in (head4, roles, a, b, pick, ax, labels, square, diag, edge, only, final)])

    def parabolic_extension(self):
        head = stage_title("选讲：另一种条件可以筛出抛物线")
        ax = Axes(x_range=[-2.45, 2.45, 1], y_range=[-2.35, 2.35, 1],
                  x_length=5.2, y_length=4.8,
                  axis_config={"color": MUTED, "include_ticks": False})
        ax.move_to([3.0, -0.18, 0])
        labels = VGroup(
            MathTex("x", font_size=26).next_to(ax.x_axis.get_end(), DOWN, buff=.08),
            MathTex("y", font_size=26).next_to(ax.y_axis.get_end(), LEFT, buff=.12),
        )
        b = Polygon(*[ax.c2p(x, y) for x, y in [(-2,-2),(2,-2),(2,2),(-2,2)]],
                    color=MUTED, stroke_width=1.5)
        xx = np.linspace(-2, 2, 65)
        eps = ValueTracker(0.75)

        def make_band():
            h = max(.003, eps.get_value())
            up = [ax.c2p(x,x*x/2-1+h) for x in xx]
            low = [ax.c2p(x,x*x/2-1-h) for x in xx[::-1]]
            return Polygon(*(up + low), color=BLUE, stroke_width=1.4, fill_color=BLUE, fill_opacity=.24)

        band = always_redraw(make_band)
        rule = VGroup(MathTex(r"A=B=[-2,2]", font_size=31),
                      MathTex(r"\big|y-(\tfrac12x^2-1)\big|\leq\varepsilon", font_size=34, color=CYAN),
                      cn("收窄容许误差，不是把散点连起来", 23)).arrange(DOWN, buff=.26)
        rule.move_to([-3.57, .36, 0])
        self.play(FadeIn(head), Create(ax), FadeIn(labels), Create(b), FadeIn(rule))
        self.add(band)
        self.wait(1)
        self.play(eps.animate.set_value(0), run_time=1.9)
        self.remove(band)
        graph = ax.plot(lambda x: x*x/2-1, x_range=[-2,2], color=GREEN, stroke_width=4)
        conclusion = math_at(r"\varepsilon=0:\quad y=\tfrac12x^2-1", -3.57, -1.4, 32, GREEN)
        self.play(Create(graph), FadeIn(conclusion))
        self.wait(2.3)
