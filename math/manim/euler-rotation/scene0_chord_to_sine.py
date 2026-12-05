"""三角函数入门 · 从弦表到正弦曲线，附正弦与余弦对照。

历史动机参考 MacTutor《Trigonometric functions》。弦表是课堂示意，
不是史料复刻。同步描图和周期演示采用现代单位圆定义，不使用复数。

    manim -qh scene0_chord_to_sine.py ChordTableToSineCurve
"""

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedLine, Dot, DoubleArrow, DOWN,
    FadeIn, FadeOut, LEFT, Line, MathTex, PI, Polygon, RIGHT,
    RoundedRectangle, Scene, Succession, TAU, Text, TransformFromCopy, UP, ValueTracker,
    VGroup, VMobject, always_redraw, linear,
)


BG = "#0B1524"
PANEL = "#122237"
GRID = "#344A62"
AXIS = "#54718C"
INK = "#F1F6FC"
SOFT = "#BFCDDD"
CYAN = "#56E0D0"
AMBER = "#FFD078"
VIOLET = "#B6B5FF"
FONT = "Noto Sans CJK SC"


def xy(x, y):
    return np.array([x, y, 0.0])


def text(value, size=25, color=INK, **kwargs):
    return Text(value, font=FONT, font_size=size, color=color, **kwargs)


def formula(value, size=32, color=INK):
    return MathTex(value, font_size=size, color=color)


def left_at(obj, x, y):
    return obj.move_to(xy(x + obj.width / 2, y))


def panel(width, height, x, y):
    return RoundedRectangle(
        width=width, height=height, corner_radius=0.18,
        color=GRID, stroke_width=1.3, fill_color=PANEL, fill_opacity=1,
    ).move_to(xy(x, y))


def polar(theta, center, radius):
    return center + radius * xy(np.cos(theta), np.sin(theta))


def graph_trace(tracker, start, end, point, color, width=4.7):
    full = VMobject(color=color, stroke_width=width).set_points_as_corners(
        [point(t) for t in np.linspace(start, end, 261)]
    )
    partial = full.copy().set_z_index(4)

    def update(mob):
        portion = np.clip((tracker.get_value() - start) / (end - start), 0.0, 1.0)
        mob.pointwise_become_partial(full, 0, portion)

    update(partial)
    return partial.add_updater(update)


