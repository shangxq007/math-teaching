"""第 1 章 · 函数的概念引入（一）：从一般关系到函数 —— 概念线

只讲一件事：概念的收窄。
    幕 1  从有序数对到九个候选点，再从 A×B 中挑出一份关系
    幕 2  检查 A 中每个输入在 B 中恰有一个输出 —— 筛出映射（函数）
    幕 3  给定 A、B，用数对集合 / 箭头图 / 坐标点记录同一份对应

配套图像线见 scene2_order.py（从两个区间搭出候选舞台，再按条件筛点）。

渲染：
    export PATH=/usr/local/texlive/2026/bin/x86_64-linux:$PATH
    export MANIM_BIN=~/Downloads/manim-env/bin/manim
    sh ~/.hermes/skills/creative/manim-video/scripts/manim-run.sh \
        -ql scene1_concept.py FunctionConceptEvolution

字体：中文统一 Noto Sans Mono CJK SC；数学一律 MathTex（原始字符串，不含中文）。
"""

from manim import *
import numpy as np

FONT_NAME = "Noto Sans CJK SC"

BG = "#1C1C1C"
PRIMARY = "#58C4DD"
SECONDARY = "#83C167"
ACCENT = "#FFFF00"
RED_H = "#FF5252"
GRAY = "#9A9A9A"


