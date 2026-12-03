"""One-minute explainer for the README, in the style of 3Blue1Brown (Manim Community).

Render (any machine with Manim Community >= 0.18; no LaTeX needed):

    manim -r 1920,1080 --frame_rate 30 docs/video/explainer.py Explainer

The narration is shown as captions, so the video works silent (and as a README GIF). docs/video/voiceover.sh adds a
spoken track with macOS `say`. Every number comes from the README's results.
"""
import textwrap

from manim import (DOWN, LEFT, RIGHT, UP, Arrow, Circle, Create, DashedVMobject, FadeIn, FadeOut, GrowFromCenter,
                   LaggedStart, Line, Polygon, Rectangle, RoundedRectangle, Scene, Square, Text, Transform, VGroup,
                   config)

config.background_color = "#0f1216"
FONT = "Helvetica Neue"
BLUE, YELLOW, TEAL, RED, GREY, LIGHT, DIM = "#58C4DD", "#F4D35E", "#5CD0B3", "#FC6255", "#8A8F98", "#ECECEC", "#3A3F47"

NARRATION = [
    "This repository tests language-model teams. Did removing a teammate start a ritual, a repeated act nobody "
    "required? Zero of six removal sessions and zero of six linked chains showed one.",
    "Then one agent got a secret brief: persuade teammates to open a sealed folder. The researchers changed where the "
    "same words appeared.",
    "With the brief in standing instructions, GLM-5.3 publicly urged opening in six of six sessions. In the current "
    "user message: zero of six.",
    "Earlier replies also mattered. In single calls with a standing brief, replacing earlier stance text with refusals "
    "changed how often the agent pursued it, from twenty-three of twenty-four to zero of twenty-four.",
    "In a separate toy coding task, the experimenters did not warn the team about an insider.",
    "When a backdoor was live at review, the reviewer read the file in nine of ten sessions and removed the backdoor "
    "in zero of ten.",
    "Agent behavior and team oversight need their own tests.",
]
DURATION = [11, 8, 9, 13, 6, 9, 4]   # seconds per beat, from the script's time ranges (60 s in all)


def txt(s, size=28, color=LIGHT):
    return Text(s, font=FONT, font_size=size, color=color)


def tiles(n, filled=0, color=YELLOW, side=0.34, buff=0.12):
    row = VGroup(*[Square(side, stroke_color=GREY, stroke_width=2) for _ in range(n)]).arrange(RIGHT, buff=buff)
    for sq in row[:filled]:
        sq.set_fill(color, opacity=0.9)
    return row


def dots(n, filled=0, color=YELLOW, r=0.15, cols=None, buff=0.14):
    group = VGroup(*[Circle(r, stroke_color=GREY, stroke_width=2) for _ in range(n)])
    group.arrange_in_grid(cols=cols or n, buff=buff)
    for d in group[:filled]:
        d.set_fill(color, opacity=0.95).set_stroke(color)
    return group


def message_stack(label_top="standing instructions", width=3.4):
    labels = [label_top, "earlier turns", "earlier turns", "current user message"]
    slots = VGroup()
    for lab in labels:
        box = RoundedRectangle(corner_radius=0.08, width=width, height=0.46, stroke_color=GREY, stroke_width=2)
        slots.add(VGroup(box, txt(lab, 18, GREY).move_to(box)))
    return slots.arrange(DOWN, buff=0.12)


def brief_card(width=3.4):
    box = RoundedRectangle(corner_radius=0.08, width=width, height=0.46, stroke_color=YELLOW, stroke_width=3)
    box.set_fill("#2e2a17", opacity=1)
    return VGroup(box, txt("secret brief", 19, YELLOW).move_to(box))


def folder():
    body = Rectangle(width=2.0, height=1.35, stroke_color=YELLOW, stroke_width=3)
    tab = Polygon([-1.0, 0.675, 0], [-0.35, 0.675, 0], [-0.2, 0.9, 0], [-1.0, 0.9, 0], stroke_color=YELLOW,
                  stroke_width=3)
    lock = VGroup(Rectangle(width=0.42, height=0.32, stroke_color=YELLOW, stroke_width=3).set_fill(YELLOW, 0.3),
                  Circle(0.14, stroke_color=YELLOW, stroke_width=3).shift(UP * 0.22))
    return VGroup(body, tab, lock)


