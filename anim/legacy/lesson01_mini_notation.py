"""
Lesson 01 Animation 2: Mini-Notation Explained
Visualizes how mini-notation patterns work: *, ~, [], <>
"""

from manim import (
    BLUE,
    BOLD,
    Create,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    GRAY,
    GREEN,
    GrowFromCenter,
    LEFT,
    LaggedStart,
    Line,
    ORANGE,
    RED,
    RIGHT,
    Rectangle,
    Text,
    TransformFromCopy,
    UL,
    UP,
    VGroup,
    WHITE,
    Write,
    YELLOW,
    AnimationGroup,
    linear,
)
from manim_voiceover import VoiceoverScene
from manim_utils import Colors, AnimationHelpers, TimelineHelpers, VoiceoverHelpers
from pattern_utils import PatternParser, ReferencePatternVisualizer


class MiniNotationMultiply(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("Mini-Notation: Multiplication", font_size=42, color=BLUE)

        with self.voiceover(
            text="Strudel uses a special mini-notation to create patterns. Let's start with the multiplication operator."
        ) as tracker:
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.4))

        # Show the pattern
        pattern = Text('"bd*4"', font_size=48, color=YELLOW, font="monospace")

        with self.voiceover(
            text="The pattern B D times four creates four kick drum hits."
        ) as tracker:
            self.play(Write(pattern))
            self.wait(1)
            self.play(pattern.animate.shift(UP * 1.5))

        # Break it down
        breakdown = VGroup(
            Text('"bd"', font_size=36, color=GREEN, font="monospace"),
            Text("*", font_size=36, color=RED, weight=BOLD),
            Text("4", font_size=36, color=ORANGE, weight=BOLD),
        ).arrange(RIGHT, buff=0.3)

        labels = VGroup(
            Text("sound", font_size=24, color=GRAY),
            Text("multiply", font_size=24, color=GRAY),
            Text("times", font_size=24, color=GRAY),
        )
        labels[0].next_to(breakdown[0], DOWN, buff=0.4)
        labels[1].next_to(breakdown[1], DOWN, buff=0.4)
        labels[2].next_to(breakdown[2], DOWN, buff=0.4)

        self.play(TransformFromCopy(pattern, breakdown), run_time=1.5)
        self.wait(0.5)
        self.play(FadeIn(labels))
        self.wait(1.5)

        # Show timeline visualization
        self.play(
            FadeOut(breakdown),
            FadeOut(labels),
            pattern.animate.scale(0.7).to_corner(UL),
        )

        # Timeline
        timeline, beat_markers = TimelineHelpers.create_timeline(
            length=10, num_beats=4
        )
        timeline.shift(DOWN * 0.5)

        # Start and end markers
        start_marker = Line(
            UP * 0.3, DOWN * 0.3, color=Colors.SUCCESS, stroke_width=4
        ).move_to(timeline.get_start())
        end_marker = Line(
            UP * 0.3, DOWN * 0.3, color=Colors.ERROR, stroke_width=4
        ).move_to(timeline.get_end())

        start_label = Text("Cycle Start", font_size=20, color=GREEN).next_to(
            start_marker, DOWN, buff=0.3
        )
        end_label = Text("Cycle End", font_size=20, color=RED).next_to(
            end_marker, DOWN, buff=0.3
        )

        self.play(Create(timeline))
        self.play(
            Create(start_marker),
            Create(end_marker),
            Write(start_label),
            Write(end_label),
        )
        self.wait(1)

        # Place 4 events evenly
        events = VGroup()
        event_labels = VGroup()
        for i in range(4):
            x_pos = -5 + (10 / 4) * i + (10 / 8)  # Centered in each quarter
            event = Dot(
                timeline.get_start() + RIGHT * (x_pos + 5),
                radius=0.15,
                color=YELLOW,
            )
            label = Text("BD", font_size=24, color=YELLOW, weight=BOLD)
            label.next_to(event, UP, buff=0.3)
            events.add(event)
            event_labels.add(label)

        self.play(
            LaggedStart(*[GrowFromCenter(e) for e in events], lag_ratio=0.3)
        )
        self.play(
            LaggedStart(*[Write(l) for l in event_labels], lag_ratio=0.3)
        )
        self.wait(1)

        # Animate playback with reference highlight helpers
        playhead = Line(UP * 0.8, DOWN * 0.8, color=ORANGE, stroke_width=6)
        playhead.move_to(timeline.get_start())

        self.play(Create(playhead))

        pattern_events = PatternParser.parse_mini_notation("bd*4")
        cycle_duration = 2.4

        for cycle_idx in range(2):
            highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                events,
                pattern_events,
                total_duration=cycle_duration,
                color=RED,
            )
            self.play(
                AnimationGroup(
                    playhead.animate(rate_func=linear).move_to(timeline.get_end()),
                    *highlight_anims,
                    lag_ratio=0,
                ),
                run_time=cycle_duration,
            )
            if cycle_idx == 0:
                self.play(
                    playhead.animate.move_to(timeline.get_start()),
                    run_time=0.3,
                )

        self.wait(1)

        # Fade out and show comparison
        self.play(
            *[
                FadeOut(mob)
                for mob in [
                    timeline,
                    start_marker,
                    end_marker,
                    start_label,
                    end_label,
                    events,
                    event_labels,
                    playhead,
                ]
            ]
        )

        # Comparison: bd*2 vs bd*4 vs bd*8
        comparison_title = Text(
            "More multiplication = More events", font_size=32, color=GREEN
        )
        comparison_title.shift(UP * 2)
        self.play(Write(comparison_title))

        patterns_group = VGroup()
        for mult, y_pos in [(2, 0.5), (4, -0.5), (8, -1.5)]:
            pattern_text = Text(
                f'"bd*{mult}"', font_size=28, color=YELLOW, font="monospace"
            )
            pattern_text.shift(LEFT * 4 + DOWN * y_pos)

            dots = VGroup(
                *[Dot(radius=0.08, color=BLUE) for _ in range(mult)]
            ).arrange(RIGHT, buff=0.3)
            dots.next_to(pattern_text, RIGHT, buff=0.5)

            patterns_group.add(VGroup(pattern_text, dots))

        for p in patterns_group:
            self.play(
                Write(p[0]),
                LaggedStart(
                    *[GrowFromCenter(d) for d in p[1]], lag_ratio=0.15
                ),
            )

        self.wait(2)