class FunctionConceptEvolution(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._act_one()
        self._act_two()
        self._act_three()

    # ================= 幕 1：最一般的关系 =================
    def _act_one(self):
        title = Text(
            "1. 先摆出 A×B 的候选点，再挑出一份关系",
            font=FONT_NAME, font_size=25, color=PRIMARY,
        ).to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=1.2)

        box_a = RoundedRectangle(width=1.3, height=3.0, corner_radius=0.2,
                                 color=PRIMARY, stroke_width=3)
        box_a.shift(LEFT * 5.3)
        box_b = RoundedRectangle(width=1.3, height=3.0, corner_radius=0.2,
                                 color=SECONDARY, stroke_width=3)
        box_b.shift(LEFT * 3.1)
        lab_a = MathTex("A", font_size=34, color=PRIMARY).next_to(box_a, UP, buff=0.15)
        lab_b = MathTex("B", font_size=34, color=SECONDARY).next_to(box_b, UP, buff=0.15)

        elems_a = VGroup(*[MathTex(str(i), font_size=30, color=WHITE) for i in (1, 2, 3)])
        elems_a.arrange(DOWN, buff=0.65).move_to(box_a)
        elems_b = VGroup(*[MathTex(str(j), font_size=30, color=WHITE) for j in (2, 4, 6)])
        elems_b.arrange(DOWN, buff=0.65).move_to(box_b)

        # 右侧：A×B 的全部 9 个候选点
        axes = Axes(
            x_range=[0, 4, 1], y_range=[0, 7, 2],
            x_length=5.0, y_length=4.4,
            axis_config={"include_tip": True, "color": WHITE, "stroke_width": 2},
        ).shift(RIGHT * 2.55 + DOWN * 0.15)
        ax_lab = axes.get_axis_labels(x_label="x", y_label="y").set_color(WHITE)
        for xv in (1, 2, 3):
            ax_lab.add(MathTex(str(xv), font_size=17).next_to(axes.c2p(xv, 0), DOWN, buff=0.12))
        for yv in (2, 4, 6):
            ax_lab.add(MathTex(str(yv), font_size=17).next_to(axes.c2p(0, yv), LEFT, buff=0.12))
        cart_lab = MathTex(r"A\times B", font_size=26, color=GRAY)
        cart_lab.next_to(axes, DOWN, buff=0.45)

        dot_map = {}
        for i, xv in enumerate((1, 2, 3)):
            for j, yv in enumerate((2, 4, 6)):
                d = Dot(axes.c2p(xv, yv), radius=0.06, color=GRAY)
                dot_map[(i, j)] = d

        self.play(Create(box_a), Create(box_b), Write(lab_a), Write(lab_b),
                  Write(elems_a), Write(elems_b), run_time=1.4)
        pair_intro = VGroup(
            Text("先从 A 取 1，再从 B 取 2", font=FONT_NAME, font_size=20),
            MathTex(r"\longrightarrow (1,2)", font_size=26, color=ACCENT),
        ).arrange(RIGHT, buff=0.25).to_edge(DOWN, buff=0.35)
        self.play(Indicate(elems_a[0], color=PRIMARY),
                  Indicate(elems_b[0], color=SECONDARY), Write(pair_intro), run_time=1.2)
        self.play(Create(axes), Write(ax_lab), run_time=1)
        point = dot_map[(0, 0)]
        guide = VGroup(
            DashedLine(axes.c2p(1, 0), point.get_center(), color=PRIMARY),
            DashedLine(axes.c2p(0, 2), point.get_center(), color=SECONDARY),
        )
        self.play(Create(guide), FadeIn(point.set_color(ACCENT)), run_time=0.8)
        self.wait(0.8)
        others = VGroup(*(dot for key, dot in dot_map.items() if key != (0, 0)))
        self.play(FadeOut(pair_intro), FadeOut(guide),
                  point.animate.set_color(GRAY), FadeIn(others), Write(cart_lab), run_time=1)
        order_note = VGroup(
            MathTex(r"(1,2)\ne(2,1)", font_size=26, color=ACCENT),
            Text("先读输入，再读输出", font=FONT_NAME, font_size=20, color=WHITE),
        ).arrange(RIGHT, buff=0.36).to_edge(DOWN, buff=0.35)
        self.play(Write(order_note), run_time=0.8)
        self.wait(1.2)
        self.play(FadeOut(order_note), run_time=0.5)

        # 甲：所有输入都出现，但输入 1 有两个输出。
        case_a = ((0, 0), (0, 1), (1, 0), (2, 1))
        free_arrows = VGroup(*[
            Arrow(elems_a[i].get_right(), elems_b[j].get_left(), buff=0.12,
                  color=RED_H, stroke_width=3)
            for i, j in case_a
        ])
        note1 = VGroup(
            Text("甲：每个输入都出现", font=FONT_NAME, font_size=21, color=RED_H),
            Text("但输入 1 有两个输出", font=FONT_NAME,
                 font_size=19, color=GRAY),
        ).arrange(DOWN, buff=0.2).to_edge(DOWN, buff=0.35)

        self.play(Create(free_arrows), run_time=1.2)
        for k in case_a:
            self.play(dot_map[k].animate.set_color(RED_H).scale(1.4), run_time=0.3)
        self.play(Write(note1), run_time=1.2)
        self.wait(1.2)

        self.title1 = title
        self.left_all = VGroup(box_a, box_b, lab_a, lab_b, elems_a, elems_b)
        self.free_arrows = free_arrows
        self.note1 = note1
        self.axes, self.ax_lab, self.cart_lab = axes, ax_lab, cart_lab
        self.dot_map = dot_map
        self.elems_a, self.elems_b = elems_a, elems_b

    # ================= 幕 2：唯一性筛选 =================
    def _act_two(self):
        title2 = Text(
            "2. A 中每个输入，在 B 中恰好有一个输出",
            font=FONT_NAME, font_size=25, color=PRIMARY,
        ).to_edge(UP, buff=0.3)
        self.play(ReplacementTransform(self.title1, title2), run_time=0.8)

        def arrows_for(pairs, color):
            return VGroup(*[
                Arrow(self.elems_a[i].get_right(), self.elems_b[j].get_left(),
                      buff=0.12, color=color, stroke_width=3)
                for i, j in pairs
            ])

        case_b = ((0, 0), (2, 1))
        case_c = ((0, 0), (1, 0), (2, 1))
        self.play(FadeOut(self.free_arrows), FadeOut(self.note1), run_time=0.8)
        partial = arrows_for(case_b, ACCENT)
        missing = Text("乙：没有一对多，却漏了输入 2", font=FONT_NAME,
                       font_size=21, color=ACCENT).to_edge(DOWN, buff=0.35)
        self.play(Create(partial), Write(missing),
                  *[dot.animate.set_color(ACCENT if k in case_b else GRAY)
                    .set_opacity(1 if k in case_b else 0.12)
                    for k, dot in self.dot_map.items()], run_time=1.2)
        self.wait(1.0)
        keep = arrows_for(case_c, SECONDARY)
        note2 = VGroup(
            MathTex(r"R_3=\{(1,2),(2,2),(3,4)\}", font_size=24, color=SECONDARY),
            Text("丙：每个输入恰好取一值，目标元素 6 未用到", font=FONT_NAME,
                 font_size=18, color=GRAY),
        ).arrange(DOWN, buff=0.2).to_edge(DOWN, buff=0.35)

        self.play(FadeOut(partial), FadeOut(missing), run_time=0.6)
        self.play(Create(keep),
                  *[dot.animate.set_color(SECONDARY if k in case_c else GRAY)
                    .set_opacity(1 if k in case_c else 0.12)
                    for k, dot in self.dot_map.items()], run_time=1.2)
        self.play(Write(note2), run_time=1.2)
        self.wait(1.2)

        self.title2 = title2
        self.keep = keep
        self.note2 = note2

    # ================= 幕 3：三种等价表示 =================
    def _act_three(self):
        title3 = Text(
            "3. 给定 A 和 B，同一份对应有三种表示",
            font=FONT_NAME, font_size=25, color=PRIMARY,
        ).to_edge(UP, buff=0.3)
        self.play(ReplacementTransform(self.title2, title3), run_time=0.8)

        # ① 数对集合与标签一同移到图框上方，避开标题。
        target_note = self.note2.copy().scale(0.82).move_to([-4.15, 2.54, 0])
        tag_pair = Text("① 数对集合", font=FONT_NAME, font_size=19, color=GRAY)
        tag_pair.next_to(target_note, UP, buff=0.07, aligned_edge=LEFT)
        self.play(
            Transform(self.note2, target_note),
            Write(tag_pair), run_time=1.0,
        )

        # ② 箭头图：标注左侧的集合框与箭头
        tag_arrow = Text("② 箭头图", font=FONT_NAME, font_size=19, color=GRAY)
        tag_arrow.next_to(self.left_all, DOWN, buff=0.25)
        self.play(Write(tag_arrow), run_time=0.9)

        # ③ 坐标点列：标注右侧坐标系
        tag_graph = Text("③ 坐标点列", font=FONT_NAME, font_size=19, color=GRAY)
        tag_graph.next_to(self.axes, DOWN, buff=0.28)
        self.play(ReplacementTransform(self.cart_lab, tag_graph), run_time=0.9)
        self.wait(0.8)

        # 收束：函数的符号化
        formula = VGroup(
            MathTex(r"f(1)=f(2)=2,\quad f(3)=4", font_size=29, color=ACCENT),
            Text("每个规定输入恰好有一个输出", font=FONT_NAME,
                 font_size=19, color=SECONDARY),
        ).arrange(DOWN, buff=0.19)
        formula.move_to(np.array([-4.2, -2.63, 0.0]))

        final = Text(
            "点集显示实际输出，但看不出没用到的目标元素",
            font=FONT_NAME, font_size=19, color=GRAY,
        ).to_edge(DOWN, buff=0.3)
        self.play(Write(formula), run_time=1.4)
        self.play(Write(final), run_time=1.0)
        self.wait(3.5)
