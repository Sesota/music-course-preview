"""
Lesson 01 Animation 1: The Cycle Clock
Visualizes what a "cycle" means in Strudel - a circular loop of time.
Shows how events are distributed around the clock face.
"""

import numpy as np
from manim import (
    UL,
    BLUE,
    BOLD,
    Circle,
    Create,
    DEGREES,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    GRAY,
    GREEN,
    Integer,
    LEFT,
    LaggedStart,
    Line,
    ORANGE,
    ORIGIN,
    PI,
    RED,
    RIGHT,
    Rotate,
    Text,
    Transform,
    UP,
    VGroup,
    WHITE,
    Write,
    YELLOW,
    AnimationGroup,
    linear,
)
from manim_voiceover import VoiceoverScene
from manim_utils import Colors, ClockHelpers, VoiceoverHelpers
from pattern_utils import PatternParser, ReferencePatternVisualizer
from animation_constants import CycleClockLayout, Typography


class CycleClock(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("What is a Cycle?", font_size=Typography.TITLE, color=BLUE)
        subtitle = Text(
            "Strudel's Basic Time Unit",
            font_size=Typography.SUBTITLE,
            color=GRAY,
        )
        subtitle.next_to(title, DOWN, buff=0.3)

        with self.voiceover(text="In Strudel, a cycle is the basic unit of time. Think of it like one rotation around a clock.") as tracker:
            self.play(Write(title))
            self.play(FadeIn(subtitle))
            self.wait(tracker.duration - 2)
        self.play(FadeOut(title), FadeOut(subtitle))

        # Main clock
        clock, center_dot = ClockHelpers.create_clock(radius=CycleClockLayout.RADIUS)

        # Clock markers (12 divisions like a clock)
        markers = VGroup()
        for i in range(12):
            angle = i * 30 * DEGREES
            start = CycleClockLayout.RADIUS * np.array(
                [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
            )
            end = (CycleClockLayout.RADIUS - 0.2) * np.array(
                [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
            )
            markers.add(Line(start, end, color=GRAY, stroke_width=2))

        # Quarter markers (bold)
        quarter_markers, _ = ClockHelpers.create_clock_markers(
            radius=CycleClockLayout.RADIUS, num_major=4, major_color=YELLOW
        )

        # Labels for quarters
        labels = VGroup()
        beat_positions = [
            UP * CycleClockLayout.LABEL_RADIUS,
            RIGHT * CycleClockLayout.LABEL_RADIUS,
            DOWN * CycleClockLayout.LABEL_RADIUS,
            LEFT * CycleClockLayout.LABEL_RADIUS,
        ]
        beat_names = ["Beat 1", "Beat 2", "Beat 3", "Beat 4"]
        for pos, name in zip(beat_positions, beat_names):
            label = Text(name, font_size=24, color=YELLOW)
            label.move_to(pos)
            labels.add(label)

        with self.voiceover(text="Let's visualize a cycle as a clock. We divide it into beats, typically four beats per cycle.") as tracker:
            self.play(Create(clock), Create(center_dot))
            self.play(Create(markers), run_time=0.5)
            self.wait(0.5)
            self.play(Create(quarter_markers), run_time=0.5)
            self.play(FadeIn(labels), run_time=0.5)

        # Explanation text
        explanation = Text(
            "One complete rotation = One Cycle",
            font_size=Typography.EXPLANATION,
            color=GREEN,
        ).to_edge(DOWN, buff=0.5)

        with self.voiceover(text="One complete rotation around the clock equals one cycle.") as tracker:
            self.play(Write(explanation))
            self.wait(tracker.duration - 1)

        # Sweeping hand to show cycle progression
        hand = ClockHelpers.create_clock_hand(
            length=CycleClockLayout.HAND_LENGTH, color=Colors.EVENT
        )

        with self.voiceover(text="Watch as the hand sweeps around, completing one full cycle. Everything in Strudel happens within these cycles.") as tracker:
            self.play(Create(hand))
            # Rotate hand around clock
            self.play(
                Rotate(hand, 2 * PI, about_point=ORIGIN),
                rate_func=linear,
                run_time=4,
            )
            self.wait(0.5)

        # Show multiple cycles
        cycle_counter = Text("1", color=BLUE, font_size=Typography.COUNTER).to_corner(UL)
        cycle_label = Text("Cycle:", font_size=Typography.EXPLANATION, color=BLUE).next_to(
            cycle_counter, LEFT
        )

        with self.voiceover(text="Cycles repeat continuously. Your patterns loop over and over, each time completing one cycle.") as tracker:
            self.play(FadeIn(cycle_label), FadeIn(cycle_counter))
            for i in range(2, 5):
                new_counter = Text(str(i), color=BLUE, font_size=40).move_to(cycle_counter)
                self.play(
                    Rotate(hand, 2 * PI, about_point=ORIGIN),
                    Transform(cycle_counter, new_counter),
                    rate_func=linear,
                    run_time=2,
                )
            self.wait(0.5)

        # Fade out and show tempo connection
        self.play(
            FadeOut(hand),
            FadeOut(cycle_counter),
            FadeOut(cycle_label),
            FadeOut(explanation),
            FadeOut(labels),
        )

        # CPS explanation
        cps_text = (
            VGroup(
                Text("setcps(0.9)", font_size=Typography.COUNTER, color=ORANGE),
                Text(
                    "= 0.9 cycles per second",
                    font_size=Typography.EXPLANATION,
                    color=GRAY,
                ),
                Text(
                    "= One cycle every 1.11 seconds",
                    font_size=Typography.INFO,
                    color=GRAY,
                ),
            )
            .arrange(DOWN, buff=0.3)
            .to_edge(DOWN, buff=1)
        )

        with self.voiceover(text="You control tempo with CPS, or cycles per second. For example, point nine CPS means point nine cycles happen every second.") as tracker:
            self.play(Write(cps_text[0]))
            self.wait(0.5)
            self.play(FadeIn(cps_text[1]))
            self.wait(0.5)
            self.play(FadeIn(cps_text[2]))
            self.wait(tracker.duration - 2)

        # Show actual timing with hand
        hand2 = Line(
            ORIGIN,
            UP * CycleClockLayout.CPS_HAND_LENGTH,
            color=GREEN,
            stroke_width=6,
        )
        hand2.add_tip(tip_length=0.2)

        with self.voiceover(text="Let's see what point nine cycles per second looks like. Notice the rhythm as the hand rotates.") as tracker:
            self.play(Create(hand2))
            # Rotate at 0.9 cps (1.11 seconds per cycle)
            for _ in range(3):
                self.play(
                    Rotate(hand2, 2 * PI, about_point=ORIGIN),
                    rate_func=linear,
                    run_time=1.11,
                )

        self.wait(2)


class EventDistribution(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text(
            'Events Within a Cycle: "bd*4"', font_size=Typography.SECTION, color=BLUE
        )

        with self.voiceover(text="Now let's see how events are distributed within a cycle. The pattern B D times four creates four kick drums.") as tracker:
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.5))

        # Clock
        clock, center_dot = ClockHelpers.create_clock(radius=CycleClockLayout.EVENT_RADIUS)

        # Quarter markers
        quarter_markers, _ = ClockHelpers.create_clock_markers(
            radius=CycleClockLayout.EVENT_RADIUS, num_major=4, major_color=YELLOW
        )

        with self.voiceover(text="Each kick drum is placed evenly around the cycle, one at each beat.") as tracker:
            self.play(Create(clock), Create(center_dot), Create(quarter_markers))
            self.wait(0.5)

            # Code annotation
            code = Text(
                '"bd*4" = 4 kick drums per cycle',
                font_size=Typography.EXPLANATION,
                color=GREEN,
            )
            code.to_edge(DOWN, buff=1)
            self.play(Write(code))
            self.wait(tracker.duration - 2)

        # Place 4 kick drum dots
        kicks = VGroup()
        for i in range(4):
            angle = i * 90 * DEGREES
            pos = CycleClockLayout.EVENT_RADIUS * np.array(
                [np.cos(angle + PI / 2), np.sin(angle + PI / 2), 0]
            )
            kick = Dot(pos, radius=0.15, color=RED)
            kick_label = Text("BD", font_size=Typography.SMALL_LABEL, color=RED, weight=BOLD)
            kick_label.next_to(kick, direction=pos / 2, buff=0.3)
            kicks.add(VGroup(kick, kick_label))

        self.play(LaggedStart(*[FadeIn(k) for k in kicks], lag_ratio=0.3))
        self.wait(1)

        # Highlight each beat using reference visualizer helpers
        hand = Line(
            ORIGIN,
            UP * CycleClockLayout.EVENT_HAND_LENGTH,
            color=ORANGE,
            stroke_width=4,
        )
        hand.add_tip(tip_length=0.15)
        self.play(Create(hand))

        kick_dots = VGroup(*[kick_group[0] for kick_group in kicks])
        pattern_events = PatternParser.parse_mini_notation("bd*4")
        cycle_duration = 2.4

        for _ in range(2):
            highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                kick_dots,
                pattern_events,
                total_duration=cycle_duration,
                color=YELLOW,
            )
            self.play(
                AnimationGroup(
                    Rotate(
                        hand,
                        2 * PI,
                        about_point=ORIGIN,
                        rate_func=linear,
                        run_time=cycle_duration,
                    ),
                    *highlight_anims,
                    lag_ratio=0,
                ),
                run_time=cycle_duration,
            )

        self.wait(1)

        # Transform to show bd*8
        self.play(FadeOut(hand))

        new_code = Text(
            '"bd*8" = 8 kick drums per cycle',
            font_size=Typography.EXPLANATION,
            color=BLUE,
        )
        new_code.to_edge(DOWN, buff=1)

        self.play(Transform(code, new_code))
        self.wait(0.5)

        # Remove old kicks and show 8
        self.play(FadeOut(kicks))

        kicks8 = VGroup()
        for i in range(8):
            angle = i * 45 * DEGREES
            pos = CycleClockLayout.EVENT_RADIUS * np.array(
                [np.cos(angle + PI / 2), np.sin(angle + PI / 2), 0]
            )
            kick = Dot(pos, radius=0.12, color=BLUE)
            kicks8.add(kick)

        self.play(LaggedStart(*[FadeIn(k) for k in kicks8], lag_ratio=0.15))
        self.wait(2)
