"""
Lesson 03: Waveform Construction
Visualizes square, sawtooth, and triangle timbre as sums of sine-wave harmonics.
Key concepts: harmonics, timbre, and Fourier-series intuition.
"""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    DOWN,
    GRAY_B,
    GREEN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    VGroup,
    WHITE,
    YELLOW,
    Axes,
    AnimationGroup,
    Brace,
    Circle,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    Scene,
    Succession,
    Text,
    Transform,
    ValueTracker,
    VMobject,
    Write,
    always_redraw,
    linear,
)

from anim.animation_constants import Typography
from anim.manim_utils import VoiceoverHelpers
from manim_voiceover import VoiceoverScene

PRIMARY_COLOR = BLUE
ACCENT_COLOR = YELLOW
HARMONIC_COLOR = GREEN
AXIS_COLOR = GRAY_B

STACK_COUNT = 5
STACK_WAVE_WIDTH = 3.0
STACK_WAVE_HEIGHT = 0.8
RESULT_WAVE_WIDTH = 6.0
RESULT_WAVE_HEIGHT = 2.2

EPICYCLE_SCALE = 1.4
EPICYCLE_DURATION = 6.0
STACK_AMPLITUDE_SCALE = EPICYCLE_SCALE


def build_sine_harmonics(count: int) -> list[tuple[int, float]]:
    return [(n, 1.0 if idx == 0 else 0.0) for idx, n in enumerate(range(1, 2 * count, 2))]


def build_square_harmonics(count: int) -> list[tuple[int, float]]:
    return [(n, 1.0 / n) for n in range(1, 2 * count, 2)]


def build_sawtooth_harmonics(count: int) -> list[tuple[int, float]]:
    return [(n, ((-1) ** (n + 1)) * (1.0 / n)) for n in range(1, count + 1)]


def build_triangle_harmonics(count: int) -> list[tuple[int, float]]:
    harmonics = []
    for idx, n in enumerate(range(1, 2 * count, 2)):
        sign = -1 if idx % 2 else 1
        harmonics.append((n, sign * (1.0 / (n * n))))
    return harmonics


def harmonic_label(freq: int) -> str:
    return "f" if freq == 1 else f"{freq}f"


def sum_wave_value(x: float, harmonics: list[tuple[int, float]], trackers: list[ValueTracker]) -> float:
    total = 0.0
    for (freq, amp), tracker in zip(harmonics, trackers):
        total += tracker.get_value() * amp * np.sin(freq * x)
    return total


def sum_wave_static(x: float, harmonics: list[tuple[int, float]]) -> float:
    return sum(amp * np.sin(freq * x) for freq, amp in harmonics)


def sum_wave_from_trackers(
    x: float,
    freq_trackers: list[ValueTracker],
    amp_trackers: list[ValueTracker],
) -> float:
    return sum(
        amp.get_value() * np.sin(freq.get_value() * x)
        for freq, amp in zip(freq_trackers, amp_trackers)
    )


