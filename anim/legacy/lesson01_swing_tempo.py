"""
Lesson 01 Animation 5: Swing and Triplet Feel
Visualizes how swing timing changes the groove.
"""

from manim import (
    Arc,
    Arrow,
    BLUE,
    Create,
    DEGREES,
    DOWN,
    DashedLine,
    Dot,
    FadeOut,
    GRAY,
    GREEN,
    GrowArrow,
    GrowFromCenter,
    LEFT,
    LaggedStart,
    Line,
    ORANGE,
    ORIGIN,
    PI,
    PURPLE,
    RED,
    RIGHT,
    Rectangle,
    Rotate,
    Scene,
    Text,
    UP,
    VGroup,
    ValueTracker,
    WHITE,
    Write,
    YELLOW,
    always_redraw,
    linear,
)
from manim_voiceover import VoiceoverScene
from manim_utils import Colors, TimelineHelpers, VoiceoverHelpers


class SwingTiming(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("Swing & Triplet Feel", font_size=42, color=BLUE)

        with self.voiceover(
            text="Swing adds groove by shifting the timing of certain notes. Let's compare straight timing with swing."
        ) as tracker:
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.3))

        # First show straight timing
        subtitle1 = Text(
            "Straight Timing (no swing)", font_size=30, color=GREEN
        )
        subtitle1.shift(UP * 2)

        with self.voiceover(
            text="First, here's straight timing where all notes are evenly spaced."
        ) as tracker:
            self.play(Write(subtitle1))
            self.wait(tracker.duration - 1)

        # Timeline for straight timing
        timeline1 = Line(LEFT * 5, RIGHT * 5, color=WHITE, stroke_width=3)
        timeline1.shift(UP * 0.5)

        # 8 evenly spaced hits
        straight_hits = VGroup()
        for i in range(8):
            x = -5 + (10 / 8) * (i + 0.5)
            dot = Dot(
                timeline1.get_start() + RIGHT * (x + 5),
                radius=0.12,
                color=GREEN,
            )
            straight_hits.add(dot)

        self.play(Create(timeline1))
        self.play(
            LaggedStart(
                *[GrowFromCenter(d) for d in straight_hits], lag_ratio=0.15
            )
        )

        # Animate playback
        playhead1 = Line(UP * 0.3, DOWN * 0.3, color=ORANGE, stroke_width=6)
        playhead1.move_to(timeline1.get_start() + UP * 0.5)
        self.play(Create(playhead1))

        for hit in straight_hits:
            self.play(
                playhead1.animate.move_to(hit.get_center() + UP * 0.5),
                hit.animate.scale(1.5).set_color(YELLOW),
                rate_func=linear,
                run_time=0.3,
            )
            self.play(
                hit.animate.scale(1 / 1.5).set_color(GREEN), run_time=0.1
            )

        self.wait(1)

        # Now show swing timing
        self.play(
            FadeOut(playhead1),
            subtitle1.animate.shift(UP * 1.5).set_opacity(0.5),
            timeline1.animate.shift(UP * 1.5).set_opacity(0.5),
            straight_hits.animate.shift(UP * 1.5).set_opacity(0.5),
        )

        subtitle2 = Text("Swing Timing", font_size=30, color=ORANGE)
        subtitle2.shift(DOWN * 0.5)
        self.play(Write(subtitle2))

        swing_code = Text(
            ".swing(0.12)", font_size=24, color=YELLOW, font="monospace"
        )
        swing_code.next_to(subtitle2, DOWN, buff=0.3)
        self.play(Write(swing_code))
        self.wait(0.5)

        # Timeline for swing
        timeline2 = Line(LEFT * 5, RIGHT * 5, color=WHITE, stroke_width=3)
        timeline2.shift(DOWN * 2)

        # Swing hits: every other hit is delayed
        swing_hits = VGroup()
        for i in range(8):
            # Base position
            x = -5 + (10 / 8) * (i + 0.5)

            # Apply swing to every other hit
            if i % 2 == 1:
                x += 0.3  # Delay the offbeat

            dot = Dot(
                timeline2.get_start() + RIGHT * (x + 5),
                radius=0.12,
                color=ORANGE,
            )
            swing_hits.add(dot)

        self.play(Create(timeline2))
        self.play(
            LaggedStart(
                *[GrowFromCenter(d) for d in swing_hits], lag_ratio=0.15
            )
        )

        # Draw arrows showing the shift
        arrows = VGroup()
        for i in range(1, 8, 2):  # Odd indices
            straight_pos = straight_hits[i].get_center() + DOWN * 1.5
            swing_pos = swing_hits[i].get_center()

            arrow = Arrow(
                straight_pos + UP * 0.3,
                swing_pos + DOWN * 0.3,
                color=YELLOW,
                buff=0.1,
                stroke_width=3,
                max_tip_length_to_length_ratio=0.2,
            )
            arrows.add(arrow)

        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2))
        self.wait(1)

        # Animate swing playback
        playhead2 = Line(UP * 0.3, DOWN * 0.3, color=RED, stroke_width=6)
        playhead2.move_to(swing_hits[0].get_center() + UP * 0.5)
        self.play(Create(playhead2))

        for i, hit in enumerate(swing_hits):
            # On-beat notes are quicker, off-beat notes are delayed
            duration = 0.25 if i % 2 == 0 else 0.35

            self.play(
                playhead2.animate.move_to(hit.get_center() + UP * 0.5),
                hit.animate.scale(1.5).set_color(YELLOW),
                rate_func=linear,
                run_time=duration,
            )
            self.play(
                hit.animate.scale(1 / 1.5).set_color(ORANGE), run_time=0.1
            )

        self.wait(2)

        # Clear and show triplet explanation
        self.play(
            *[
                FadeOut(mob)
                for mob in [
                    subtitle1,
                    timeline1,
                    straight_hits,
                    subtitle2,
                    swing_code,
                    timeline2,
                    swing_hits,
                    arrows,
                    playhead2,
                ]
            ]
        )

        triplet_title = Text("Triplet Feel: @3", font_size=36, color=PURPLE)
        triplet_title.shift(UP * 2)
        self.play(Write(triplet_title))

        explanation = Text(
            "Divides each beat into 3 parts (12/8 feel)",
            font_size=24,
            color=GRAY,
        ).next_to(triplet_title, DOWN, buff=0.3)
        self.play(Write(explanation))
        self.wait(1)

        # Show beat division
        beat_bar = Rectangle(width=10, height=1, color=WHITE, stroke_width=3)
        beat_bar.shift(DOWN * 0.5)

        beat_label = Text("One Beat", font_size=24, color=WHITE)
        beat_label.next_to(beat_bar, UP, buff=0.3)

        self.play(Create(beat_bar), Write(beat_label))

        # Divide into 3
        triplet_dividers = VGroup()
        for i in range(1, 3):
            x = -5 + (10 * i / 3)
            divider = DashedLine(
                beat_bar.get_top() + RIGHT * x,
                beat_bar.get_bottom() + RIGHT * x,
                color=YELLOW,
                stroke_width=2,
            )
            triplet_dividers.add(divider)

        self.play(Create(triplet_dividers))

        # Place triplet markers
        triplet_dots = VGroup()
        for i in range(3):
            x = -5 + (10 * (i + 0.5) / 3)
            dot = Dot(
                beat_bar.get_center() + RIGHT * x, radius=0.1, color=PURPLE
            )
            triplet_dots.add(dot)

        self.play(
            LaggedStart(
                *[GrowFromCenter(d) for d in triplet_dots], lag_ratio=0.2
            )
        )

        triplet_labels = VGroup(
            Text("1", font_size=20, color=PURPLE),
            Text("2", font_size=20, color=PURPLE),
            Text("3", font_size=20, color=PURPLE),
        )
        for i, label in enumerate(triplet_labels):
            label.next_to(triplet_dots[i], DOWN, buff=0.3)

        self.play(Write(triplet_labels))
        self.wait(1.5)

        # Show pattern with triplets
        pattern_code = Text(
            's("<hh ~>@3")', font_size=28, color=YELLOW, font="monospace"
        )
        pattern_code.shift(DOWN * 2.5)
        self.play(Write(pattern_code))

        pattern_explanation = Text(
            "Plays: hh rest rest | hh rest rest | hh rest rest | ...",
            font_size=20,
            color=GRAY,
        ).next_to(pattern_code, DOWN, buff=0.3)
        self.play(Write(pattern_explanation))

        self.wait(2)


