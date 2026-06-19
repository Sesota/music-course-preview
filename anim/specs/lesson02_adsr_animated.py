"""Animated ADSR envelope visualizations - 3b1b style with playhead and volume bars.

Key techniques:
- Animated playhead tracing the envelope curve
- Volume bar that rises/falls in sync with ADSR stages
- Side-by-side comparison of percussive vs pad envelopes
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from manim import *
import numpy as np


class ADSRPlayheadScene(Scene):
    """Animated ADSR with a playhead dot tracing the envelope."""

    def construct(self):
        title = Text("ADSR: The Shape of Volume", font_size=42, color="#FFD93D")
        title.to_edge(UP, buff=0.4)
        self.play(Write(title))

        # ADSR parameters (normalized to total_time=1)
        attack = 0.1
        decay = 0.15
        sustain_level = 0.6
        sustain_time = 0.45  # Time at sustain level
        release = 0.3

        # Create axes
        axes = Axes(
            x_range=[0, 1.1, 0.2],
            y_range=[0, 1.2, 0.2],
            x_length=10,
            y_length=4,
            tips=False,
            axis_config={"include_numbers": False},
        ).shift(DOWN * 0.3)

        # Labels
        x_label = Text("Time →", font_size=24, color=GRAY)
        x_label.next_to(axes, DOWN, buff=0.3)
        y_label = Text("Volume", font_size=24, color=GRAY)
        y_label.next_to(axes, LEFT, buff=0.3).rotate(PI / 2)

        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label))

        # ADSR envelope function
        def adsr_envelope(t):
            if t < attack:
                # Attack: 0 → 1
                return t / attack
            elif t < attack + decay:
                # Decay: 1 → sustain_level
                progress = (t - attack) / decay
                return 1 - progress * (1 - sustain_level)
            elif t < attack + decay + sustain_time:
                # Sustain: hold at sustain_level
                return sustain_level
            elif t < attack + decay + sustain_time + release:
                # Release: sustain_level → 0
                progress = (t - attack - decay - sustain_time) / release
                return sustain_level * (1 - progress)
            else:
                return 0

        # Draw the envelope curve
        envelope_curve = axes.plot(
            adsr_envelope,
            x_range=[0, 1],
            color="#FFD93D",
            stroke_width=4,
        )

        self.play(Create(envelope_curve), run_time=2)

        # Add stage labels
        stage_labels = VGroup()
        stages = [
            ("A", attack / 2, "#FF6B6B"),
            ("D", attack + decay / 2, "#4ECDC4"),
            ("S", attack + decay + sustain_time / 2, "#58C4DD"),
            ("R", attack + decay + sustain_time + release / 2, "#96CEB4"),
        ]

        for label, x_pos, color in stages:
            text = Text(label, font_size=36, color=color, weight=BOLD)
            text.move_to(axes.c2p(x_pos, -0.2))
            stage_labels.add(text)

        self.play(LaggedStartMap(FadeIn, stage_labels, lag_ratio=0.2))
        self.wait(0.5)

        # Create playhead dot
        playhead = Dot(color=WHITE, radius=0.15)
        playhead.move_to(axes.c2p(0, 0))

        # Create volume bar on the right
        bar_height = 3.5
        bar_rect = Rectangle(
            width=0.5,
            height=bar_height,
            stroke_color=WHITE,
            stroke_width=2,
            fill_opacity=0,
        ).to_edge(RIGHT, buff=1)

        bar_fill = Rectangle(
            width=0.5,
            height=0,
            stroke_width=0,
            fill_color="#FFD93D",
            fill_opacity=0.8,
        )
        bar_fill.align_to(bar_rect, DOWN)

        bar_label = Text("Volume", font_size=20, color=GRAY)
        bar_label.next_to(bar_rect, UP, buff=0.2)

        self.play(FadeIn(bar_rect), FadeIn(bar_label), FadeIn(playhead))

        # Time tracker
        time_tracker = ValueTracker(0)

        # Update playhead position
        def update_playhead(p):
            t = time_tracker.get_value()
            y = adsr_envelope(t)
            p.move_to(axes.c2p(t, y))

        playhead.add_updater(update_playhead)

        # Update volume bar
        def update_bar(b):
            t = time_tracker.get_value()
            y = adsr_envelope(t)
            b.become(
                Rectangle(
                    width=0.5,
                    height=y * bar_height,
                    stroke_width=0,
                    fill_color="#FFD93D",
                    fill_opacity=0.8,
                )
            )
            b.align_to(bar_rect, DOWN)
            b.align_to(bar_rect, LEFT)

        bar_fill.add_updater(update_bar)
        self.add(bar_fill)

        # Animate the playhead tracing the curve
        # Attack phase
        attack_label = Text("Attack: Volume rises", font_size=24, color="#FF6B6B")
        attack_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(attack_label))
        self.play(time_tracker.animate.set_value(attack), run_time=1.5, rate_func=linear)

        # Decay phase
        self.play(FadeOut(attack_label))
        decay_label = Text("Decay: Initial drop", font_size=24, color="#4ECDC4")
        decay_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(decay_label))
        self.play(
            time_tracker.animate.set_value(attack + decay), run_time=1.5, rate_func=linear
        )

        # Sustain phase
        self.play(FadeOut(decay_label))
        sustain_label = Text("Sustain: Hold level", font_size=24, color="#58C4DD")
        sustain_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(sustain_label))
        self.play(
            time_tracker.animate.set_value(attack + decay + sustain_time),
            run_time=2,
            rate_func=linear,
        )

        # Release phase
        self.play(FadeOut(sustain_label))
        release_label = Text("Release: Fade to silence", font_size=24, color="#96CEB4")
        release_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(release_label))
        self.play(
            time_tracker.animate.set_value(attack + decay + sustain_time + release),
            run_time=1.5,
            rate_func=linear,
        )

        self.wait(1)
        self.play(FadeOut(release_label))

        # Remove updaters for cleanup
        playhead.remove_updater(update_playhead)
        bar_fill.remove_updater(update_bar)

        self.wait(1)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


class ADSRComparisonScene(Scene):
    """Side-by-side comparison of percussive vs pad ADSR envelopes."""

    def construct(self):
        title = Text("Percussive vs Pad", font_size=42, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Create two sets of axes
        axes_perc = Axes(
            x_range=[0, 1, 0.25],
            y_range=[0, 1.1, 0.25],
            x_length=5,
            y_length=3,
            tips=False,
        ).shift(LEFT * 3 + DOWN * 0.5)

        axes_pad = Axes(
            x_range=[0, 1, 0.25],
            y_range=[0, 1.1, 0.25],
            x_length=5,
            y_length=3,
            tips=False,
        ).shift(RIGHT * 3 + DOWN * 0.5)

        # Labels
        perc_label = Text("Percussive", font_size=28, color="#FF6B6B")
        perc_label.next_to(axes_perc, UP, buff=0.2)

        pad_label = Text("Pad / Strings", font_size=28, color="#4ECDC4")
        pad_label.next_to(axes_pad, UP, buff=0.2)

        self.play(
            Create(axes_perc),
            Create(axes_pad),
            FadeIn(perc_label),
            FadeIn(pad_label),
        )

        # ADSR parameters
        # Percussive: fast attack, quick decay, low sustain, short release
        perc_a, perc_d, perc_s, perc_st, perc_r = 0.02, 0.2, 0.15, 0.3, 0.48

        # Pad: slow attack, short decay, high sustain, long release
        pad_a, pad_d, pad_s, pad_st, pad_r = 0.3, 0.1, 0.7, 0.2, 0.4

        def make_adsr_func(a, d, s, st, r):
            def adsr(t):
                if t < a:
                    return t / a if a > 0 else 1
                elif t < a + d:
                    progress = (t - a) / d if d > 0 else 1
                    return 1 - progress * (1 - s)
                elif t < a + d + st:
                    return s
                elif t < a + d + st + r:
                    progress = (t - a - d - st) / r if r > 0 else 1
                    return s * (1 - progress)
                else:
                    return 0
            return adsr

        perc_func = make_adsr_func(perc_a, perc_d, perc_s, perc_st, perc_r)
        pad_func = make_adsr_func(pad_a, pad_d, pad_s, pad_st, pad_r)

        # Draw curves
        perc_curve = axes_perc.plot(perc_func, x_range=[0, 1], color="#FF6B6B", stroke_width=4)
        pad_curve = axes_pad.plot(pad_func, x_range=[0, 1], color="#4ECDC4", stroke_width=4)

        self.play(Create(perc_curve), Create(pad_curve), run_time=2)

        # Add playheads
        perc_dot = Dot(color=WHITE, radius=0.12)
        pad_dot = Dot(color=WHITE, radius=0.12)

        perc_dot.move_to(axes_perc.c2p(0, 0))
        pad_dot.move_to(axes_pad.c2p(0, 0))

        # Volume bars
        bar_height = 2.5
        perc_bar_bg = Rectangle(
            width=0.4, height=bar_height, stroke_color=WHITE, stroke_width=1, fill_opacity=0
        ).next_to(axes_perc, DOWN, buff=0.5)

        pad_bar_bg = Rectangle(
            width=0.4, height=bar_height, stroke_color=WHITE, stroke_width=1, fill_opacity=0
        ).next_to(axes_pad, DOWN, buff=0.5)

        perc_bar_fill = Rectangle(
            width=0.4, height=0, fill_color="#FF6B6B", fill_opacity=0.8, stroke_width=0
        )
        perc_bar_fill.align_to(perc_bar_bg, DOWN).align_to(perc_bar_bg, LEFT)

        pad_bar_fill = Rectangle(
            width=0.4, height=0, fill_color="#4ECDC4", fill_opacity=0.8, stroke_width=0
        )
        pad_bar_fill.align_to(pad_bar_bg, DOWN).align_to(pad_bar_bg, LEFT)

        self.play(FadeIn(perc_bar_bg), FadeIn(pad_bar_bg), FadeIn(perc_dot), FadeIn(pad_dot))

        # Time tracker
        time_tracker = ValueTracker(0)

        def update_perc_dot(d):
            t = time_tracker.get_value()
            d.move_to(axes_perc.c2p(t, perc_func(t)))

        def update_pad_dot(d):
            t = time_tracker.get_value()
            d.move_to(axes_pad.c2p(t, pad_func(t)))

        def update_perc_bar(b):
            t = time_tracker.get_value()
            h = perc_func(t) * bar_height
            b.become(
                Rectangle(width=0.4, height=max(h, 0.01), fill_color="#FF6B6B", fill_opacity=0.8, stroke_width=0)
            )
            b.align_to(perc_bar_bg, DOWN).align_to(perc_bar_bg, LEFT)

        def update_pad_bar(b):
            t = time_tracker.get_value()
            h = pad_func(t) * bar_height
            b.become(
                Rectangle(width=0.4, height=max(h, 0.01), fill_color="#4ECDC4", fill_opacity=0.8, stroke_width=0)
            )
            b.align_to(pad_bar_bg, DOWN).align_to(pad_bar_bg, LEFT)

        perc_dot.add_updater(update_perc_dot)
        pad_dot.add_updater(update_pad_dot)
        perc_bar_fill.add_updater(update_perc_bar)
        pad_bar_fill.add_updater(update_pad_bar)

        self.add(perc_bar_fill, pad_bar_fill)

        # Animate both together
        note_label = Text("Watch the different shapes!", font_size=24, color=YELLOW)
        note_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(note_label))

        self.play(time_tracker.animate.set_value(1), run_time=5, rate_func=linear)

        # Remove updaters
        perc_dot.remove_updater(update_perc_dot)
        pad_dot.remove_updater(update_pad_dot)
        perc_bar_fill.remove_updater(update_perc_bar)
        pad_bar_fill.remove_updater(update_pad_bar)

        self.wait(1)

        # Summary
        self.play(FadeOut(note_label))

        summary = VGroup(
            Text("Percussive: Fast attack → quick punch", font_size=22, color="#FF6B6B"),
            Text("Pad: Slow attack → gentle swell", font_size=22, color="#4ECDC4"),
        ).arrange(DOWN, buff=0.2)
        summary.to_edge(DOWN, buff=0.3)

        self.play(FadeIn(summary))
        self.wait(2)

        self.play(*[FadeOut(mob) for mob in self.mobjects])


class ADSRWaterGlassScene(Scene):
    """Visual metaphor: ADSR as filling/emptying a glass of water."""

    def construct(self):
        title = Text("ADSR: Like Filling a Glass", font_size=38, color="#58C4DD")
        title.to_edge(UP, buff=0.4)
        self.play(Write(title))

        # Create a glass shape
        glass_width = 2
        glass_height = 4
        glass_outline = VGroup(
            Line(LEFT * glass_width / 2, LEFT * glass_width / 2 + DOWN * glass_height),
            Line(RIGHT * glass_width / 2, RIGHT * glass_width / 2 + DOWN * glass_height),
            Line(
                LEFT * glass_width / 2 + DOWN * glass_height,
                RIGHT * glass_width / 2 + DOWN * glass_height,
            ),
        )
        glass_outline.set_stroke(WHITE, 3)
        glass_outline.shift(DOWN * 0.5)

        self.play(Create(glass_outline))

        # Water fill tracker
        fill_level = ValueTracker(0)

        # Water rectangle
        water = always_redraw(
            lambda: Rectangle(
                width=glass_width - 0.1,
                height=fill_level.get_value() * glass_height,
                fill_color="#58C4DD",
                fill_opacity=0.7,
                stroke_width=0,
            ).align_to(glass_outline[2], DOWN).shift(UP * 0.05)
        )

        self.add(water)

        # Stage labels on the right
        stage_y_positions = [-0.5, -1.5, -2.5, -3.5]
        stages = [
            ("A - Fill up fast", "#FF6B6B"),
            ("D - Settle down", "#4ECDC4"),
            ("S - Hold level", "#58C4DD"),
            ("R - Drain away", "#96CEB4"),
        ]

        stage_texts = VGroup()
        for (text, color), y in zip(stages, stage_y_positions):
            t = Text(text, font_size=24, color=color)
            t.to_edge(RIGHT, buff=0.5)
            t.set_y(y)
            stage_texts.add(t)

        # Arrow pointing to current stage
        arrow = Arrow(LEFT, ORIGIN, color=YELLOW, stroke_width=4)
        arrow.next_to(stage_texts[0], LEFT, buff=0.1)

        self.play(FadeIn(stage_texts[0]), FadeIn(arrow))

        # Attack: Fill up
        self.play(fill_level.animate.set_value(1), run_time=1.5, rate_func=rush_into)
        self.wait(0.3)

        # Decay: Settle
        self.play(
            arrow.animate.next_to(stage_texts[1], LEFT, buff=0.1),
            FadeIn(stage_texts[1]),
        )
        self.play(fill_level.animate.set_value(0.6), run_time=1, rate_func=smooth)
        self.wait(0.3)

        # Sustain: Hold
        self.play(
            arrow.animate.next_to(stage_texts[2], LEFT, buff=0.1),
            FadeIn(stage_texts[2]),
        )
        self.wait(2)

        # Release: Drain
        self.play(
            arrow.animate.next_to(stage_texts[3], LEFT, buff=0.1),
            FadeIn(stage_texts[3]),
        )
        self.play(fill_level.animate.set_value(0), run_time=2, rate_func=smooth)
        self.wait(1)

        # Summary
        summary = Text(
            "This is how volume changes over time!",
            font_size=28,
            color=YELLOW,
        )
        summary.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(summary))
        self.wait(2)

        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    pass