class WaveformConstructionStack(Scene):
    """
    Base scene for stacking harmonics into a resultant waveform.
    Duration: ~25 seconds.
    """

    WAVE_NAME = "Waveform"
    HARMONICS: list[tuple[int, float]] = []

    def construct(self):
        self.camera.background_color = "#0B0B0B"
        harmonics = self.HARMONICS
        trackers = [ValueTracker(0.0) for _ in harmonics]

        title = Text(
            f"Building a {self.WAVE_NAME} Wave",
            font_size=Typography.SECTION,
            color=WHITE,
        ).to_edge(UP)

        harmonic_group, waves = self._build_harmonic_stack(harmonics)
        brace = Brace(harmonic_group, LEFT, color=WHITE)
        brace_label = Text("Pure Tones", font_size=Typography.LABEL, color=WHITE)
        brace_label.next_to(brace, LEFT, buff=0.3)

        result_axes = Axes(
            x_range=[0, TAU, PI],
            y_range=[-1.3, 1.3, 1],
            x_length=RESULT_WAVE_WIDTH,
            y_length=RESULT_WAVE_HEIGHT,
            axis_config={"stroke_color": AXIS_COLOR, "stroke_width": 2, "include_ticks": False},
        )
        result_axes.shift(RIGHT * 3.4 + DOWN * 0.1)

        sum_wave = always_redraw(
            lambda: result_axes.plot(
                lambda x: 0.9 * sum_wave_value(x, harmonics, trackers),
                color=ACCENT_COLOR,
                stroke_width=4,
            )
        )

        timbre_label = Text(
            f"{self.WAVE_NAME} Timbre",
            font_size=Typography.LABEL,
            color=ACCENT_COLOR,
        )
        timbre_label.next_to(result_axes, UP, buff=0.35)

        self.play(Write(title), run_time=1.2)
        self.play(FadeIn(harmonic_group), FadeIn(brace), FadeIn(brace_label), run_time=1.4)
        self.play(FadeIn(result_axes), FadeIn(sum_wave), FadeIn(timbre_label), run_time=1.2)

        animations = []
        for idx, (wave, tracker) in enumerate(zip(waves, trackers)):
            fly_wave = wave.copy()
            fly_wave.set_opacity(0.8)
            self.add(fly_wave)
            animations.append(
                AnimationGroup(
                    tracker.animate.set_value(1.0),
                    wave.animate.set_opacity(1.0).set_color(HARMONIC_COLOR),
                    fly_wave.animate.move_to(result_axes.get_center()).scale(1.4).set_opacity(0.0),
                    lag_ratio=0,
                    run_time=1.1 + idx * 0.05,
                )
            )

        self.play(Succession(*animations))
        self.wait(0.6)
        self.play(sum_wave.animate.set_color(ACCENT_COLOR), run_time=0.6)
        self.wait(1.0)
        self.play(FadeOut(title), FadeOut(brace), FadeOut(brace_label))
        self.wait(0.6)

    def _build_harmonic_stack(self, harmonics: list[tuple[int, float]]):
        groups = VGroup()
        waves = []
        for freq, amp in harmonics:
            axes = Axes(
                x_range=[0, TAU, PI],
                y_range=[-STACK_AMPLITUDE_SCALE, STACK_AMPLITUDE_SCALE, 1],
                x_length=STACK_WAVE_WIDTH,
                y_length=STACK_WAVE_HEIGHT,
                axis_config={"stroke_color": AXIS_COLOR, "stroke_width": 1, "include_ticks": False},
            )
            wave = axes.plot(
                lambda x, f=freq, a=amp: STACK_AMPLITUDE_SCALE * a * np.sin(f * x),
                color=PRIMARY_COLOR,
                stroke_width=2,
            )
            wave.set_opacity(0.25)
            label = Text(harmonic_label(freq), font_size=Typography.SMALL_LABEL, color=WHITE)
            label.next_to(axes, LEFT, buff=0.2)
            group = VGroup(axes, wave, label)
            groups.add(group)
            waves.append(wave)

        groups.arrange(DOWN, buff=0.3)
        groups.shift(LEFT * 4.2 + DOWN * 0.2)
        return groups, waves


class SquareWaveConstructionStack(WaveformConstructionStack):
    """
    Shows odd harmonics stacking into a square wave.
    Duration: ~25 seconds.
    """

    WAVE_NAME = "Square"
    HARMONICS = build_square_harmonics(STACK_COUNT)


class SawtoothWaveConstructionStack(WaveformConstructionStack):
    """
    Shows full harmonics stacking into a sawtooth wave.
    Duration: ~25 seconds.
    """

    WAVE_NAME = "Sawtooth"
    HARMONICS = build_sawtooth_harmonics(STACK_COUNT)


class TriangleWaveConstructionStack(WaveformConstructionStack):
    """
    Shows alternating odd harmonics stacking into a triangle wave.
    Duration: ~25 seconds.
    """

    WAVE_NAME = "Triangle"
    HARMONICS = build_triangle_harmonics(STACK_COUNT)