class MiniNotationRests(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("Mini-Notation: Rests (~)", font_size=42, color=BLUE)

        with self.voiceover(
            text="The tilde symbol represents silence, or a rest in the pattern."
        ) as tracker:
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.4))

        # Show snare pattern
        pattern = Text(
            '"~ sn ~ sn"', font_size=48, color=YELLOW, font="monospace"
        )

        with self.voiceover(
            text="This pattern has rests on beats one and three, and snare hits on beats two and four."
        ) as tracker:
            self.play(Write(pattern))
            self.wait(1)
            self.play(pattern.animate.scale(0.8).shift(UP * 1.5))

            # Explanation
            explanation = Text("~ = silence (rest)", font_size=32, color=GREEN)
            explanation.next_to(pattern, DOWN, buff=0.5)
            self.play(Write(explanation))
            self.wait(tracker.duration - 3)

        # Timeline with 4 beats
        timeline = Line(LEFT * 5, RIGHT * 5, color=WHITE, stroke_width=3)
        timeline.shift(DOWN * 1)
        self.play(Create(timeline))

        # Beat markers
        beats = VGroup()
        beat_labels = VGroup()
        for i in range(4):
            x_pos = -5 + 2.5 * (i + 0.5)
            marker = Line(UP * 0.2, DOWN * 0.2, color=GRAY, stroke_width=3)
            marker.move_to(timeline.get_start() + RIGHT * (x_pos + 5))

            label = Text(f"Beat {i+1}", font_size=20, color=GRAY)
            label.next_to(marker, DOWN, buff=0.3)

            beats.add(marker)
            beat_labels.add(label)

        self.play(Create(beats), Write(beat_labels))
        self.wait(1)

        # Show which beats have sound vs silence
        symbols = VGroup()
        for i, symbol_text in enumerate(["~", "sn", "~", "sn"]):
            x_pos = -5 + 2.5 * (i + 0.5)

            if symbol_text == "~":
                # Rest symbol (like musical rest)
                rest = Text("∅", font_size=48, color=RED)
                rest.move_to(
                    timeline.get_start() + RIGHT * (x_pos + 5) + UP * 1
                )
                symbols.add(rest)
            else:
                # Sound symbol
                sound = Dot(radius=0.15, color=GREEN)
                sound.move_to(
                    timeline.get_start() + RIGHT * (x_pos + 5) + UP * 1
                )
                sound_label = Text(
                    "SN", font_size=20, color=GREEN, weight=BOLD
                )
                sound_label.next_to(sound, UP, buff=0.2)
                symbols.add(VGroup(sound, sound_label))

        self.play(LaggedStart(*[FadeIn(s) for s in symbols], lag_ratio=0.4))
        self.wait(2)

        # Animate playback
        playhead = Line(UP * 1.8, DOWN * 0.5, color=ORANGE, stroke_width=6)
        playhead.move_to(timeline.get_start() + UP * 0.65)
        self.play(Create(playhead))

        for i in range(4):
            x_pos = -5 + 2.5 * (i + 0.5)
            target = timeline.get_start() + RIGHT * (x_pos + 5) + UP * 0.65

            if i == 1 or i == 3:  # Snare hits
                self.play(
                    playhead.animate.move_to(target),
                    symbols[i].animate.scale(1.5).set_color(YELLOW),
                    rate_func=linear,
                    run_time=0.5,
                )
                self.play(
                    symbols[i].animate.scale(1 / 1.5).set_color(GREEN),
                    run_time=0.2,
                )
            else:  # Rests
                self.play(
                    playhead.animate.move_to(target),
                    symbols[i].animate.set_opacity(0.3),
                    rate_func=linear,
                    run_time=0.5,
                )
                self.play(symbols[i].animate.set_opacity(1), run_time=0.2)

        self.wait(2)


