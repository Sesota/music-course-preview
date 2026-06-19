"""Animated waveform visualizations - 3b1b style with live-drawing and morphing.

This creates richer, more dynamic visualizations than the static OscilloscopeView.
Key techniques:
- Live-drawing waveforms synced to audio
- Oscillating particle showing the physical motion
- Waveform morphing showing harmonic content changes
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from manim import *
import numpy as np


class WaveformLiveDrawScene(Scene):
    """Draw waveforms in real-time with an oscillating particle."""

    def construct(self):
        # Title
        title = Text("The Shape of Sound", font_size=48, color=BLUE)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title))
        self.wait(0.5)

        # Create axes for waveform display
        axes = Axes(
            x_range=[0, 4 * PI, PI / 2],
            y_range=[-1.5, 1.5, 0.5],
            x_length=10,
            y_length=3,
            tips=False,
        ).shift(DOWN * 0.5)

        # Time label
        time_label = Text("Time →", font_size=24, color=GRAY).next_to(axes, DOWN)
        amp_label = Text("Amplitude", font_size=24, color=GRAY).next_to(axes, LEFT).rotate(PI / 2)

        self.play(Create(axes), FadeIn(time_label), FadeIn(amp_label))
        self.wait(0.5)

        # SINE WAVE - live draw
        sine_label = Text("Sine: Pure & Smooth", font_size=32, color="#58C4DD")
        sine_label.next_to(title, DOWN, buff=0.3)

        self.play(FadeIn(sine_label))

        # Oscillating particle on the left
        particle = Dot(color=YELLOW, radius=0.15)
        particle_track = Line(
            axes.c2p(0, -1), axes.c2p(0, 1), stroke_width=2, color=GRAY_A
        ).shift(LEFT * 5.5)
        particle.move_to(particle_track.get_center())

        self.play(Create(particle_track), FadeIn(particle))

        # Draw sine wave with oscillating particle
        sine_wave = axes.plot(lambda x: np.sin(x), color="#58C4DD", stroke_width=3)

        # Create the drawing animation with particle sync
        wave_tracker = ValueTracker(0)

        def update_particle(p):
            t = wave_tracker.get_value()
            y_val = np.sin(t)
            p.move_to(particle_track.get_start() + UP * y_val * 1.5)

        particle.add_updater(update_particle)

        # Partial wave that grows
        partial_sine = always_redraw(
            lambda: axes.plot(
                lambda x: np.sin(x),
                x_range=[0, min(wave_tracker.get_value(), 4 * PI)],
                color="#58C4DD",
                stroke_width=3,
            )
        )

        self.add(partial_sine)
        self.play(wave_tracker.animate.set_value(4 * PI), run_time=4, rate_func=linear)
        particle.remove_updater(update_particle)

        self.wait(1)

        # Fade out sine, prepare for triangle
        self.play(
            FadeOut(partial_sine),
            FadeOut(sine_label),
        )

        # TRIANGLE WAVE
        tri_label = Text("Triangle: Soft & Warm", font_size=32, color="#4ECDC4")
        tri_label.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(tri_label))

        # Triangle wave function
        def triangle_wave(x):
            return 2 * np.abs(2 * (x / (2 * PI) - np.floor(x / (2 * PI) + 0.5))) - 1

        wave_tracker.set_value(0)

        def update_particle_tri(p):
            t = wave_tracker.get_value()
            y_val = triangle_wave(t)
            p.move_to(particle_track.get_start() + UP * y_val * 1.5)

        particle.add_updater(update_particle_tri)

        partial_tri = always_redraw(
            lambda: axes.plot(
                triangle_wave,
                x_range=[0, min(wave_tracker.get_value(), 4 * PI)],
                color="#4ECDC4",
                stroke_width=3,
            )
        )

        self.add(partial_tri)
        self.play(wave_tracker.animate.set_value(4 * PI), run_time=4, rate_func=linear)
        particle.remove_updater(update_particle_tri)

        self.wait(1)
        self.play(FadeOut(partial_tri), FadeOut(tri_label))

        # SAWTOOTH WAVE
        saw_label = Text("Sawtooth: Bright & Buzzy", font_size=32, color="#FF6B6B")
        saw_label.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(saw_label))

        def sawtooth_wave(x):
            return 2 * (x / (2 * PI) - np.floor(0.5 + x / (2 * PI)))

        wave_tracker.set_value(0)

        def update_particle_saw(p):
            t = wave_tracker.get_value()
            y_val = sawtooth_wave(t)
            p.move_to(particle_track.get_start() + UP * y_val * 1.5)

        particle.add_updater(update_particle_saw)

        partial_saw = always_redraw(
            lambda: axes.plot(
                sawtooth_wave,
                x_range=[0, min(wave_tracker.get_value(), 4 * PI)],
                color="#FF6B6B",
                stroke_width=3,
            )
        )

        self.add(partial_saw)
        self.play(wave_tracker.animate.set_value(4 * PI), run_time=4, rate_func=linear)
        particle.remove_updater(update_particle_saw)

        self.wait(1)
        self.play(FadeOut(partial_saw), FadeOut(saw_label))

        # SQUARE WAVE
        sq_label = Text("Square: Hollow & Punchy", font_size=32, color="#FFD93D")
        sq_label.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(sq_label))

        def square_wave(x):
            return np.sign(np.sin(x))

        wave_tracker.set_value(0)

        def update_particle_sq(p):
            t = wave_tracker.get_value()
            y_val = square_wave(t) if t > 0 else 0
            p.move_to(particle_track.get_start() + UP * y_val * 1.5)

        particle.add_updater(update_particle_sq)

        partial_sq = always_redraw(
            lambda: axes.plot(
                square_wave,
                x_range=[0, min(wave_tracker.get_value(), 4 * PI)],
                color="#FFD93D",
                stroke_width=3,
                use_smoothing=False,
            )
        )

        self.add(partial_sq)
        self.play(wave_tracker.animate.set_value(4 * PI), run_time=4, rate_func=linear)
        particle.remove_updater(update_particle_sq)

        self.wait(1)

        # Final comparison - show all four
        self.play(
            FadeOut(partial_sq),
            FadeOut(sq_label),
            FadeOut(particle),
            FadeOut(particle_track),
        )

        # Create 4 small axes for comparison
        all_waves_title = Text("Compare All Four", font_size=36, color=WHITE)
        all_waves_title.next_to(title, DOWN, buff=0.3)

        small_axes = VGroup()
        wave_funcs = [np.sin, triangle_wave, sawtooth_wave, square_wave]
        wave_colors = ["#58C4DD", "#4ECDC4", "#FF6B6B", "#FFD93D"]
        wave_names = ["Sine", "Triangle", "Sawtooth", "Square"]

        for i, (func, color, name) in enumerate(zip(wave_funcs, wave_colors, wave_names)):
            ax = Axes(
                x_range=[0, 2 * PI, PI],
                y_range=[-1.2, 1.2, 0.5],
                x_length=2.5,
                y_length=1.5,
                tips=False,
            )
            wave = ax.plot(func, color=color, stroke_width=2, use_smoothing=(i != 3))
            label = Text(name, font_size=20, color=color)
            label.next_to(ax, DOWN, buff=0.1)
            group = VGroup(ax, wave, label)
            small_axes.add(group)

        small_axes.arrange_in_grid(rows=2, cols=2, buff=0.5)
        small_axes.next_to(all_waves_title, DOWN, buff=0.3)

        self.play(FadeIn(all_waves_title))
        self.play(
            LaggedStart(*[FadeIn(g) for g in small_axes], lag_ratio=0.2), run_time=2
        )

        self.wait(2)

        # Cleanup
        self.play(*[FadeOut(mob) for mob in self.mobjects])


class WaveformMorphingScene(Scene):
    """Animate morphing between waveforms to show harmonic content changes."""

    def construct(self):
        title = Text("Waveform Character", font_size=42, color=WHITE)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title))

        # Create main axes
        axes = Axes(
            x_range=[0, 4 * PI, PI],
            y_range=[-1.5, 1.5, 0.5],
            x_length=11,
            y_length=4,
            tips=False,
        )

        self.play(Create(axes))

        # Start with sine
        current_wave = axes.plot(np.sin, color=BLUE, stroke_width=3)
        label = Text("Pure Sine", font_size=28, color=BLUE)
        label.to_edge(DOWN, buff=0.5)

        self.play(Create(current_wave), FadeIn(label))
        self.wait(1)

        # Morph to triangle
        def triangle_wave(x):
            return 2 * np.abs(2 * (x / (2 * PI) - np.floor(x / (2 * PI) + 0.5))) - 1

        tri_wave = axes.plot(triangle_wave, color="#4ECDC4", stroke_width=3)
        new_label = Text("Triangle (fewer harmonics)", font_size=28, color="#4ECDC4")
        new_label.to_edge(DOWN, buff=0.5)

        self.play(
            Transform(current_wave, tri_wave),
            Transform(label, new_label),
            run_time=2,
        )
        self.wait(1)

        # Morph to sawtooth
        def sawtooth_wave(x):
            return 2 * (x / (2 * PI) - np.floor(0.5 + x / (2 * PI)))

        saw_wave = axes.plot(sawtooth_wave, color="#FF6B6B", stroke_width=3)
        new_label2 = Text("Sawtooth (all harmonics)", font_size=28, color="#FF6B6B")
        new_label2.to_edge(DOWN, buff=0.5)

        self.play(
            Transform(current_wave, saw_wave),
            Transform(label, new_label2),
            run_time=2,
        )
        self.wait(1)

        # Morph to square
        def square_wave(x):
            return np.sign(np.sin(x))

        sq_wave = axes.plot(
            square_wave, color="#FFD93D", stroke_width=3, use_smoothing=False
        )
        new_label3 = Text("Square (odd harmonics only)", font_size=28, color="#FFD93D")
        new_label3.to_edge(DOWN, buff=0.5)

        self.play(
            Transform(current_wave, sq_wave),
            Transform(label, new_label3),
            run_time=2,
        )
        self.wait(1)

        # Back to sine
        sine_wave = axes.plot(np.sin, color=BLUE, stroke_width=3)
        final_label = Text("Back to Pure Sine", font_size=28, color=BLUE)
        final_label.to_edge(DOWN, buff=0.5)

        self.play(
            Transform(current_wave, sine_wave),
            Transform(label, final_label),
            run_time=2,
        )
        self.wait(1)

        self.play(*[FadeOut(mob) for mob in self.mobjects])


class HarmonicBuildupScene(Scene):
    """Show how complex waveforms are built from harmonics (Fourier-style)."""

    def construct(self):
        title = Text("Building a Sawtooth from Sine Waves", font_size=36, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Main axes for combined wave
        main_axes = Axes(
            x_range=[0, 2 * PI, PI / 2],
            y_range=[-1.5, 1.5, 0.5],
            x_length=10,
            y_length=3,
            tips=False,
        ).shift(DOWN * 1.5)

        # Harmonic coefficient tracker
        n_harmonics = ValueTracker(1)

        # Function for sawtooth approximation with n harmonics
        def sawtooth_approx(x, n):
            result = 0
            for k in range(1, int(n) + 1):
                result += ((-1) ** (k + 1)) * np.sin(k * x) / k
            return result * (2 / PI)

        # Approximation wave
        approx_wave = always_redraw(
            lambda: main_axes.plot(
                lambda x: sawtooth_approx(x, n_harmonics.get_value()),
                color=YELLOW,
                stroke_width=3,
            )
        )

        # True sawtooth for reference (dashed)
        def true_sawtooth(x):
            return 2 * (x / (2 * PI) - np.floor(0.5 + x / (2 * PI)))

        true_wave = main_axes.plot(
            true_sawtooth, color=RED, stroke_width=2, stroke_opacity=0.5
        )
        true_wave_dashed = DashedVMobject(true_wave, num_dashes=50)

        # Harmonic counter
        counter = always_redraw(
            lambda: Text(
                f"Harmonics: {int(n_harmonics.get_value())}",
                font_size=32,
                color=YELLOW,
            ).next_to(main_axes, UP, buff=0.3)
        )

        self.play(Create(main_axes))
        self.play(FadeIn(true_wave_dashed))

        target_label = Text("Target: Sawtooth", font_size=24, color=RED)
        target_label.next_to(true_wave_dashed, RIGHT, buff=0.5)
        self.play(FadeIn(target_label))

        self.add(approx_wave, counter)

        # Animate adding harmonics one by one
        for n in range(1, 12):
            self.play(n_harmonics.animate.set_value(n), run_time=0.5)
            self.wait(0.3)

        # Continue to more harmonics
        self.play(n_harmonics.animate.set_value(30), run_time=2)
        self.wait(1)

        conclusion = Text(
            "More harmonics → closer to the true shape!",
            font_size=28,
            color=GREEN,
        )
        conclusion.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(conclusion))
        self.wait(2)

        self.play(*[FadeOut(mob) for mob in self.mobjects])


# Make the scene runnable as a standalone Manim scene
if __name__ == "__main__":
    # This allows running: manim -pql lesson02_waveforms_animated.py WaveformLiveDrawScene
    pass