class WaveformEpicycles(Scene):
    """
    Base scene using epicycles to trace a waveform.
    Duration: ~20 seconds.
    """

    WAVE_NAME = "Waveform"
    HARMONICS: list[tuple[int, float]] = []

    def construct(self):
        self.camera.background_color = "#0B0B0B"
        harmonics = self.HARMONICS
        time_tracker = ValueTracker(0.0)

        title = Text(
            f"{self.WAVE_NAME} Wave from Rotations",
            font_size=Typography.SECTION,
            color=WHITE,
        ).to_edge(UP)

        axes = Axes(
            x_range=[0, TAU, PI],
            y_range=[-1.4, 1.4, 1],
            x_length=RESULT_WAVE_WIDTH,
            y_length=RESULT_WAVE_HEIGHT,
            axis_config={"stroke_color": AXIS_COLOR, "stroke_width": 2, "include_ticks": False},
        )
        axes.shift(RIGHT * 3.4 + DOWN * 0.1)

        epicycle_group = always_redraw(
            lambda: self._build_epicycles(harmonics, time_tracker.get_value(), LEFT * 3.8 + DOWN * 0.1)
        )

        wave_path = always_redraw(
            lambda: self._build_wave_path(axes, harmonics, time_tracker.get_value())
        )

        timbre_label = Text(
            f"{self.WAVE_NAME} Timbre",
            font_size=Typography.LABEL,
            color=ACCENT_COLOR,
        )
        timbre_label.next_to(axes, UP, buff=0.35)

        source_label = Text("Harmonic Circles", font_size=Typography.LABEL, color=WHITE)
        source_label.next_to(epicycle_group, UP, buff=0.35)

        self.play(Write(title), run_time=1.2)
        self.play(FadeIn(epicycle_group), FadeIn(axes), FadeIn(wave_path), run_time=1.4)
        self.play(FadeIn(timbre_label), FadeIn(source_label), run_time=0.8)
        self.play(time_tracker.animate.set_value(TAU), run_time=EPICYCLE_DURATION, rate_func=linear)
        self.wait(0.5)
        self.play(FadeOut(title), FadeOut(source_label), run_time=0.6)
        self.wait(0.6)

    def _build_epicycles(self, harmonics: list[tuple[int, float]], t_value: float, origin: np.ndarray):
        group = VGroup()
        center = origin
        for freq, amp in harmonics:
            phase = 0 if amp >= 0 else PI
            radius = abs(amp) * EPICYCLE_SCALE
            circle = Circle(radius=radius, color=AXIS_COLOR, stroke_width=1.2)
            circle.set_opacity(0.2)
            circle.move_to(center)
            angle = freq * t_value + phase
            end_point = center + np.array([
                radius * np.cos(angle),
                radius * np.sin(angle),
                0.0,
            ])
            vector = Line(center, end_point, color=PRIMARY_COLOR, stroke_width=2.4)
            vector.add_tip(tip_length=0.12, tip_width=0.12)
            group.add(circle, vector)
            center = end_point

        dot = Dot(center, color=ACCENT_COLOR, radius=0.05)
        group.add(dot)
        return group

    def _build_wave_path(self, axes: Axes, harmonics: list[tuple[int, float]], t_value: float):
        samples = 240
        max_t = max(0.01, t_value)
        points = []
        for idx in range(samples):
            u = max_t * idx / (samples - 1)
            y = sum_wave_static(u, harmonics)
            points.append(axes.c2p(u, 0.9 * y))
        path = VMobject()
        path.set_points_smoothly(points)
        path.set_stroke(color=ACCENT_COLOR, width=4)
        return path


class SquareWaveEpicycles(WaveformEpicycles):
    """
    Epicycle construction for a square wave.
    Duration: ~20 seconds.
    """

    WAVE_NAME = "Square"
    HARMONICS = build_square_harmonics(STACK_COUNT)


class SawtoothWaveEpicycles(WaveformEpicycles):
    """
    Epicycle construction for a sawtooth wave.
    Duration: ~20 seconds.
    """

    WAVE_NAME = "Sawtooth"
    HARMONICS = build_sawtooth_harmonics(STACK_COUNT)


class TriangleWaveEpicycles(WaveformEpicycles):
    """
    Epicycle construction for a triangle wave.
    Duration: ~20 seconds.
    """

    WAVE_NAME = "Triangle"
    HARMONICS = build_triangle_harmonics(STACK_COUNT)


