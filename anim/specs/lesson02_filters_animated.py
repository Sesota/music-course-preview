"""Animated filter visualizations - 3b1b style with animated spectrum bars.

Key techniques:
- Animated frequency bar graph showing cutoff effect
- Resonance peak growing/shrinking
- Sweeping cutoff visualization
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from manim import *
import numpy as np


class FilterSpectrumBarsScene(Scene):
    """Animated bar graph showing frequencies being filtered."""

    def construct(self):
        title = Text("Low-Pass Filter: Cutting Frequencies", font_size=38, color="#4ECDC4")
        title.to_edge(UP, buff=0.4)
        self.play(Write(title))

        # Create frequency labels
        n_bars = 12
        freq_labels = ["100", "200", "400", "600", "800", "1k", "2k", "3k", "4k", "6k", "8k", "10k"]
        freqs = [100, 200, 400, 600, 800, 1000, 2000, 3000, 4000, 6000, 8000, 10000]

        # Create bars
        bar_width = 0.6
        bar_spacing = 0.9
        max_bar_height = 4

        bars = VGroup()
        bar_labels = VGroup()

        for i, (freq, label) in enumerate(zip(freqs, freq_labels)):
            x_pos = (i - n_bars / 2 + 0.5) * bar_spacing

            # Initial height based on typical sawtooth spectrum (1/n harmonics)
            initial_height = max_bar_height / (i + 1) * 2.5

            bar = Rectangle(
                width=bar_width,
                height=initial_height,
                fill_color=YELLOW,
                fill_opacity=0.8,
                stroke_width=1,
                stroke_color=WHITE,
            )
            bar.move_to(ORIGIN + RIGHT * x_pos + DOWN * 0.5)
            bar.align_to(DOWN * 2.5, DOWN)
            bar.freq = freq
            bar.full_height = initial_height
            bars.add(bar)

            # Frequency label
            text = Text(label, font_size=16, color=GRAY)
            text.next_to(bar, DOWN, buff=0.1)
            bar_labels.add(text)

        self.play(
            LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.1),
            run_time=2,
        )
        self.play(LaggedStartMap(FadeIn, bar_labels, lag_ratio=0.05))

        # Add axis labels
        low_label = Text("Low frequencies", font_size=20, color="#4ECDC4")
        low_label.to_edge(LEFT, buff=0.5).shift(DOWN * 2)
        high_label = Text("High frequencies", font_size=20, color="#FF6B6B")
        high_label.to_edge(RIGHT, buff=0.5).shift(DOWN * 2)

        self.play(FadeIn(low_label), FadeIn(high_label))

        # Cutoff frequency tracker
        cutoff = ValueTracker(10000)

        # Cutoff line
        cutoff_line = always_redraw(
            lambda: DashedLine(
                UP * 3 + RIGHT * self.freq_to_x(cutoff.get_value(), freqs, bar_spacing, n_bars),
                DOWN * 2.5 + RIGHT * self.freq_to_x(cutoff.get_value(), freqs, bar_spacing, n_bars),
                color=RED,
                stroke_width=3,
            )
        )

        cutoff_label = always_redraw(
            lambda: Text(
                f"Cutoff: {int(cutoff.get_value())} Hz",
                font_size=24,
                color=RED,
            ).next_to(cutoff_line, UP, buff=0.1)
        )

        self.play(Create(cutoff_line), FadeIn(cutoff_label))
        self.wait(0.5)

        # Update bar heights based on cutoff
        def update_bars():
            c = cutoff.get_value()
            for bar in bars:
                if bar.freq <= c:
                    # Pass through (full height)
                    target_height = bar.full_height
                    bar.set_fill(color="#4ECDC4")
                else:
                    # Attenuated (reduced height based on how far above cutoff)
                    # Simple roll-off model
                    attenuation = (c / bar.freq) ** 2  # 12dB/octave roll-off
                    target_height = bar.full_height * attenuation
                    bar.set_fill(color=interpolate_color(RED, GRAY, 0.5))

                bar.stretch_to_fit_height(max(target_height, 0.05))
                bar.align_to(DOWN * 2.5, DOWN)

        bars.add_updater(lambda m: update_bars())

        # Sweep cutoff down
        self.play(cutoff.animate.set_value(4000), run_time=2, rate_func=smooth)
        self.wait(0.5)

        self.play(cutoff.animate.set_value(1000), run_time=2, rate_func=smooth)
        self.wait(0.5)

        self.play(cutoff.animate.set_value(400), run_time=2, rate_func=smooth)
        self.wait(0.5)

        # Explanation
        explanation = Text(
            "Lower cutoff → Darker, more muffled sound",
            font_size=26,
            color=YELLOW,
        )
        explanation.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(explanation))
        self.wait(1)

        # Sweep back up
        self.play(FadeOut(explanation))
        self.play(cutoff.animate.set_value(8000), run_time=3, rate_func=smooth)

        explanation2 = Text(
            "Higher cutoff → Brighter, fuller sound",
            font_size=26,
            color=YELLOW,
        )
        explanation2.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(explanation2))
        self.wait(2)

        bars.remove_updater(lambda m: update_bars())

        self.play(*[FadeOut(mob) for mob in self.mobjects])

    def freq_to_x(self, freq, freqs, spacing, n_bars):
        """Convert frequency to x position."""
        # Find the two closest frequencies and interpolate
        for i, f in enumerate(freqs):
            if freq <= f:
                if i == 0:
                    return (0 - n_bars / 2 + 0.5) * spacing
                # Interpolate between i-1 and i
                t = (freq - freqs[i - 1]) / (f - freqs[i - 1])
                x1 = (i - 1 - n_bars / 2 + 0.5) * spacing
                x2 = (i - n_bars / 2 + 0.5) * spacing
                return x1 + t * (x2 - x1)
        return (n_bars - 1 - n_bars / 2 + 0.5) * spacing


class ResonancePeakScene(Scene):
    """Show how resonance creates a peak near the cutoff frequency."""

    def construct(self):
        title = Text("Resonance: Boosting the Cutoff", font_size=38, color="#FFD93D")
        title.to_edge(UP, buff=0.4)
        self.play(Write(title))

        # Create axes
        axes = Axes(
            x_range=[0, 10, 1],
            y_range=[0, 2, 0.5],
            x_length=10,
            y_length=4,
            tips=False,
            axis_config={"include_numbers": False},
        ).shift(DOWN * 0.3)

        # Labels
        x_label = Text("Frequency →", font_size=22, color=GRAY)
        x_label.next_to(axes, DOWN, buff=0.3)
        y_label = Text("Amplitude", font_size=22, color=GRAY)
        y_label.next_to(axes, LEFT, buff=0.3).rotate(PI / 2)

        low_text = Text("Low", font_size=18, color="#4ECDC4").next_to(axes.x_axis.get_start(), DOWN)
        high_text = Text("High", font_size=18, color="#FF6B6B").next_to(axes.x_axis.get_end(), DOWN)

        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label), FadeIn(low_text), FadeIn(high_text))

        # Resonance tracker
        resonance = ValueTracker(0)
        cutoff = 5  # Fixed cutoff at middle

        # Filter response function with resonance
        def filter_response(x, q):
            # Low-pass response with resonance peak
            if x <= 0:
                return 1
            # Basic 2nd order low-pass response
            omega = x / cutoff
            omega_sq = omega ** 2

            if q <= 0.1:
                # No resonance - simple rolloff
                return 1 / np.sqrt(1 + omega_sq ** 2)
            else:
                # Resonance creates a peak
                Q = 0.5 + q * 10  # Q factor
                denom = (1 - omega_sq) ** 2 + (omega / Q) ** 2
                response = 1 / np.sqrt(denom) if denom > 0 else 1
                return min(response, 2)  # Clamp to max 2

        # Response curve
        response_curve = always_redraw(
            lambda: axes.plot(
                lambda x: filter_response(x, resonance.get_value()),
                x_range=[0.1, 10],
                color="#FFD93D",
                stroke_width=4,
            )
        )

        # Cutoff marker
        cutoff_line = DashedLine(
            axes.c2p(cutoff, 0),
            axes.c2p(cutoff, 2),
            color=RED,
            stroke_width=2,
        )
        cutoff_text = Text("Cutoff", font_size=18, color=RED)
        cutoff_text.next_to(cutoff_line, UP, buff=0.1)

        self.add(response_curve)
        self.play(Create(cutoff_line), FadeIn(cutoff_text))

        # Resonance value display
        res_display = always_redraw(
            lambda: Text(
                f"Resonance: {resonance.get_value():.1f}",
                font_size=28,
                color="#FFD93D",
            ).to_corner(UR, buff=0.5)
        )

        self.play(FadeIn(res_display))

        # Explain no resonance
        no_res_label = Text("No resonance: Smooth rolloff", font_size=24, color=GRAY)
        no_res_label.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(no_res_label))
        self.wait(1)

        # Increase resonance
        self.play(FadeOut(no_res_label))
        self.play(resonance.animate.set_value(0.3), run_time=2)

        mild_label = Text("Mild resonance: Slight peak", font_size=24, color=GRAY)
        mild_label.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(mild_label))
        self.wait(1)

        # More resonance
        self.play(FadeOut(mild_label))
        self.play(resonance.animate.set_value(0.6), run_time=2)

        medium_label = Text("Medium resonance: Noticeable 'wow'", font_size=24, color=GRAY)
        medium_label.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(medium_label))
        self.wait(1)

        # High resonance
        self.play(FadeOut(medium_label))
        self.play(resonance.animate.set_value(0.9), run_time=2)

        high_label = Text("High resonance: Pronounced peak!", font_size=24, color="#FFD93D")
        high_label.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(high_label))
        self.wait(1)

        # Summary
        self.play(FadeOut(high_label))
        summary = Text(
            "Higher resonance = more character at the cutoff frequency",
            font_size=24,
            color=YELLOW,
        )
        summary.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(summary))
        self.wait(2)

        self.play(*[FadeOut(mob) for mob in self.mobjects])


class FilterSweepScene(Scene):
    """Animate a filter sweep showing frequency content being filtered in real-time."""

    def construct(self):
        title = Text("Filter Sweep in Action", font_size=38, color="#4ECDC4")
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Create a spectrogram-style visualization
        # Vertical bars representing frequency content over time

        n_freqs = 20
        bar_width = 0.4
        bar_spacing = 0.5

        # Create bars
        bars = VGroup()
        for i in range(n_freqs):
            x_pos = (i - n_freqs / 2 + 0.5) * bar_spacing

            # Random-ish heights to simulate frequency content
            base_height = 3 / (1 + i * 0.1)

            bar = Rectangle(
                width=bar_width,
                height=base_height,
                fill_color=YELLOW,
                fill_opacity=0.8,
                stroke_width=1,
            )
            bar.move_to(RIGHT * x_pos)
            bar.align_to(DOWN * 2, DOWN)
            bar.base_height = base_height
            bar.freq_index = i
            bars.add(bar)

        self.play(LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.05))

        # Labels
        low_label = Text("Bass", font_size=20, color="#4ECDC4")
        low_label.to_edge(LEFT, buff=0.5).shift(DOWN * 2.5)
        high_label = Text("Treble", font_size=20, color="#FF6B6B")
        high_label.to_edge(RIGHT, buff=0.5).shift(DOWN * 2.5)
        self.play(FadeIn(low_label), FadeIn(high_label))

        # Cutoff sweep tracker
        cutoff_pos = ValueTracker(n_freqs)  # Start fully open

        # Cutoff indicator
        cutoff_indicator = always_redraw(
            lambda: Triangle(fill_color=RED, fill_opacity=1, stroke_width=0)
            .scale(0.3)
            .rotate(PI)
            .move_to(
                ORIGIN
                + RIGHT * (cutoff_pos.get_value() - n_freqs / 2 + 0.5) * bar_spacing
                + UP * 2.5
            )
        )

        cutoff_label = always_redraw(
            lambda: Text("↓ Cutoff", font_size=18, color=RED).next_to(
                cutoff_indicator, UP, buff=0.1
            )
        )

        self.play(FadeIn(cutoff_indicator), FadeIn(cutoff_label))

        # Update bars based on cutoff
        def update_bars():
            c = cutoff_pos.get_value()
            for bar in bars:
                if bar.freq_index < c:
                    # Below cutoff - full brightness
                    target_height = bar.base_height
                    bar.set_fill(color=interpolate_color(GREEN, YELLOW, bar.freq_index / n_freqs))
                else:
                    # Above cutoff - attenuated
                    attenuation = max(0, 1 - (bar.freq_index - c) * 0.3)
                    target_height = bar.base_height * attenuation
                    bar.set_fill(color=GRAY, opacity=0.3)

                bar.stretch_to_fit_height(max(target_height, 0.02))
                bar.align_to(DOWN * 2, DOWN)

        bars.add_updater(lambda m: update_bars())

        # Explain
        open_label = Text("Filter fully open - all frequencies pass", font_size=24, color=GREEN)
        open_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(open_label))
        self.wait(1)

        # Sweep down
        self.play(FadeOut(open_label))
        sweep_label = Text("Sweeping down - removing treble...", font_size=24, color=YELLOW)
        sweep_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(sweep_label))

        self.play(cutoff_pos.animate.set_value(10), run_time=3, rate_func=smooth)
        self.wait(0.5)

        self.play(cutoff_pos.animate.set_value(5), run_time=2, rate_func=smooth)
        self.wait(0.5)

        self.play(FadeOut(sweep_label))
        closed_label = Text("Low cutoff - only bass remains", font_size=24, color="#4ECDC4")
        closed_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(closed_label))

        self.play(cutoff_pos.animate.set_value(2), run_time=2, rate_func=smooth)
        self.wait(1)

        # Sweep back up
        self.play(FadeOut(closed_label))
        self.play(cutoff_pos.animate.set_value(n_freqs), run_time=3, rate_func=smooth)

        final_label = Text("Filter opens up - brightness returns!", font_size=24, color=GREEN)
        final_label.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(final_label))
        self.wait(2)

        bars.remove_updater(lambda m: update_bars())

        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    pass
