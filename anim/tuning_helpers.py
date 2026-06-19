"""
Tuning & temperament helpers for Manim animations.
Provides utilities for visualizing equal temperament, pure intervals,
and the mathematical compromises behind modern tuning systems.
"""

import numpy as np
from manim import (
    BLUE,
    DOWN,
    GREEN,
    LEFT,
    RIGHT,
    Text,
    UP,
    VGroup,
    WHITE,
    YELLOW,
    RED,
    ORANGE,
    GRAY,
    Axes,
    FunctionGraph,
    MathTex,
    Tex,
)


# Tuning-specific colors
PURE_COLOR = GREEN         # Pure/just intervals
ET_COLOR = BLUE            # Equal temperament
MISMATCH_COLOR = RED       # Detuning / error
BEATING_COLOR = ORANGE     # Interference / beating
NOTE_COLOR = YELLOW        # Musical notes on spiral
COMMA_COLOR = RED          # Pythagorean comma gap

# Note names for circle of fifths
FIFTHS_ORDER = ["C", "G", "D", "A", "E", "B", "F♯", "C♯", "G♯", "D♯", "A♯", "F"]
CHROMATIC_ORDER = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"]


class TuningMath:
    """Mathematical constants and calculations for tuning systems."""

    PURE_FIFTH = 3 / 2              # 1.5
    ET_FIFTH = 2 ** (7 / 12)        # ~1.4983
    PURE_MAJOR_THIRD = 5 / 4        # 1.25
    ET_MAJOR_THIRD = 2 ** (4 / 12)  # ~1.2599

    # Stacking 12 pure fifths vs 7 octaves
    TWELVE_FIFTHS = (3 / 2) ** 12   # ~129.746
    SEVEN_OCTAVES = 2 ** 7          # 128
    PYTHAGOREAN_COMMA = TWELVE_FIFTHS / SEVEN_OCTAVES  # ~1.01364

    @staticmethod
    def et_freq(base_freq: float, semitones: int) -> float:
        """Equal temperament frequency from base + semitones."""
        return base_freq * (2 ** (semitones / 12))

    @staticmethod
    def pure_freq(base_freq: float, ratio: float) -> float:
        """Pure interval frequency from base × ratio."""
        return base_freq * ratio

    @staticmethod
    def cents_between(freq1: float, freq2: float) -> float:
        """Difference in cents between two frequencies."""
        return 1200 * np.log2(freq2 / freq1)

    @staticmethod
    def beating_freq(freq1: float, freq2: float) -> float:
        """Beating frequency = |f1 - f2|."""
        return abs(freq1 - freq2)


class WaveformHelpers:
    """Generate sine wave visualizations for comparing tuning."""

    @staticmethod
    def create_wave_axes(
        x_range=(0, 4, 0.5),
        y_range=(-1.5, 1.5, 0.5),
        x_length=10,
        y_length=2.5,
        axis_config=None,
    ) -> Axes:
        """Create axes suitable for waveform display."""
        if axis_config is None:
            axis_config = {"color": GRAY, "stroke_width": 1}
        return Axes(
            x_range=list(x_range),
            y_range=list(y_range),
            x_length=x_length,
            y_length=y_length,
            axis_config=axis_config,
        )

    @staticmethod
    def sine_wave_func(freq: float, amplitude: float = 1.0):
        """Return a callable for plotting a sine wave at given frequency.

        freq is in 'visual cycles per unit' — NOT Hz.
        The returned function is suitable for axes.plot().
        """
        def f(x):
            return amplitude * np.sin(2 * np.pi * freq * x)
        return f

    @staticmethod
    def interference_func(freq1: float, freq2: float, amplitude: float = 1.0):
        """Return a callable for the sum of two sine waves (interference)."""
        def f(x):
            return amplitude * (np.sin(2 * np.pi * freq1 * x)
                                + np.sin(2 * np.pi * freq2 * x))
        return f

    @staticmethod
    def envelope_func(freq1: float, freq2: float, amplitude: float = 1.0):
        """Return the beating envelope: 2·cos(π·Δf·x)."""
        delta = abs(freq1 - freq2)
        def f(x):
            return 2 * amplitude * np.cos(np.pi * delta * x)
        return f


class TuningLabels:
    """Create styled labels for tuning demonstrations."""

    @staticmethod
    def frequency_label(freq: float, name: str = "", font_size: int = 28, color=WHITE) -> VGroup:
        """Label showing frequency value and optional name."""
        freq_text = Text(f"{freq:.1f} Hz", font_size=font_size, color=color)
        if name:
            name_text = Text(name, font_size=font_size - 4, color=color)
            name_text.next_to(freq_text, DOWN, buff=0.15)
            return VGroup(freq_text, name_text)
        return VGroup(freq_text)

    @staticmethod
    def ratio_label(ratio: float, name: str = "", font_size: int = 32, color=WHITE) -> MathTex:
        """Label showing a frequency ratio as a fraction or decimal."""
        return MathTex(
            f"{name}\\;=\\;{ratio:.4f}" if name else f"{ratio:.4f}",
            font_size=font_size,
            color=color,
        )

    @staticmethod
    def cents_label(cents: float, font_size: int = 28, color=MISMATCH_COLOR) -> Text:
        """Label showing detuning in cents."""
        sign = "+" if cents > 0 else ""
        return Text(f"{sign}{cents:.1f} cents", font_size=font_size, color=color)

    @staticmethod
    def comparison_label(
        pure_val: float, et_val: float,
        pure_name: str = "Pure", et_name: str = "ET",
        font_size: int = 28,
    ) -> VGroup:
        """Side-by-side comparison of pure vs equal tempered value."""
        pure_text = Text(f"{pure_name}: {pure_val:.4f}", font_size=font_size, color=PURE_COLOR)
        et_text = Text(f"{et_name}: {et_val:.4f}", font_size=font_size, color=ET_COLOR)
        et_text.next_to(pure_text, DOWN, buff=0.15, aligned_edge=LEFT)
        return VGroup(pure_text, et_text)


class SpiralGeometry:
    """Geometry helpers for the 3D spiral of fifths visualization."""

    @staticmethod
    def spiral_points(
        radius: float = 2.5,
        height_per_step: float = 0.15,
        num_steps: int = 12,
    ) -> list:
        """Calculate 3D points for the spiral of fifths.

        Each step moves 7/12 of a full rotation (a fifth = 7 semitones)
        and rises by height_per_step.
        """
        points = []
        for i in range(num_steps + 1):
            angle = i * (7 / 12) * 2 * np.pi
            z = i * height_per_step
            x = radius * np.cos(angle - np.pi / 2)
            y = radius * np.sin(angle - np.pi / 2)
            points.append(np.array([x, y, z]))
        return points

    @staticmethod
    def flat_circle_points(
        radius: float = 2.5,
        num_points: int = 13,
    ) -> list:
        """Calculate 2D points evenly spaced on a circle (equal temperament).

        Returns 13 points so the first and last overlap (closed circle).
        """
        points = []
        for i in range(num_points):
            angle = i * (7 / 12) * 2 * np.pi
            x = radius * np.cos(angle - np.pi / 2)
            y = radius * np.sin(angle - np.pi / 2)
            points.append(np.array([x, y, 0.0]))
        return points

    @staticmethod
    def pythagorean_comma_gap(height_per_step: float = 0.15, num_steps: int = 12) -> float:
        """Vertical gap between start and end of the spiral."""
        return num_steps * height_per_step
