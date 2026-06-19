"""
Appendix Animation: Pure vs. Equal Temperament — The Beating Demo
Visualizes why a "perfectly tuned" piano is actually slightly out of tune.
Key concepts: pure intervals, equal temperament, acoustic beating
Duration: ~50 seconds
"""

from manim import *
import numpy as np

from anim.tuning_helpers import (
    PURE_COLOR,
    ET_COLOR,
    BEATING_COLOR,
    MISMATCH_COLOR,
    TuningMath,
    WaveformHelpers,
    TuningLabels,
)
from reference_scene_utils import (
    show_debug_overlay,
    update_debug_overlay,
    hide_debug_overlay,
)

# Visual frequencies (cycles per x-unit on axes, NOT real Hz)
VIS_BASE = 4.0       # base note visual frequency
VIS_PURE = 6.0       # pure fifth: exactly 3/2 × base
VIS_ET = 5.9         # ET fifth: slightly flat — creates visible beating
VIS_BEAT_DELTA = VIS_PURE - VIS_ET  # 0.1 → slow visible beating


class PureVsTempered(Scene):
    """
    Demonstrates the acoustic difference between a pure perfect fifth
    and an equal-tempered fifth through waveform interference.

    Section 1 (0-8s):  Title + question
    Section 2 (8-22s): Pure fifth — stable combined waveform
    Section 3 (22-38s): ET fifth — visible beating in combined waveform
    Section 4 (38-50s): Side-by-side comparison with labels

    Expected duration: ~50 seconds
    """

    def construct(self):
        # ── Section 1: Title ──────────────────────────────────
        debug = show_debug_overlay(self, "1. TITLE", "Intro")

        title = Text(
            "When a Piano's In Tune...\nIt's Actually Out of Tune",
            font_size=40,
            color=BLUE,
            line_spacing=1.4,
        )
        subtitle = Text(
            "Pure intervals vs. Equal Temperament",
            font_size=26,
            color=GRAY_B,
        )
        subtitle.next_to(title, DOWN, buff=0.4)

        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(subtitle, shift=UP * 0.2), run_time=0.8)
        self.wait(2)
        self.play(FadeOut(title), FadeOut(subtitle))
        self.wait(0.5)

        # ── Section 2: Build up two notes, then combine ───────
        debug = update_debug_overlay(self, debug, "2. PURE FIFTH", "Note 1")

        # --- Step A: Show the first note alone ---
        note1_label = Text("Step 1: One note", font_size=34, color=WHITE)
        note1_label.to_edge(UP, buff=0.3)
        self.play(Write(note1_label), run_time=0.6)

        axes_single = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-1.2, 1.2, 0.5),
            x_length=10, y_length=2.5,
        )

        wave1 = axes_single.plot(
            WaveformHelpers.sine_wave_func(VIS_BASE, 0.9),
            color=WHITE, stroke_width=2.5,
        )
        freq1_label = Text("440 Hz  (A₄)", font_size=24, color=WHITE)
        freq1_label.next_to(axes_single, LEFT, buff=0.3)

        self.play(Create(axes_single), run_time=0.6)
        self.play(Create(wave1), FadeIn(freq1_label), run_time=1.2)
        self.wait(1.5)

        # --- Step B: Add the second note (pure fifth) ---
        debug = update_debug_overlay(self, debug, "2. PURE FIFTH", "Note 2", "440+660 Hz")

        self.play(
            FadeOut(note1_label),
            run_time=0.4,
        )
        note2_label = Text("Step 2: Add a pure fifth above", font_size=34, color=PURE_COLOR)
        note2_label.to_edge(UP, buff=0.3)
        self.play(Write(note2_label), run_time=0.6)

        # Move first wave up to make room
        axes_top = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-1.2, 1.2, 0.5),
            x_length=10, y_length=1.4,
        ).shift(UP * 1.5)

        wave1_small = axes_top.plot(
            WaveformHelpers.sine_wave_func(VIS_BASE, 0.8),
            color=WHITE, stroke_width=2,
        )
        freq1_small = Text("440 Hz", font_size=20, color=WHITE)
        freq1_small.next_to(axes_top, LEFT, buff=0.2)

        # Second wave below
        axes_mid = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-1.2, 1.2, 0.5),
            x_length=10, y_length=1.4,
        ).shift(DOWN * 0.3)

        wave2 = axes_mid.plot(
            WaveformHelpers.sine_wave_func(VIS_PURE, 0.8),
            color=PURE_COLOR, stroke_width=2,
        )
        freq2_label = Text("660 Hz", font_size=20, color=PURE_COLOR)
        freq2_label.next_to(axes_mid, LEFT, buff=0.2)

        ratio_tex = MathTex(r"660 \div 440 = \frac{3}{2}", font_size=28, color=PURE_COLOR)
        ratio_tex.next_to(axes_mid, RIGHT, buff=0.3)

        # Transition: replace single view with two-wave view
        self.play(
            ReplacementTransform(axes_single, axes_top),
            ReplacementTransform(wave1, wave1_small),
            ReplacementTransform(freq1_label, freq1_small),
            run_time=0.8,
        )
        self.play(
            Create(axes_mid), Create(wave2),
            FadeIn(freq2_label), Write(ratio_tex),
            run_time=1.2,
        )
        self.wait(1.5)

        # --- Step C: Combine them — stable result ---
        debug = update_debug_overlay(self, debug, "2. PURE FIFTH", "Combined")

        self.play(FadeOut(note2_label), run_time=0.3)
        combine_label = Text(
            "Step 3: Play them together", font_size=34, color=PURE_COLOR,
        )
        combine_label.to_edge(UP, buff=0.3)
        self.play(Write(combine_label), run_time=0.6)

        # Combined waveform at the bottom
        axes_bot = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-2.2, 2.2, 1),
            x_length=10, y_length=1.8,
        ).shift(DOWN * 2.3)

        combined_pure = axes_bot.plot(
            WaveformHelpers.interference_func(VIS_BASE, VIS_PURE, 0.8),
            color=PURE_COLOR, stroke_width=2.5,
        )
        combined_label_text = Text("Combined", font_size=20, color=PURE_COLOR)
        combined_label_text.next_to(axes_bot, LEFT, buff=0.2)

        self.play(Create(axes_bot), run_time=0.5)
        self.play(Create(combined_pure), FadeIn(combined_label_text), run_time=1.5)

        stable_label = Text("✓ Perfectly stable — no wobble", font_size=26, color=PURE_COLOR)
        stable_label.next_to(axes_bot, DOWN, buff=0.25)
        self.play(FadeIn(stable_label), run_time=0.5)
        self.wait(2.5)

        # Clean up section 2
        section2_all = VGroup(
            axes_top, axes_mid, axes_bot,
            wave1_small, wave2, combined_pure,
            freq1_small, freq2_label, combined_label_text,
            ratio_tex, stable_label, combine_label,
        )
        self.play(FadeOut(section2_all), run_time=0.8)
        self.wait(0.3)

        # ── Section 3: Same thing, but with Equal Temperament ─
        debug = update_debug_overlay(
            self, debug, "3. ET FIFTH", "Setup", "440+659.3 Hz",
        )

        # Now show the ET version — same visual structure, different frequency
        et_intro = Text(
            "Now with Equal Temperament...", font_size=34, color=ET_COLOR,
        )
        et_intro.to_edge(UP, buff=0.3)
        self.play(Write(et_intro), run_time=0.6)

        # Two individual waves
        axes_et_top = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-1.2, 1.2, 0.5),
            x_length=10, y_length=1.2,
        ).shift(UP * 1.5)

        axes_et_mid = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-1.2, 1.2, 0.5),
            x_length=10, y_length=1.2,
        ).shift(DOWN * 0.1)

        wave_et1 = axes_et_top.plot(
            WaveformHelpers.sine_wave_func(VIS_BASE, 0.8),
            color=WHITE, stroke_width=2,
        )
        wave_et2 = axes_et_mid.plot(
            WaveformHelpers.sine_wave_func(VIS_ET, 0.8),
            color=ET_COLOR, stroke_width=2,
        )

        et_freq1 = Text("440 Hz", font_size=20, color=WHITE)
        et_freq1.next_to(axes_et_top, LEFT, buff=0.2)
        et_freq2 = Text("659.3 Hz", font_size=20, color=ET_COLOR)
        et_freq2.next_to(axes_et_mid, LEFT, buff=0.2)

        ratio_tex2 = MathTex(r"2^{7/12} \approx 1.4983", font_size=26, color=ET_COLOR)
        ratio_tex2.next_to(axes_et_mid, RIGHT, buff=0.3)

        not_quite = Text("(not exactly 3/2)", font_size=20, color=MISMATCH_COLOR)
        not_quite.next_to(ratio_tex2, DOWN, buff=0.1)

        self.play(
            Create(axes_et_top), Create(axes_et_mid),
            Create(wave_et1), Create(wave_et2),
            FadeIn(et_freq1), FadeIn(et_freq2),
            run_time=1,
        )
        self.play(Write(ratio_tex2), FadeIn(not_quite), run_time=0.8)
        self.wait(1)

        # Combined — now with beating!
        debug = update_debug_overlay(self, debug, "3. ET FIFTH", "Beating")

        self.play(FadeOut(et_intro), run_time=0.3)
        et_combine = Text("Play them together...", font_size=34, color=ET_COLOR)
        et_combine.to_edge(UP, buff=0.3)
        self.play(Write(et_combine), run_time=0.5)

        axes_et_bot = WaveformHelpers.create_wave_axes(
            x_range=(0, 4, 1), y_range=(-2.2, 2.2, 1),
            x_length=10, y_length=1.8,
        ).shift(DOWN * 2.1)

        combined_et = axes_et_bot.plot(
            WaveformHelpers.interference_func(VIS_BASE, VIS_ET, 0.8),
            color=ET_COLOR, stroke_width=2.5,
        )
        et_combined_label = Text("Combined", font_size=20, color=ET_COLOR)
        et_combined_label.next_to(axes_et_bot, LEFT, buff=0.2)

        self.play(Create(axes_et_bot), run_time=0.5)
        self.play(Create(combined_et), FadeIn(et_combined_label), run_time=1.5)

        # Show the beating envelope
        envelope_pos = axes_et_bot.plot(
            WaveformHelpers.envelope_func(VIS_BASE, VIS_ET, 0.8),
            color=BEATING_COLOR, stroke_width=2,
        )
        envelope_neg = axes_et_bot.plot(
            lambda x: -WaveformHelpers.envelope_func(VIS_BASE, VIS_ET, 0.8)(x),
            color=BEATING_COLOR, stroke_width=2,
        )

        self.play(Create(envelope_pos), Create(envelope_neg), run_time=1)

        beating_label = Text(
            "↕ Wobble! The volume pulses in and out", font_size=24, color=BEATING_COLOR,
        )
        beating_label.next_to(axes_et_bot, DOWN, buff=0.2)
        self.play(FadeIn(beating_label), run_time=0.5)
        self.wait(3)

        # Clean up section 3
        section3_all = VGroup(
            axes_et_top, axes_et_mid, axes_et_bot,
            wave_et1, wave_et2, combined_et,
            envelope_pos, envelope_neg,
            et_freq1, et_freq2, et_combined_label,
            ratio_tex2, not_quite,
            beating_label, et_combine,
        )
        self.play(FadeOut(section3_all), run_time=0.8)
        self.wait(0.3)

        # ── Section 4: Comparison ─────────────────────────────
        debug = update_debug_overlay(self, debug, "4. COMPARISON", "Side by side")

        title_compare = Text("The Compromise", font_size=40, color=BLUE)
        title_compare.to_edge(UP, buff=0.3)
        self.play(Write(title_compare), run_time=0.8)

        # Left: Pure
        left_label = Text("Pure Fifth", font_size=30, color=PURE_COLOR)
        left_label.move_to(UP * 1.8 + LEFT * 3.2)

        pure_freq_text = MathTex(r"660.000 \text{ Hz}", font_size=28, color=PURE_COLOR)
        pure_freq_text.next_to(left_label, DOWN, buff=0.3)

        pure_ratio = MathTex(r"\frac{3}{2} = 1.5000", font_size=28, color=PURE_COLOR)
        pure_ratio.next_to(pure_freq_text, DOWN, buff=0.2)

        pure_verdict = Text("✓ Perfect harmony", font_size=24, color=PURE_COLOR)
        pure_verdict.next_to(pure_ratio, DOWN, buff=0.3)

        pure_problem = Text("✗ Can't play in all keys", font_size=24, color=MISMATCH_COLOR)
        pure_problem.next_to(pure_verdict, DOWN, buff=0.15)

        # Right: ET
        right_label = Text("Equal Tempered Fifth", font_size=30, color=ET_COLOR)
        right_label.move_to(UP * 1.8 + RIGHT * 3.2)

        et_freq_text = MathTex(r"659.255 \text{ Hz}", font_size=28, color=ET_COLOR)
        et_freq_text.next_to(right_label, DOWN, buff=0.3)

        et_ratio = MathTex(r"2^{7/12} \approx 1.4983", font_size=28, color=ET_COLOR)
        et_ratio.next_to(et_freq_text, DOWN, buff=0.2)

        et_verdict = Text("~ Almost perfect (−2 cents)", font_size=24, color=ET_COLOR)
        et_verdict.next_to(et_ratio, DOWN, buff=0.3)

        et_benefit = Text("✓ Works in every key!", font_size=24, color=GREEN)
        et_benefit.next_to(et_verdict, DOWN, buff=0.15)

        # Divider
        divider = Line(UP * 2.5, DOWN * 2, color=GRAY, stroke_width=2)

        self.play(
            Create(divider),
            Write(left_label), Write(right_label),
            run_time=0.8,
        )
        self.play(
            Write(pure_freq_text), Write(et_freq_text),
            run_time=0.8,
        )
        self.play(
            Write(pure_ratio), Write(et_ratio),
            run_time=0.8,
        )
        self.play(
            FadeIn(pure_verdict), FadeIn(et_verdict),
            run_time=0.8,
        )
        self.play(
            FadeIn(pure_problem), FadeIn(et_benefit),
            run_time=0.8,
        )

        # Bottom insight
        insight = Text(
            "Equal temperament spreads the error across all 12 notes",
            font_size=26,
            color=YELLOW,
        )
        insight.to_edge(DOWN, buff=0.5)
        self.play(Write(insight), run_time=1)
        self.wait(3)

        # Fade out
        hide_debug_overlay(self, debug)
        self.play(*[FadeOut(mob) for mob in self.mobjects], run_time=1)
        self.wait(0.5)
