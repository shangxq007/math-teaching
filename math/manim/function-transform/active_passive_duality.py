# -*- coding: utf-8 -*-
"""第 1 章的两段平移动画。

TranslationByCoordinates：坐标轴不动，先看点怎么搬，再用新横坐标找回旧输入。
收尾保留竖直平移的设问，讲评见教师稿「平移：从点的去向推出函数式」。

ActiveVsPassiveDuality：主动变换（动图形）与被动变换（动坐标系）同屏对比。
左屏：坐标系静止，抛物线 y=x^2 向右移 2 单位 -> y=(x-2)^2。
右屏：抛物线屏幕空间静止，坐标轴向左移 2 单位 -> 新坐标读数 x'=x+2，方程 y'=(x'-2)^2。
对应 hv-guide 第 1 章「主被动对偶」与「左加右减」的逆操作替换。
"""
from manim import *

FONT_NAME = "Noto Sans CJK SC"


class TranslationByCoordinates(Scene):
    def construct(self):
        def words(s, size=24, color=WHITE):
            return Text(s, font=FONT_NAME, font_size=size, color=color)

        def heading(s):
            return words(s, 29, BLUE).to_edge(UP, buff=0.35)

        def prompt(s, color=WHITE):
            return words(s, 22, color).to_edge(DOWN, buff=0.39)

        title = heading("平移先动点，再按新横坐标写式")
        axis = Axes(
            x_range=[-4.4, 4.4, 1], y_range=[-2.5, 4, 1],
            x_length=6.0, y_length=4.6,
            axis_config={"stroke_width": 2, "include_tip": True},
        ).move_to(LEFT * 3.38 + DOWN * 0.13)
        x_label = MathTex("x", font_size=26).next_to(axis.x_axis.get_end(), DOWN, buff=0.12)
        y_label = MathTex("y", font_size=26).next_to(axis.y_axis.get_end(), LEFT, buff=0.12)
        ticks = VGroup(*[
            MathTex(str(x), font_size=20).next_to(axis.c2p(x, 0), DOWN, buff=0.14)
            for x in (-2, 0, 2)
        ])
        original = axis.plot(lambda a: a * a, x_range=[-1.72, 1.72], color=GREY_B)
        vertex = Dot(axis.c2p(0, 0), radius=0.07, color=GREY_A)
        divider = Line([0.1, -2.88, 0], [0.1, 2.55, 0], color=GREY_D, stroke_width=1)
        before = MathTex(r"f(a)=a^2", font_size=30, color=GREY_A).move_to([-3.35, 2.51, 0])
        rhythm = prompt("坐标轴不动。先看任意旧点，再用顶点核对。")
        self.play(Write(title), Create(axis), FadeIn(x_label, y_label, ticks, divider),
                  Create(original), FadeIn(vertex), Write(before), FadeIn(rhythm), run_time=1.6)

        def half(side, sign, undo, h, color):
            cap = words(f"整幅图{side}移 2", 26, color).move_to([3.43, 2.32, 0])
            move = MathTex(
                rf"(a,f(a))\ \longmapsto\ (a{sign}2,f(a))",
                font_size=32, color=color,
            ).move_to([3.43, 1.33, 0])
            x_eq = MathTex(
                rf"x=a{sign}2 \quad\Longrightarrow\quad a=x{undo}2",
                font_size=32,
            ).move_to([3.43, 0.25, 0])
            final = MathTex(rf"g(x)=f(x{undo}2)=(x{undo}2)^2", font_size=32, color=color)
            final.move_to([3.43, -0.85, 0])
            verify = MathTex(rf"(0,0)\ \longmapsto\ ({h},0)", font_size=27)
            verify.move_to([3.43, -1.85, 0])
            shifted = original.copy().set_color(color)
            point = vertex.copy().set_color(color)
            self.add(shifted, point)
            delta = axis.c2p(h, 0) - axis.c2p(0, 0)
            arrow = Arrow(axis.c2p(0, -0.77), axis.c2p(h, -0.77), color=color, buff=0.04)
            self.play(Write(cap), Write(move), GrowArrow(arrow),
                      shifted.animate.shift(delta), point.animate.shift(delta), run_time=1.6)
            self.wait(0.8)
            self.play(Write(x_eq), run_time=1)
            self.play(Write(final), Write(verify), run_time=1)
            self.wait(1.6)
            return VGroup(cap, move, x_eq, final, verify, shifted, point, arrow)

        right = half("右", "+", "-", 2, BLUE_B)
        self.play(FadeOut(right), run_time=0.5)
        left = half("左", "-", "+", -2, GREEN_B)
        self.play(FadeOut(left), FadeOut(rhythm), run_time=0.5)

        ask_title = heading("停一下：如果改为上下平移呢？")
        up = Arrow(axis.c2p(0, 0), axis.c2p(0, 2), buff=0.08, color=BLUE_B)
        down = Arrow(axis.c2p(0, 0), axis.c2p(0, -2), buff=0.08, color=GREEN_B)
        arrow_notes = VGroup(
            words("上移 2", 20, BLUE_B).next_to(up.get_end(), RIGHT, buff=0.13),
            words("下移 2", 20, GREEN_B).next_to(down.get_end(), RIGHT, buff=0.13),
        )
        questions = VGroup(
            MathTex(r"(a,f(a)) \ \longmapsto\ \ ?", font_size=35),
            words("点的哪一项变了？", 24),
            words("还需要找回不同的旧输入吗？", 24),
            words("定义域会不会变？", 24),
        ).arrange(DOWN, buff=0.47).move_to([3.43, 0.38, 0])
        pause = prompt("建议暂停，先写点的去向，再写新函数式。", YELLOW)
        self.play(ReplacementTransform(title, ask_title), GrowArrow(up), GrowArrow(down),
                  FadeIn(arrow_notes), Write(questions), FadeIn(pause), run_time=1.7)
        self.wait(4)