class TempoVisualization(Scene):
    def construct(self):
        # Title
        title = Text("Understanding Tempo", font_size=42, color=BLUE)
        self.play(Write(title))
        self.wait(1)
        self.play(title.animate.to_edge(UP, buff=0.3))

        # Show CPS to BPM conversion
        cps_value = ValueTracker(0.9)

        cps_text = always_redraw(
            lambda: Text(
                f"setcps({cps_value.get_value():.2f})",
                font_size=36,
                color=ORANGE,
                font="monospace",
            ).shift(UP * 1.5)
        )

        bpm_text = always_redraw(
            lambda: Text(
                f"≈ {cps_value.get_value() * 60:.0f} BPM",
                font_size=32,
                color=GREEN,
            ).next_to(cps_text, DOWN, buff=0.5)
        )

        explanation = Text(
            "CPS = Cycles Per Second | BPM = Beats Per Minute",
            font_size=22,
            color=GRAY,
        ).next_to(bpm_text, DOWN, buff=0.5)

        self.play(Write(cps_text), Write(bpm_text), Write(explanation))
        self.wait(1)

        # Visual metronome
        metronome_arm = Line(ORIGIN, UP * 2, color=BLUE, stroke_width=6)
        metronome_arm.add_tip(tip_length=0.2)
        metronome_arm.shift(DOWN * 1.5)

        metronome_base = Arc(
            radius=0.3, start_angle=PI, angle=PI, color=WHITE, stroke_width=4
        ).shift(DOWN * 1.5)

        self.play(Create(metronome_base), Create(metronome_arm))
        self.wait(0.5)

        # Swing metronome at current tempo
        for _ in range(4):
            self.play(
                Rotate(
                    metronome_arm,
                    30 * DEGREES,
                    about_point=metronome_arm.get_start(),
                ),
                run_time=1 / (2 * cps_value.get_value()),
            )
            self.play(
                Rotate(
                    metronome_arm,
                    -30 * DEGREES,
                    about_point=metronome_arm.get_start(),
                ),
                run_time=1 / (2 * cps_value.get_value()),
            )

        self.wait(1)

        # Change tempo
        tempo_label = Text("Changing tempo...", font_size=28, color=YELLOW)
        tempo_label.to_edge(DOWN, buff=1)
        self.play(Write(tempo_label))

        # Slow down
        self.play(cps_value.animate.set_value(0.5), run_time=2)
        self.wait(0.5)

        # Swing at slower tempo
        for _ in range(3):
            self.play(
                Rotate(
                    metronome_arm,
                    30 * DEGREES,
                    about_point=metronome_arm.get_start(),
                ),
                run_time=1 / (2 * cps_value.get_value()),
            )
            self.play(
                Rotate(
                    metronome_arm,
                    -30 * DEGREES,
                    about_point=metronome_arm.get_start(),
                ),
                run_time=1 / (2 * cps_value.get_value()),
            )

        self.wait(0.5)

        # Speed up
        self.play(cps_value.animate.set_value(1.2), run_time=2)
        self.wait(0.5)

        # Swing at faster tempo
        for _ in range(5):
            self.play(
                Rotate(
                    metronome_arm,
                    30 * DEGREES,
                    about_point=metronome_arm.get_start(),
                ),
                run_time=1 / (2 * cps_value.get_value()),
            )
            self.play(
                Rotate(
                    metronome_arm,
                    -30 * DEGREES,
                    about_point=metronome_arm.get_start(),
                ),
                run_time=1 / (2 * cps_value.get_value()),
            )

        self.wait(2)