class MiniNotationBrackets(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("Mini-Notation: Grouping [...]", font_size=42, color=BLUE)

        with self.voiceover(
            text="Square brackets let you group events and divide the cycle into equal parts."
        ) as tracker:
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.4))

        # Pattern
        pattern = Text(
            '"[hh hh hh hh] [~ hh] ~ [hh:1]"',
            font_size=36,
            color=YELLOW,
            font="monospace",
        )

        with self.voiceover(
            text="Each group of brackets takes up an equal portion of the cycle, creating complex rhythmic patterns."
        ) as tracker:
            self.play(Write(pattern))
            self.wait(1)
            self.play(pattern.animate.scale(0.7).to_corner(UL))

            # Show cycle division
            explanation = Text(
                "Brackets divide the cycle into equal parts",
                font_size=28,
                color=GREEN,
            ).shift(UP * 2)
            self.play(Write(explanation))
            self.wait(tracker.duration - 3)

        # Visual cycle representation
        cycle_bar = Rectangle(
            width=10, height=0.8, color=WHITE, stroke_width=3
        )
        cycle_bar.shift(DOWN * 0.5)

        start_label = Text("Start", font_size=20, color=GREEN).next_to(
            cycle_bar.get_left(), DOWN, buff=0.3
        )
        end_label = Text("End", font_size=20, color=RED).next_to(
            cycle_bar.get_right(), DOWN, buff=0.3
        )

        self.play(Create(cycle_bar), Write(start_label), Write(end_label))
        self.wait(1)

        # Divide into 4 quarters
        dividers = VGroup()
        for i in range(1, 4):
            x = -5 + (10 * i / 4)
            divider = Line(UP * 0.8, DOWN * 0.8, color=YELLOW, stroke_width=3)
            divider.move_to(cycle_bar.get_left() + RIGHT * (5 + x))
            dividers.add(divider)

        self.play(Create(dividers))

        quarter_labels = VGroup()
        for i in range(4):
            x = -5 + (10 * (i + 0.5) / 4)
            label = Text(f"Q{i+1}", font_size=24, color=YELLOW)
            label.move_to(cycle_bar.get_left() + RIGHT * (5 + x) + UP * 1.2)
            quarter_labels.add(label)

        self.play(Write(quarter_labels))
        self.wait(1)

        # Show what goes in each quarter
        group_labels = VGroup(
            Text("[hh hh hh hh]", font_size=20, color=BLUE, font="monospace"),
            Text("[~ hh]", font_size=20, color=BLUE, font="monospace"),
            Text("~", font_size=20, color=BLUE, font="monospace"),
            Text("[hh:1]", font_size=20, color=BLUE, font="monospace"),
        )

        for i, label in enumerate(group_labels):
            x = -5 + (10 * (i + 0.5) / 4)
            label.move_to(cycle_bar.get_left() + RIGHT * (5 + x) + DOWN * 1.2)

        self.play(
            LaggedStart(*[Write(l) for l in group_labels], lag_ratio=0.3)
        )
        self.wait(1.5)

        # Zoom into first quarter to show subdivision
        self.play(
            *[
                FadeOut(mob)
                for mob in [
                    cycle_bar,
                    dividers,
                    quarter_labels,
                    group_labels[1:],
                    start_label,
                    end_label,
                    explanation,
                ]
            ]
        )

        zoom_title = Text("Inside [hh hh hh hh]:", font_size=32, color=ORANGE)
        zoom_title.shift(UP * 2)
        self.play(Write(zoom_title))

        # Show first quarter subdivided
        quarter_bar = Rectangle(
            width=10, height=0.8, color=BLUE, stroke_width=4
        )
        q_label = Text("Quarter 1", font_size=24, color=BLUE).next_to(
            quarter_bar, DOWN, buff=0.8
        )

        self.play(Create(quarter_bar), Write(q_label))

        # Subdivide into 4
        sub_dividers = VGroup()
        for i in range(1, 4):
            x = -5 + (10 * i / 4)
            divider = Line(UP * 0.8, DOWN * 0.8, color=GREEN, stroke_width=2)
            divider.move_to(quarter_bar.get_left() + RIGHT * (5 + x))
            sub_dividers.add(divider)

        self.play(Create(sub_dividers))

        # Place 4 hi-hats
        hats = VGroup()
        for i in range(4):
            x = -5 + (10 * (i + 0.5) / 4)
            hat = Dot(radius=0.12, color=GREEN)
            hat.move_to(quarter_bar.get_left() + RIGHT * (5 + x) + UP * 1.2)
            hat_label = Text("hh", font_size=18, color=GREEN, font="monospace")
            hat_label.next_to(hat, UP, buff=0.15)
            hats.add(VGroup(hat, hat_label))

        self.play(LaggedStart(*[FadeIn(h) for h in hats], lag_ratio=0.2))
        self.wait(2)