class ActiveVsPassiveDuality(Scene):
    def construct(self):
        title = Text(
            "终极对偶律：主动移动曲线 vs 被动移动坐标系",
            font=FONT_NAME,
            font_size=24,
        ).to_edge(UP, buff=0.2)
        divider = DashedLine(UP * 3.1, DOWN * 3.5, color=GRAY)
        self.play(Write(title), Create(divider))

        # ===== 左屏：主动变换（坐标系静止，曲线动） =====
        left_title = Text(
            "左屏：主动变换（坐标系不动）",
            font=FONT_NAME,
            font_size=20,
            color=BLUE,
        ).move_to(LEFT * 3.5 + UP * 2.7)
        left_axes = Axes(
            x_range=[-3.5, 4.5, 1],
            y_range=[-1, 4.5, 1],
            x_length=5.6,
            y_length=4.0,
            axis_config={"include_tip": True, "font_size": 16},
        ).move_to(LEFT * 3.5 + UP * 0.3)

        left_curve = left_axes.plot(
            lambda x: x ** 2, x_range=[-2.0, 2.0], color=BLUE, stroke_width=4
        )
        left_vertex = Dot(left_axes.c2p(0, 0), radius=0.08, color=YELLOW)
        left_eq = MathTex(r"y = x^2", font_size=26, color=BLUE).move_to(
            LEFT * 3.5 + DOWN * 2.1
        )
        left_desc = Text(
            "初始状态：顶点在原点 (0,0)",
            font=FONT_NAME,
            font_size=18,
            color=GRAY,
        ).next_to(left_eq, DOWN, buff=0.15)

        # ===== 右屏：被动变换（曲线静止，坐标系动） =====
        right_title = Text(
            "右屏：被动变换（曲线不动）",
            font=FONT_NAME,
            font_size=20,
            color=GREEN,
        ).move_to(RIGHT * 3.5 + UP * 2.7)
        right_axes = Axes(
            x_range=[-3.5, 4.5, 1],
            y_range=[-1, 4.5, 1],
            x_length=5.6,
            y_length=4.0,
            axis_config={"include_tip": True, "font_size": 16},
        ).move_to(RIGHT * 3.5 + UP * 0.3)

        right_curve = right_axes.plot(
            lambda x: x ** 2, x_range=[-2.0, 2.0], color=GREEN, stroke_width=4
        )
        right_vertex = Dot(right_axes.c2p(0, 0), radius=0.08, color=YELLOW)
        right_eq = MathTex(r"y = x^2", font_size=26, color=GREEN).move_to(
            RIGHT * 3.5 + DOWN * 2.1
        )
        right_desc = Text(
            "初始状态：顶点在原点 (0,0)",
            font=FONT_NAME,
            font_size=18,
            color=GRAY,
        ).next_to(right_eq, DOWN, buff=0.15)

        self.play(
            Write(left_title),
            Create(left_axes),
            Create(left_curve),
            FadeIn(left_vertex),
            Write(left_eq),
            Write(left_desc),
            Write(right_title),
            Create(right_axes),
            Create(right_curve),
            FadeIn(right_vertex),
            Write(right_eq),
            Write(right_desc),
        )
        self.wait(1.0)

        # ===== 核心同步演化 =====
        unit_dx = left_axes.c2p(1, 0) - left_axes.c2p(0, 0)

        left_eq_after = MathTex(r"y = (x - 2)^2", font_size=26, color=YELLOW).move_to(
            LEFT * 3.5 + DOWN * 2.1
        )
        left_desc_after = Text(
            "曲线主动向右移 2 单位，顶点变为 (2,0)",
            font=FONT_NAME,
            font_size=18,
            color=YELLOW,
        ).next_to(left_eq_after, DOWN, buff=0.15)

        right_eq_after = MathTex(
            r"y' = (x' - 2)^2 \ (x' = x + 2)", font_size=26, color=YELLOW
        ).move_to(RIGHT * 3.5 + DOWN * 2.1)
        right_desc_after = Text(
            "坐标轴向左移 2 单位，原顶点读成 (2,0)",
            font=FONT_NAME,
            font_size=18,
            color=YELLOW,
        ).next_to(right_eq_after, DOWN, buff=0.15)

        self.play(
            VGroup(left_curve, left_vertex).animate.shift(RIGHT * 2 * unit_dx),
            right_axes.animate.shift(LEFT * 2 * unit_dx),
            run_time=2.2,
        )
        self.play(FadeOut(left_eq), FadeOut(left_desc), FadeOut(right_eq), FadeOut(right_desc))
        self.play(
            Write(left_eq_after),
            Write(left_desc_after),
            Write(right_eq_after),
            Write(right_desc_after),
        )
        self.wait(1.0)

        concl = Text(
            "图形右移与坐标轴左移，操作不同，方程读数相同。",
            font=FONT_NAME, font_size=21, color=ORANGE,
        ).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(concl))
        self.wait(2.6)