class ChordTableToSineCurve(Scene):
    def construct(self):
        self.camera.background_color = BG
        title = left_at(text("从弦表到正弦曲线", 43), -6.35, 3.35)
        self.chapter = self.chapter_label("01", "为什么要查表")
        rule = Line(xy(-6.35, 2.91), xy(6.35, 2.91), color=GRID, stroke_width=1.4)
        band = panel(12.7, 0.87, 0, -3.20)
        self.caption = self.make_caption("古代天文计算，需要把角度换成可以查表的长度。")
        self.play(FadeIn(title, shift=0.12 * UP), FadeIn(self.chapter), Create(rule),
                  FadeIn(band), FadeIn(self.caption), run_time=0.9)
        history = self.chords()
        self.play(FadeOut(history), run_time=0.4)
        diagram = self.graph_setup()
        tracker, path1, path2, live, marks, point_on_graph = diagram
        self.first_turn(tracker, path1, live, marks, point_on_graph)
        self.second_turn(tracker, path2, live, marks, point_on_graph)

        # 保留标题和字幕框，切换到一整圈的两条曲线对照。
        self.clear()
        self.add(title, self.chapter, rule, band, self.caption)
        self.compare_cosine()

    @staticmethod
    def chapter_label(number, name):
        label = text(f"{number}  /  {name}", 23, CYAN)
        return label.move_to(xy(6.35 - label.width / 2, 3.34))

    def set_chapter(self, number, name):
        old, self.chapter = self.chapter, self.chapter_label(number, name)
        return Succession(FadeOut(old), FadeIn(self.chapter))

    @staticmethod
    def make_caption(value):
        return text(value, 25, INK).move_to(xy(0, -3.20))

    def caption_change(self, value):
        old, self.caption = self.caption, self.make_caption(value)
        return Succession(FadeOut(old, run_time=0.12), FadeIn(self.caption, run_time=0.28))

    def chords(self):
        center = xy(-3.60, -0.15)
        radius = 1.84
        theta = PI / 4
        a = polar(theta, center, radius)
        b = polar(-theta, center, radius)
        m = xy(a[0], center[1])
        disk = Circle(radius=radius, color=AXIS, stroke_width=2.4).move_to(center)
        triangle = Polygon(center, a, b, stroke_width=0, fill_color="#315476",
                           fill_opacity=0.32)
        radii = VGroup(Line(center, a, color=SOFT), Line(center, b, color=SOFT))
        ab = Line(a, b, color=CYAN, stroke_width=6)
        angle = Arc(radius=0.52, start_angle=-theta, angle=2 * theta,
                    arc_center=center, color=VIOLET, stroke_width=3.2)
        angle_label = formula(r"2\theta", 28, VIOLET).move_to(center + xy(0.88, 0))
        nodes = VGroup(
            Dot(center, radius=0.045, color=SOFT), Dot(a, radius=0.056, color=CYAN),
            Dot(b, radius=0.056, color=CYAN),
            formula(r"O", 27, SOFT).move_to(center + xy(-0.25, -0.18)),
            formula(r"A", 29, CYAN).move_to(a + xy(0.21, 0.14)),
            formula(r"B", 29, CYAN).move_to(b + xy(0.21, -0.14)),
        )
        circle_title = text("同一圆里，角决定弦长", 26).move_to(xy(-3.55, 2.24))
        radius_label = formula(r"OA=OB=1,\qquad 2\theta=90^\circ", 27, SOFT).move_to(xy(-3.55, -2.31))
        self.play(
            FadeIn(VGroup(circle_title, disk, triangle, radii, nodes, radius_label)),
            Create(ab), Create(angle), FadeIn(angle_label), run_time=1.4,
        )
        self.wait(1.7)

        card = panel(6.46, 4.88, 3.12, -0.08)
        card_title = left_at(text("由角查长度", 31), 0.33, 1.88)
        card_hint = left_at(text("以下用单位圆重新计算，不是原始史表。", 19, SOFT),
                            0.33, 1.35)
        xs = [1.0, 3.08, 5.12]
        ys = [0.15, -0.52, -1.19]
        cells = [
            [r"60^\circ", r"90^\circ", r"120^\circ"],
            [r"1", r"\sqrt{2}", r"\sqrt{3}"],
            [r"\tfrac12", r"\tfrac{\sqrt{2}}2", r"\tfrac{\sqrt{3}}2"],
        ]
        columns = []
        for x, title, values, color in zip(
            xs, ("圆心角", "整条弦", "半弦"), cells, (INK, CYAN, AMBER),
        ):
            column = VGroup(text(title, 22, color).move_to(xy(x, 0.81)))
            column.add(*(formula(v, 29, color).move_to(xy(x, y))
                         for v, y in zip(values, ys)))
            columns.append(column)
        hairline = Line(xy(0.32, 0.47), xy(5.91, 0.47), color=GRID, stroke_width=1.4)
        highlight = RoundedRectangle(
            width=5.63, height=0.58, corner_radius=0.11,
            fill_color="#25394E", fill_opacity=1, stroke_width=0,
        ).move_to(xy(3.04, ys[1]))
        self.play(
            FadeIn(VGroup(card, card_title, card_hint, highlight, hairline,
                          columns[0], columns[1])),
            self.caption_change("早期希腊天文学中使用过弦表，用圆心角查出它所对的弦长。"),
            run_time=1.15,
        )
        self.wait(2.2)

        half_triangle = Polygon(center, m, a, stroke_width=0, fill_color=AMBER,
                                fill_opacity=0.13)
        bisector = DashedLine(center, m, color=SOFT, stroke_width=1.6, dash_length=0.09)
        corner = VMobject(stroke_width=1.6, color=SOFT).set_points_as_corners(
            [m + xy(-0.13, 0), m + xy(-0.13, 0.13), m + xy(0, 0.13)]
        )
        mark_m = VGroup(Dot(m, radius=0.045, color=AMBER),
                        formula(r"M", 27, AMBER).move_to(m + xy(0.26, 0)))
        half = Line(m, a, color=AMBER, stroke_width=6)
        short_arc = Arc(radius=0.53, start_angle=0, angle=theta, arc_center=center,
                        color=AMBER, stroke_width=3.2)
        short_label = formula(r"\theta", 28, AMBER).move_to(center + xy(0.77, 0.28))
        identity = formula(r"AM=\frac{AB}{2}=\sin\theta", 34, AMBER).move_to(xy(3.13, -1.97))
        self.play(
            FadeIn(half_triangle), Create(bisector), Create(corner), FadeIn(mark_m),
            Create(half), FadeOut(angle), FadeOut(angle_label), Create(short_arc),
            FadeIn(short_label), FadeIn(columns[2]), FadeIn(identity),
            self.caption_change("印度数学中也发展了半弦表。取一半，就看见直角三角形里的正弦。"),
            run_time=1.45,
        )
        self.wait(3.3)
        return VGroup(
            circle_title, disk, triangle, radii, nodes, radius_label, ab,
            card, card_title, card_hint, highlight, hairline, *columns,
            half_triangle, bisector, corner, mark_m, half, short_arc, short_label, identity,
        )

    def graph_setup(self):
        left_card = panel(3.94, 4.88, -4.36, -0.08)
        graph_card = panel(8.55, 4.88, 2.08, -0.08)
        center = xy(-4.38, -0.34)
        radius = 1.20
        graph_x = -1.28
        step = 0.86

        def on_graph(theta, height=None):
            if height is None:
                height = np.sin(theta)
            return xy(graph_x + step * theta / (PI / 2), center[1] + radius * height)

        left_heading = text("单位圆上的点", 25).move_to(xy(-4.36, 1.94))
        right_heading = left_at(text("函数图象上的点", 25), -1.84, 1.94)
        circle_formula = formula(r"P=(\cos\theta,\ \sin\theta)", 31, CYAN).move_to(xy(-4.36, 1.52))
        graph_formula = formula(r"Q=(\theta,\ \sin\theta)", 31, AMBER).move_to(xy(3.98, 1.93))

        axes_left = VGroup(
            Arrow(center + xy(-1.48, 0), center + xy(1.57, 0), buff=0,
                  color=AXIS, stroke_width=1.8, max_tip_length_to_length_ratio=0.036),
            Arrow(center + xy(0, -1.39), center + xy(0, 1.47), buff=0,
                  color=AXIS, stroke_width=1.8, max_tip_length_to_length_ratio=0.037),
            formula(r"u", 22, SOFT).move_to(center + xy(1.55, -0.25)),
            formula(r"v", 22, SOFT).move_to(center + xy(-0.18, 1.42)),
            Circle(radius=radius, color=AXIS, stroke_width=2).move_to(center),
        )
        grid = VGroup()
        tags = (r"0", r"\pi/2", r"\pi", r"3\pi/2", r"2\pi",
                r"5\pi/2", r"3\pi", r"7\pi/2", r"4\pi")
        for i, label in enumerate(tags):
            x = on_graph(i * PI / 2)[0]
            grid.add(
                Line(xy(x, -1.69), xy(x, 1.01), color=GRID, stroke_width=1.1),
                Line(xy(x, center[1] - 0.066), xy(x, center[1] + 0.066),
                     color=SOFT, stroke_width=1.2),
                formula(label, 24, SOFT).move_to(xy(x, -1.88)),
            )
        for height in (-1, 1):
            y = on_graph(0, height)[1]
            grid.add(
                Line(xy(graph_x, y), xy(5.82, y), color=GRID, stroke_width=1.2),
                formula(str(height), 22, SOFT).add_background_rectangle(
                    color=PANEL, opacity=1, buff=0.030,
                ).move_to(xy(graph_x - 0.22, y)).set_z_index(2),
            )
        x_axis = Arrow(xy(graph_x, center[1]), xy(6.05, center[1]), buff=0, color=AXIS,
                       stroke_width=2.0, max_tip_length_to_length_ratio=0.023)
        y_axis = Arrow(xy(graph_x, -1.68), xy(graph_x, 1.18), buff=0, color=AXIS,
                       stroke_width=2.0, max_tip_length_to_length_ratio=0.045)
        axes_right = VGroup(
            x_axis, y_axis, formula(r"\theta", 26, SOFT).move_to(xy(6.02, -0.62)),
            formula(r"y", 24, SOFT).move_to(xy(graph_x, 1.37)),
        )
        circle_point_caption = text("横坐标是余弦", 18, SOFT).move_to(xy(-4.36, -2.17))
        graph_point_caption = text("横坐标是角的弧度数", 18, SOFT).move_to(xy(2.08, -2.17))
        self.play(
            FadeIn(VGroup(left_card, graph_card, left_heading, right_heading,
                          circle_formula, graph_formula, axes_left, grid, axes_right,
                          circle_point_caption, graph_point_caption)),
            self.set_chapter("02", "让角成为输入"),
            self.caption_change("现在按现代定义画图。左边转过角，右边就记下这个角和正弦值。"),
            run_time=1.15,
        )
        self.wait(1.7)
        tracker = ValueTracker(0)

        def p():
            return polar(tracker.get_value(), center, radius)

        def q():
            return on_graph(tracker.get_value())

        radius_line = always_redraw(lambda: Line(center, p(), color=CYAN, stroke_width=3.4))

        def vertical():
            delta = p()[1] - center[1]
            if abs(delta) < 1e-6:
                return Line(p(), p() + 0.01 * UP, stroke_opacity=0)
            return Line(p(), xy(p()[0], center[1]), color=AMBER, stroke_width=3.3)

        leg = always_redraw(vertical)
        same_height = always_redraw(
            lambda: DashedLine(p(), q(), color=AMBER, stroke_width=1.45, dash_length=0.10,
                               dashed_ratio=0.42, stroke_opacity=0.47).set_z_index(1)
        )
        p_dot = Dot(p(), radius=0.064, color=CYAN).set_z_index(6)
        q_dot = Dot(q(), radius=0.064, color=AMBER).set_z_index(6)
        p_dot.add_updater(lambda mob: mob.move_to(p()))
        q_dot.add_updater(lambda mob: mob.move_to(q()))
        p_label = formula(r"P", 24, CYAN).set_z_index(7)
        q_label = formula(r"Q", 24, AMBER).set_z_index(7)
        p_label.add_updater(
            lambda mob: mob.move_to(p() + 0.19 * (p() - center)
                                    + xy(0.21 * np.sin(tracker.get_value()) ** 2, 0))
        )
        q_label.add_updater(lambda mob: mob.next_to(q_dot, UP, buff=0.08))
        live = VGroup(same_height, radius_line, leg, p_dot, q_dot, p_label, q_label)

        marks = VGroup().set_z_index(5)
        self.add(tracker)
        self.play(FadeIn(live), run_time=0.5)
        return (tracker, graph_trace(tracker, 0, TAU, on_graph, CYAN),
                graph_trace(tracker, TAU, 2 * TAU, on_graph, VIOLET), live, marks, on_graph)

    def first_turn(self, tracker, trace, live, marks, on_graph):
        stops = [
            (0, r"0", r"0", "起点高度是零。圆上的点和图象上的点，横坐标不同。"),
            (PI / 2, r"\frac{\pi}{2}", r"1", "转四分之一圈，点在最上方，此时正弦等于 1。"),
            (PI, r"\pi", r"0", "转半圈，点到了圆的左边，纵坐标又是零。"),
            (3 * PI / 2, r"\frac{3\pi}{2}", r"-1", "转到横轴下方，就读负的纵坐标。这里读的是坐标，不是长度。"),
            (TAU, r"2\pi", r"0", "转完一圈，圆上的点回到原位。右边记录的角却已经走到了一整圈。"),
        ]
        self.add(trace, marks)
        readout = None
        for i, (theta, angle, height, caption) in enumerate(stops):
            if i > 0:
                self.play(FadeOut(readout), run_time=0.18)
                self.play(tracker.animate.set_value(theta), rate_func=linear, run_time=1.5)
            dot = Dot(on_graph(theta), radius=0.047, color=CYAN).set_z_index(5)
            marks.add(dot)
            readout = formula(r"Q=\left(" + angle + "," + height + r"\right)",
                              29, AMBER).move_to(xy(3.79, 1.40))
            self.play(FadeIn(readout), self.caption_change(caption), run_time=0.42)
            self.wait(1.75 if i not in (3, 4) else 2.35)
        self.play(FadeOut(readout), run_time=0.23)
        trace.clear_updaters()

    def second_turn(self, tracker, trace, live, marks, on_graph):
        cutoff_x = on_graph(TAU)[0]
        cutoff = DashedLine(xy(cutoff_x, -1.72), xy(cutoff_x, 1.05),
                            color=SOFT, stroke_width=1.7, dash_length=0.11)
        self.play(
            self.set_chapter("03", "为什么会重复"), FadeIn(cutoff),
            self.caption_change("不把横坐标归零，让角度继续增加。看看第二圈的高度。"),
            run_time=0.75,
        )
        self.add(trace)
        for theta in (5 * PI / 2, 3 * PI, 7 * PI / 2, 2 * TAU):
            self.play(tracker.animate.set_value(theta), rate_func=linear, run_time=1.13)
            marks.add(Dot(on_graph(theta), radius=0.047, color=VIOLET).set_z_index(5))
            if theta == 5 * PI / 2:
                self.wait(0.9)
        self.wait(0.8)

        trace.clear_updaters()
        for member in live:
            member.clear_updaters()
        first, second = on_graph(PI / 2), on_graph(5 * PI / 2)
        y_top = 1.34
        distance = DoubleArrow(xy(first[0], y_top), xy(second[0], y_top), buff=0,
                               stroke_width=1.9, color=AMBER, tip_length=0.11)
        span = VGroup(
            Line(first, xy(first[0], y_top), color=AMBER, stroke_width=1.2),
            Line(second, xy(second[0], y_top), color=AMBER, stroke_width=1.2),
            distance, formula(r"2\pi", 27, AMBER).next_to(distance, UP, buff=0.08),
            Dot(first, radius=0.073, color=AMBER), Dot(second, radius=0.073, color=AMBER),
        ).set_z_index(7)
        period_formula = formula(r"\sin(\theta+2\pi)=\sin\theta", 34, CYAN).move_to(xy(-4.36, -1.74))
        # 先保留图象，再比较同一位置的一整段；2π 是一个周期，最小性留给学案。
        self.play(FadeOut(live), FadeIn(span), FadeIn(period_formula),
                  self.caption_change("多转一整圈，角增加了 2π，纵坐标对任意起点都不变。"),
                  run_time=1.10)
        self.wait(2.3)
        self.play(self.caption_change("圆上的点回到原位，图象上的横坐标继续向右。2π 是一个周期。"),
                  run_time=0.48)
        self.wait(3.0)

    def compare_cosine(self):
        center = xy(-4.38, -0.34)
        radius = 1.20
        x0 = -1.24

        def graph(theta, height):
            return xy(x0 + 6.90 * theta / TAU, center[1] + radius * height)

        def sine(theta):
            return graph(theta, np.sin(theta))

        def cosine(theta):
            return graph(theta, np.cos(theta))

        tracker = ValueTracker(0)
        left_card = panel(3.94, 4.88, -4.36, -0.08)
        right_card = panel(8.55, 4.88, 2.08, -0.08)
        circle = Circle(radius=radius, color=AXIS, stroke_width=2).move_to(center)
        circle_axes = VGroup(
            Arrow(center + xy(-1.48, 0), center + xy(1.57, 0), color=AXIS,
                  stroke_width=1.7, buff=0, max_tip_length_to_length_ratio=0.037),
            Arrow(center + xy(0, -1.39), center + xy(0, 1.47), color=AXIS,
                  stroke_width=1.7, buff=0, max_tip_length_to_length_ratio=0.037),
            formula(r"u", 22, AMBER).move_to(center + xy(1.52, -0.24)),
            formula(r"v", 22, CYAN).move_to(center + xy(-0.19, 1.44)),
        )
        left_heading = text("圆上的同一个点", 25).move_to(xy(-4.36, 1.94))
        p_formula = MathTex(r"P=(", "u", ",", "v", r")=(\cos\theta,\sin\theta)",
                            font_size=27, color=INK).move_to(xy(-4.36, 1.52))
        p_formula[1].set_color(AMBER)
        p_formula[3].set_color(CYAN)
        heading = left_at(text("同一个角，两条曲线", 25), -1.85, 1.94)
        cosine_key = formula(r"Q_{\mathrm{c}}=(\theta,u)", 28, AMBER).move_to(xy(2.37, 1.93))
        sine_key = formula(r"Q_{\mathrm{s}}=(\theta,v)", 28, CYAN).move_to(xy(4.93, 1.93))
        grid = VGroup()
        angle_labels = [r"0", r"\pi/2", r"\pi", r"3\pi/2", r"2\pi"]
        for i, label in enumerate(angle_labels):
            x = graph(i * PI / 2, 0)[0]
            grid.add(
                Line(xy(x, -1.68), xy(x, 1.01), color=GRID, stroke_width=1.1),
                Line(xy(x, center[1] - 0.057), xy(x, center[1] + 0.057),
                     color=SOFT, stroke_width=1.3),
                formula(label, 26, SOFT).move_to(xy(x, -1.89)),
            )
        for h in (-1, 1):
            y = graph(0, h)[1]
            grid.add(
                Line(xy(x0, y), xy(5.76, y), color=GRID, stroke_width=1.25),
                formula(str(h), 22, SOFT).move_to(xy(x0 - 0.23, y)),
            )
        graph_axes = VGroup(
            Arrow(graph(0, 0), xy(6.04, center[1]), buff=0, color=AXIS,
                  stroke_width=2.0, max_tip_length_to_length_ratio=0.023),
            Arrow(xy(x0, -1.68), xy(x0, 1.18), buff=0, color=AXIS,
                  stroke_width=2.0, max_tip_length_to_length_ratio=0.042),
            formula(r"\theta", 25, SOFT).move_to(xy(6.01, -0.61)),
            formula(r"y", 24, SOFT).move_to(xy(x0, 1.35)),
        )
        self.play(
            self.set_chapter("04", "那余弦呢"),
            self.caption_change("同一个圆上的点，现在取横坐标 u，作为右图的纵坐标。"),
            FadeIn(VGroup(left_card, right_card, circle_axes, circle, left_heading,
                          p_formula, heading, cosine_key, sine_key, grid, graph_axes)),
            run_time=1.15,
        )

        # θ=0 先把单位圆上的一段水平长度复制到图象上，标清坐标换了角色。
        start_p = polar(0, center, radius)
        source = Line(center, start_p, color=AMBER, stroke_width=5).set_z_index(4)
        duplicate = Line(graph(0, 0), cosine(0), color=AMBER, stroke_width=4.3).set_z_index(3)
        p_at_start = Dot(start_p, radius=0.060, color=INK).set_z_index(6)
        c_at_start = Dot(cosine(0), radius=0.064, color=AMBER).set_z_index(6)
        s_at_start = Dot(sine(0), radius=0.058, color=CYAN).set_z_index(6)
        self.play(FadeIn(VGroup(source, p_at_start, s_at_start)), run_time=0.4)
        self.play(TransformFromCopy(source, duplicate), FadeIn(c_at_start), run_time=0.95)
        self.play(self.caption_change("转角都是零，圆上的横坐标是 1，纵坐标是 0，所以右图有两个不同的起点。"),
                  run_time=0.55)
        self.wait(1.9)

        def point():
            return polar(tracker.get_value(), center, radius)

        def segment(a, b, color, width, opacity=1):
            if np.linalg.norm(b - a) < 1e-6:
                return Line(a, a + 0.01 * UP, stroke_opacity=0)
            return Line(a, b, color=color, stroke_width=width, stroke_opacity=opacity)

        def foot():
            return xy(point()[0], center[1])

        live_radius = always_redraw(lambda: Line(center, point(), color=SOFT, stroke_width=1.6))
        live_u = always_redraw(lambda: segment(center, foot(), AMBER, 4.1))
        live_v = always_redraw(lambda: segment(foot(), point(), CYAN, 3.0))
        u_on_graph = always_redraw(
            lambda: segment(graph(tracker.get_value(), 0), cosine(tracker.get_value()),
                            AMBER, 2.3, opacity=0.60)
        )
        cp = Dot(start_p, radius=0.060, color=INK).set_z_index(6)
        cq = Dot(cosine(0), radius=0.064, color=AMBER).set_z_index(6)
        sq = Dot(sine(0), radius=0.058, color=CYAN).set_z_index(6)
        cp.add_updater(lambda mob: mob.move_to(point()))
        cq.add_updater(lambda mob: mob.move_to(cosine(tracker.get_value())))
        sq.add_updater(lambda mob: mob.move_to(sine(tracker.get_value())))
        c_trace = graph_trace(tracker, 0, TAU, cosine, AMBER)
        s_trace = graph_trace(tracker, 0, TAU, sine, CYAN, width=4.1)
        self.remove(source, duplicate, p_at_start, c_at_start, s_at_start)
        self.add(tracker, live_radius, live_u, live_v, u_on_graph, c_trace, s_trace, cp, cq, sq)
        marks = VGroup().set_z_index(5)
        self.add(marks)

        def mark(theta):
            for curve, color in ((sine, CYAN), (cosine, AMBER)):
                marks.add(Dot(curve(theta), radius=0.048, color=color).set_z_index(5))

        mark(0)
        self.play(tracker.animate.set_value(PI / 2), rate_func=linear, run_time=1.42)
        mark(PI / 2)
        self.play(self.caption_change("转到圆的最高点，横坐标是 0，纵坐标是 1。两个输出刚好交换。"),
                  run_time=0.55)
        self.wait(1.7)
        self.play(
            self.caption_change("接着转完这一圈，把角和它对应的两个值都留下来。"),
            run_time=0.45,
        )
        for theta in (PI, 3 * PI / 2, TAU):
            self.play(tracker.animate.set_value(theta), rate_func=linear, run_time=1.2)
            mark(theta)
            if theta == PI:
                self.wait(0.55)
        c_trace.clear_updaters()
        s_trace.clear_updaters()
        self.play(
            FadeOut(cosine_key), FadeOut(sine_key),
            FadeIn(formula(r"y=\cos\theta", 29, AMBER).move_to(xy(2.37, 1.93))),
            FadeIn(formula(r"y=\sin\theta", 29, CYAN).move_to(xy(4.93, 1.93))),
            self.caption_change("两条图象的横坐标都是转角。正弦读圆上的纵坐标，余弦读圆上的横坐标。"),
            run_time=0.75,
        )
        self.wait(3.0)