class CombinedWaveEpicycles(VoiceoverScene):
    """
    Shows square, sawtooth, and triangle epicycle builds in one continuous scene.
    Duration: ~30 seconds.
    """

    def construct(self):
        self.camera.background_color = "#0B0B0B"
        VoiceoverHelpers.setup_voiceover_service(self)

        wave_configs = [
            ("Sine", build_sine_harmonics(STACK_COUNT)),
            ("Square", build_square_harmonics(STACK_COUNT)),
            ("Sawtooth", build_sawtooth_harmonics(STACK_COUNT)),
            ("Triangle", build_triangle_harmonics(STACK_COUNT)),
        ]

        freq_trackers = [ValueTracker(freq) for freq, _ in wave_configs[0][1]]
        amp_trackers = [ValueTracker(amp) for _, amp in wave_configs[0][1]]
        time_tracker = ValueTracker(0.0)

        title = Text(
            "Timbre from Rotations",
            font_size=Typography.SECTION,
            color=WHITE,
        ).to_edge(UP, buff=0.3)

        overview_group = always_redraw(
            lambda: self._build_overview_from_trackers(
                freq_trackers,
                amp_trackers,
                time_tracker.get_value(),
                title,
            )
        )
        overview_label = always_redraw(
            lambda: Text("Harmonic Circles", font_size=Typography.LABEL, color=WHITE).next_to(
                overview_group,
                DOWN,
                buff=0.15,
            )
        )

        axes = Axes(
            x_range=[0, TAU, PI],
            y_range=[-1.4, 1.4, 1],
            x_length=RESULT_WAVE_WIDTH,
            y_length=RESULT_WAVE_HEIGHT,
            axis_config={"stroke_color": AXIS_COLOR, "stroke_width": 2, "include_ticks": False},
        )
        axes.shift(RIGHT * 3.4 + DOWN * 1.0)

        epicycle_group = always_redraw(
            lambda: self._build_epicycles_from_trackers(
                freq_trackers,
                amp_trackers,
                time_tracker.get_value(),
                LEFT * 3.8 + DOWN * 1.0,
            )
        )

        wave_path = always_redraw(
            lambda: self._build_wave_path_from_trackers(
                axes,
                freq_trackers,
                amp_trackers,
                time_tracker.get_value(),
            )
        )

        timbre_label = Text(
            f"{wave_configs[0][0]} Timbre",
            font_size=Typography.LABEL,
            color=ACCENT_COLOR,
        )
        timbre_label.next_to(axes, UP, buff=0.35)

        with self.voiceover(
            text=(
                "Every complex tone is built from pure circles. "
                "We start with a single sine wave."
            )
        ) as tracker:
            self.play(Write(title), run_time=1.0)
            self.play(FadeIn(overview_group), FadeIn(overview_label), run_time=0.9)
            self.play(FadeIn(epicycle_group), FadeIn(axes), FadeIn(wave_path), run_time=1.1)
            self.play(FadeIn(timbre_label), run_time=0.5)
            self.wait(max(0.1, tracker.duration - 3.5))

        for idx, (name, harmonics) in enumerate(wave_configs):
            if idx == 0:
                with self.voiceover(
                    text="One circle makes a smooth sine wave."
                ) as tracker:
                    self.play(
                        time_tracker.animate.set_value(TAU),
                        run_time=tracker.duration,
                        rate_func=linear,
                    )
                    self.wait(0.2)
                continue

            transition_text = {
                "Square": "Add the odd harmonics and the wave snaps toward a square.",
                "Sawtooth": "Let every harmonic join in, and the wave leans into a sawtooth.",
                "Triangle": "Soften those harmonics, and the shape relaxes into a triangle.",
            }[name]

            with self.voiceover(text=transition_text) as tracker:
                self.play(time_tracker.animate.set_value(0.0), run_time=0.3)
                self.play(
                    *self._build_harmonic_transition(freq_trackers, amp_trackers, harmonics),
                    run_time=0.9,
                )
                new_timbre = Text(f"{name} Timbre", font_size=Typography.LABEL, color=ACCENT_COLOR)
                new_timbre.move_to(timbre_label)
                self.play(Transform(timbre_label, new_timbre), run_time=0.6)
                remaining = max(0.6, tracker.duration - 1.8)
                self.play(
                    time_tracker.animate.set_value(TAU),
                    run_time=remaining,
                    rate_func=linear,
                )
                self.wait(0.2)

        with self.voiceover(
            text="Different mixtures of circles create different timbres."
        ) as tracker:
            self.play(FadeOut(title), FadeOut(overview_group), FadeOut(overview_label), run_time=0.8)
            self.wait(max(0.1, tracker.duration - 0.8))

    def _build_epicycles_from_trackers(
        self,
        freq_trackers: list[ValueTracker],
        amp_trackers: list[ValueTracker],
        t_value: float,
        origin: np.ndarray,
    ) -> VGroup:
        group = VGroup()
        center = origin
        for freq_tracker, amp_tracker in zip(freq_trackers, amp_trackers):
            amp = amp_tracker.get_value()
            freq = freq_tracker.get_value()
            phase = 0 if amp >= 0 else PI
            radius = abs(amp) * EPICYCLE_SCALE
            circle = Circle(radius=radius, color=AXIS_COLOR, stroke_width=1.2)
            circle.set_opacity(0.2)
            circle.move_to(center)
            angle = freq * t_value + phase
            end_point = center + np.array([
                radius * np.cos(angle),
                radius * np.sin(angle),
                0.0,
            ])
            vector = Line(center, end_point, color=PRIMARY_COLOR, stroke_width=2.4)
            vector.add_tip(tip_length=0.12, tip_width=0.12)
            group.add(circle, vector)
            center = end_point

        dot = Dot(center, color=ACCENT_COLOR, radius=0.05)
        group.add(dot)
        return group

    def _build_wave_path_from_trackers(
        self,
        axes: Axes,
        freq_trackers: list[ValueTracker],
        amp_trackers: list[ValueTracker],
        t_value: float,
    ) -> VMobject:
        samples = 240
        max_t = max(0.01, t_value)
        points = []
        for idx in range(samples):
            u = max_t * idx / (samples - 1)
            y = sum_wave_from_trackers(u, freq_trackers, amp_trackers)
            points.append(axes.c2p(u, 0.9 * y))
        path = VMobject()
        path.set_points_smoothly(points)
        path.set_stroke(color=ACCENT_COLOR, width=4)
        return path

    def _build_overview_from_trackers(
        self,
        freq_trackers: list[ValueTracker],
        amp_trackers: list[ValueTracker],
        t_value: float,
        title: Text,
    ) -> VGroup:
        badges = VGroup()
        for freq_tracker, amp_tracker in zip(freq_trackers, amp_trackers):
            freq = freq_tracker.get_value()
            amp = amp_tracker.get_value()
            phase = 0 if amp >= 0 else PI
            radius = abs(amp) * EPICYCLE_SCALE
            circle = Circle(radius=radius, color=AXIS_COLOR, stroke_width=1.2)
            circle.set_opacity(0.2)
            angle = freq * t_value + phase
            end_point = np.array([
                radius * np.cos(angle),
                radius * np.sin(angle),
                0.0,
            ])
            arrow = Line(ORIGIN, end_point, color=PRIMARY_COLOR, stroke_width=2.4)
            if radius > 0.02:
                arrow.add_tip(tip_length=0.12, tip_width=0.12)
            omega_label = Text(
                f"ω={harmonic_label(int(round(freq)))}",
                font_size=Typography.SMALL_LABEL,
                color=WHITE,
            )
            omega_label.next_to(circle, DOWN, buff=0.08)
            badge = VGroup(circle, arrow, omega_label)
            if radius <= 0.02:
                dot = Dot(ORIGIN, color=PRIMARY_COLOR, radius=0.03)
                badge.add(dot)
            badges.add(badge)

        badges.arrange(RIGHT, buff=0.45)
        badges.next_to(title, DOWN, buff=0.35)
        return badges

    @staticmethod
    def _build_harmonic_transition(
        freq_trackers: list[ValueTracker],
        amp_trackers: list[ValueTracker],
        harmonics: list[tuple[int, float]],
    ) -> list:
        animations = []
        for freq_tracker, amp_tracker, (freq, amp) in zip(freq_trackers, amp_trackers, harmonics):
            animations.append(freq_tracker.animate.set_value(freq))
            animations.append(amp_tracker.animate.set_value(amp))
        return animations