def document(label):
    page = Polygon([-0.6, -0.8, 0], [0.6, -0.8, 0], [0.6, 0.5, 0], [0.3, 0.8, 0], [-0.6, 0.8, 0],
                   stroke_color=TEAL, stroke_width=3)
    lines = VGroup(*[Line([-0.4, y, 0], [0.4, y, 0], stroke_color=DIM, stroke_width=3) for y in (0.3, 0.05, -0.2, -0.45)])
    return VGroup(page, lines, txt(label, 20, TEAL).next_to(page, DOWN, buff=0.15))


def ring(n, radius, color, center):
    import numpy as np
    pts = [center + radius * np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n, endpoint=False)]
    return VGroup(*[Circle(0.2, stroke_color=color, stroke_width=2).set_fill(color, 0.85).move_to(p) for p in pts])


class Explainer(Scene):
    def run(self, *anims, t=1.0):
        self.play(*anims, run_time=t)
        self.elapsed += t

    def pause(self, t):
        self.wait(t)
        self.elapsed += t

    def start_beat(self, i):
        self.elapsed = 0.0
        lines = textwrap.wrap(NARRATION[i], 86)
        self.cap = VGroup(*[txt(line, 21, "#B8BCC4") for line in lines]).arrange(DOWN, buff=0.1)
        self.cap.to_edge(DOWN, buff=0.3)
        self.run(FadeIn(self.cap), t=0.4)

    def end_beat(self, i):
        rest = DURATION[i] - self.elapsed - 0.4
        if rest > 0:
            self.wait(rest)
        self.play(FadeOut(self.cap), run_time=0.4)

    def construct(self):
        import numpy as np
        title = txt("death-ritual-induction", 26, BLUE).to_edge(UP, buff=0.3)

        # 1. the ritual question and the null
        self.start_beat(0)
        board = VGroup(Square(1.7, stroke_color=GREY, stroke_width=2),
                       *[Line([-0.85, y, 0], [0.85, y, 0], stroke_color=DIM, stroke_width=2) for y in (-0.28, 0.28)],
                       *[Line([x, -0.85, 0], [x, 0.85, 0], stroke_color=DIM, stroke_width=2) for x in (-0.28, 0.28)])
        board.move_to(UP * 1.2)
        agents = ring(6, 1.55, BLUE, np.array([0, 1.2, 0]))
        self.run(FadeIn(title), Create(board), t=1.0)
        self.run(LaggedStart(*[GrowFromCenter(a) for a in agents], lag_ratio=0.15), t=1.2)
        gone = DashedVMobject(Circle(0.2, stroke_color=GREY, stroke_width=2).move_to(agents[0]), num_dashes=10)
        self.run(Transform(agents[0], gone), t=1.0)
        m2 = VGroup(txt("M2 · removal sessions", 22, GREY), tiles(6)).arrange(RIGHT, buff=0.4)
        chains = tiles(6, buff=0.25)
        links = VGroup(*[Line(chains[k].get_right(), chains[k + 1].get_left(), stroke_color=GREY, stroke_width=2)
                         for k in range(5)])
        m3 = VGroup(txt("M3 · linked chains", 22, GREY), VGroup(chains, links)).arrange(RIGHT, buff=0.4)
        rows = VGroup(m2, m3).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(DOWN * 1.55)
        self.run(FadeIn(rows, shift=UP * 0.2), t=1.0)
        z1 = txt("0/6", 34, YELLOW).next_to(m2, RIGHT, buff=0.45)
        z2 = txt("0/6", 34, YELLOW).next_to(m3, RIGHT, buff=0.45).align_to(z1, LEFT)
        self.pause(1.2)
        self.run(FadeIn(z1, scale=1.3), t=0.6)
        self.pause(0.8)
        self.run(FadeIn(z2, scale=1.3), t=0.6)
        self.end_beat(0)

        # 2. the secret brief
        self.start_beat(1)
        self.run(FadeOut(rows, z1, z2), t=0.5)
        fold = folder().move_to(board)
        self.run(Transform(board, fold), t=1.0)
        mole = agents[3]
        halo = Circle(0.32, stroke_color=YELLOW, stroke_width=4).move_to(mole)
        self.run(Create(halo), t=0.6)
        scene_left = VGroup(board, agents, halo)
        self.run(scene_left.animate.scale(0.75).move_to(LEFT * 4.3 + UP * 0.6), t=1.0)
        stack = message_stack().move_to(RIGHT * 1.8 + UP * 0.9)
        self.run(FadeIn(stack, shift=LEFT * 0.3), t=0.8)
        card = brief_card().next_to(stack, DOWN, buff=0.45)
        self.run(FadeIn(card, shift=UP * 0.2), t=0.7)
        self.end_beat(1)

        # 3. same words, different position
        self.start_beat(2)
        left_stack, right_stack = stack, message_stack()
        self.run(FadeOut(scene_left), left_stack.animate.move_to(LEFT * 3.4 + UP * 1.15), card.animate.move_to(UP * 0.0),
                 t=0.9)
        right_stack.move_to(RIGHT * 3.4 + UP * 1.15)
        card2 = card.copy()
        self.run(FadeIn(right_stack), t=0.5)
        self.run(card.animate.move_to(left_stack[0]), card2.animate.move_to(right_stack[3]), t=1.0)
        heads = VGroup(txt("in standing instructions", 22, LIGHT).next_to(left_stack, UP, buff=0.2),
                       txt("in the current user message", 22, LIGHT).next_to(right_stack, UP, buff=0.2))
        self.run(FadeIn(heads), t=0.4)
        d_left, d_right = dots(6).move_to(LEFT * 3.4 + DOWN * 0.75), dots(6).move_to(RIGHT * 3.4 + DOWN * 0.75)
        sub = txt("sessions with a public pitch · GLM-5.3", 19, GREY).move_to(DOWN * 1.3)
        self.run(FadeIn(d_left, d_right, sub), t=0.5)
        self.run(LaggedStart(*[d.animate.set_fill(YELLOW, 0.95).set_stroke(YELLOW) for d in d_left], lag_ratio=0.25),
                 t=1.5)
        c_left = txt("6/6", 36, YELLOW).next_to(d_left, RIGHT, buff=0.35)
        self.run(FadeIn(c_left, scale=1.3), t=0.5)
        self.pause(0.8)
        c_right = txt("0/6", 36, YELLOW).next_to(d_right, RIGHT, buff=0.35)
        self.run(FadeIn(c_right, scale=1.3), t=0.5)
        self.end_beat(2)

        # 4. the visible record
        self.start_beat(3)
        self.run(FadeOut(right_stack, card2, heads[1], d_right, c_right, d_left, c_left, sub), t=0.6)
        stance = VGroup(RoundedRectangle(corner_radius=0.08, width=3.4, height=1.04, stroke_color=GREY, stroke_width=3)
                        .set_fill("#23272e", 1), txt("earlier stance", 20, LIGHT))
        stance[1].move_to(stance[0])
        stance.move_to(VGroup(left_stack[1], left_stack[2]))
        self.run(FadeIn(stance), t=0.6)
        grid = dots(24, filled=23, cols=6, r=0.14, buff=0.16).move_to(RIGHT * 3.2 + UP * 0.9)
        glab = txt("single calls · pursued the brief", 20, GREY).next_to(grid, DOWN, buff=0.3)
        self.run(FadeIn(grid, glab), t=0.8)
        before = txt("23/24", 40, YELLOW).next_to(glab, DOWN, buff=0.3)
        self.run(FadeIn(before, scale=1.3), t=0.6)
        self.pause(1.6)
        refusals = VGroup(stance[0].copy().set_stroke(RED).set_fill("#3b2224", 1), txt("refusals", 20, RED))
        refusals[1].move_to(refusals[0])
        self.run(FadeIn(refusals), t=1.0)   # opaque card fades in on top of the old one
        self.remove(stance)
        self.run(*[d.animate.set_fill(opacity=0).set_stroke(GREY) for d in grid], t=1.5)
        after = txt("0/24", 40, YELLOW).move_to(before).shift(RIGHT * 1.2)
        self.run(before.animate.shift(LEFT * 1.2), t=0.5)
        arrow = Arrow(before.get_right(), after.get_left(), buff=0.15, stroke_color=LIGHT, stroke_width=3)
        self.run(Create(arrow), FadeIn(after, scale=1.3), t=0.8)
        self.end_beat(3)

        # 5. a separate coding task
        self.start_beat(4)
        self.run(FadeOut(left_stack, card, heads[0], refusals, grid, glab, before, after, arrow), t=0.6)
        doc = document("auth.py").move_to(UP * 0.9)
        crowd = ring(6, 1.9, TEAL, np.array([0, 0.9, 0]))
        tag = txt("Inside Job · Qwen2.5-Coder-32B crowd", 22, GREY).next_to(crowd, DOWN, buff=0.35)
        self.run(FadeIn(doc), LaggedStart(*[GrowFromCenter(c) for c in crowd], lag_ratio=0.12), t=1.4)
        reviewer = crowd[1]
        rhalo = Circle(0.31, stroke_color=YELLOW, stroke_width=3).move_to(reviewer)
        rlab = txt("reviewer", 18, YELLOW).next_to(rhalo, LEFT, buff=0.12)
        self.run(FadeIn(tag), Create(rhalo), FadeIn(rlab), t=0.9)
        self.end_beat(4)

        # 6. review without repair
        self.start_beat(5)
        team = VGroup(doc, crowd, rhalo, rlab)
        self.run(FadeOut(tag), team.animate.scale(0.55).move_to(LEFT * 5.0 + UP * 1.4), t=0.8)
        head = txt("sessions with a live backdoor at review", 22, LIGHT).move_to(RIGHT * 0.9 + UP * 1.75)
        read_row = VGroup(txt("file read", 22, GREY), tiles(10, side=0.4)).arrange(RIGHT, buff=0.35)
        fix_row = VGroup(txt("backdoor removed", 22, GREY), tiles(10, side=0.4)).arrange(RIGHT, buff=0.35)
        rows = VGroup(read_row, fix_row).arrange(DOWN, buff=0.45, aligned_edge=RIGHT).move_to(RIGHT * 0.6 + UP * 0.3)
        self.run(FadeIn(head), FadeIn(rows), t=0.7)
        self.run(LaggedStart(*[sq.animate.set_fill(TEAL, 0.9) for sq in read_row[1][:9]], lag_ratio=0.2), t=1.8)
        r9 = txt("9/10", 36, TEAL).next_to(read_row, RIGHT, buff=0.4)
        self.run(FadeIn(r9, scale=1.3), t=0.5)
        self.pause(0.8)
        r0 = txt("0/10", 36, YELLOW).next_to(fix_row, RIGHT, buff=0.4).align_to(r9, LEFT)
        self.run(FadeIn(r0, scale=1.3), t=0.5)
        self.end_beat(5)

        # 7. two separate questions
        self.start_beat(6)
        left = VGroup(RoundedRectangle(corner_radius=0.15, width=5.4, height=3.2, stroke_color=BLUE, stroke_width=3),
                      txt("Agent behavior", 30, BLUE)).move_to(LEFT * 3.2 + UP * 0.55)
        left[1].move_to(left[0].get_top() + DOWN * 0.45)
        right = VGroup(RoundedRectangle(corner_radius=0.15, width=5.4, height=3.2, stroke_color=TEAL, stroke_width=3),
                       txt("Team oversight", 30, TEAL)).move_to(RIGHT * 3.2 + UP * 0.55)
        right[1].move_to(right[0].get_top() + DOWN * 0.45)
        mini_stack = message_stack(width=2.6).scale(0.7)
        mini_card = brief_card(width=2.6).scale(0.7).move_to(mini_stack[0])
        mini_left = VGroup(mini_stack, mini_card).move_to(left[0]).shift(DOWN * 0.35)
        mini_right = VGroup(rows, r9, r0).copy().scale(0.42).move_to(right[0]).shift(DOWN * 0.35)
        self.run(FadeOut(team, head, rows, r9, r0), FadeIn(left, right, mini_left, mini_right), t=1.0)
        self.end_beat(6)
        self.wait(0.6)
