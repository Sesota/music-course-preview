"""
Video DSL - Declarative video content system for Manim animations.

This package provides a type-safe, declarative way to define video content
that generates Manim animation code.
"""

from .audio_utils import PatternAudioRequest
from .models import Video, Scene as _BaseScene, Visual, Audio, AudioPlayback
from .actions import Write, Create, FadeIn, FadeOut, Animate
from .components import (
    Component,
    Title,
    Subtitle,
    LabelText,
    FixedLabelText,
    FixedMathTex,
    PatternText,
    PatternBreakdown,
    MiniNotationComparison,
    BeatStrip,
    BeatSymbols,
    BeatPlayback,
    CycleDivisionBar,
    HitTimeline,
    HitPlayback,
    LayerRow,
    TimelineShiftArrows,
    Metronome,
    MetronomeSwing,
    LinearTimeline,
    CircularReferenceView,
    LayerDots,
    LayerLabels,
    LayerDotReveal,
    RadialDotReveal,
    MorphTransition,
    PlayheadSweep,
    SideBySideComparison,
    ScaleReference,
    BeforeAfterAudioBanner,
    FrequencySpectrumSweep,
    WaveformClippingDemo,
    WaveformPanel,
    SpiralGuideCircle,
    SpiralNoteLabels2D,
    SpiralRig,
    CameraMove,
    RoomSpec,
    RoomRippleComparison,
    CycleClockFace,
    ClockHand,
    ClockHandRotation,
    CycleCounter,
    CycleRotationLoop,
    CpsAnnotation,
    # Lesson 02 components
    PianoRoll,
    NoteNumberLine,
    ScaleGrid,
    WaveformAutomation,
    CodeBlock,
    BeatGrid,
    FrequencySpectrum,
    LayerStack,
    SignalTimeline,
    ProbabilityGrid,
    ParameterGraph,
    CompositionView,
    # Sound visualization components
    OscilloscopeView,
    EpicycleWaveDemo,
    HarmonicStackWaveDemo,
    WaveformFFTDemo,
    ADSREnvelope,
    LowPassFilterView,
    # Animated sound components
    LiveOscilloscope,
    ADSRWaveMultiplication,
    PercussiveVsPadComparison,
)
from contextlib import contextmanager

from .runtime import DeclarativeScene, DeclarativeThreeDScene
from manim import Create as ManimCreate
from manim import FadeIn as ManimFadeIn
from manim import FadeOut as ManimFadeOut
from manim import Write as ManimWrite
from manim import LaggedStart
from manim import linear
from manim.mobject.mobject import Mobject


class Scene(_BaseScene):
    """Scene model.

    Default to fading out between scenes unless a spec explicitly opts out.
    """

    def __init__(self, **data):
        transitions = data.get("transitions")
        if transitions is None:
            data["transitions"] = {"out": True}
        elif "out" not in transitions:
            data["transitions"] = {"out": True, **transitions}
        super().__init__(**data)


if not getattr(DeclarativeScene, "_voiceover_context_compat_patched", False):
    _orig_voiceover_context = DeclarativeScene._voiceover_context

    def _voiceover_context_compat(self, *args, **kwargs):
        result = _orig_voiceover_context(self, *args, **kwargs)
        if hasattr(result, "__enter__") and hasattr(result, "__exit__"):
            return result

        @contextmanager
        def _generator_cm():
            try:
                tracker = next(result)
            except StopIteration:
                tracker = None
            try:
                yield tracker
            finally:
                try:
                    next(result)
                except StopIteration:
                    pass

        return _generator_cm()

    DeclarativeScene._voiceover_context = _voiceover_context_compat
    DeclarativeScene._voiceover_context_compat_patched = True


if not hasattr(DeclarativeScene, "register_ref"):
    def _register_ref(self, name: str, mobject: Mobject):
        self._component_refs[name] = mobject

    DeclarativeScene.register_ref = _register_ref


if not hasattr(DeclarativeScene, "get_ref"):
    def _get_ref(self, name: str) -> Mobject:
        if name not in self._component_refs:
            raise KeyError(f"Unknown component reference '{name}'")
        return self._component_refs[name]

    DeclarativeScene.get_ref = _get_ref


if not hasattr(DeclarativeScene, "_resolve_target"):
    def _resolve_target(self, target):
        if isinstance(target, Mobject):
            return target
        if isinstance(target, str):
            return self.get_ref(target)
        if isinstance(target, Component):
            built = target.build(self)
            if target.ref_name:
                self.register_ref(target.ref_name, built)
            return built
        raise TypeError(f"Unsupported target type: {type(target)}")

    DeclarativeScene._resolve_target = _resolve_target


if not hasattr(DeclarativeScene, "_execute_visual"):
    def _execute_visual(self, visual):
        run_time = getattr(visual, "duration", None) or 1.0

        if isinstance(visual, Write):
            target = self._resolve_target(visual.target)
            if hasattr(self, "_apply_auto_layout"):
                self._apply_auto_layout(target)
            self.play(ManimWrite(target), run_time=run_time)
            return run_time

        if isinstance(visual, FadeIn):
            target = self._resolve_target(visual.target)
            self.play(ManimFadeIn(target), run_time=run_time)
            return run_time

        if isinstance(visual, FadeOut):
            target = self._resolve_target(visual.target)
            self.play(ManimFadeOut(target), run_time=run_time)
            return run_time

        if isinstance(visual, Create):
            target = self._resolve_target(visual.target)
            create_run_time = run_time
            if isinstance(getattr(visual, "target", None), ADSREnvelope):
                # Draw the envelope progressively (avoid VGroup pop-in),
                # then "arm" the looping dot/scope so it starts at Attack.
                bg = getattr(target, "_adsr_bg", None)
                lines = list(getattr(target, "_adsr_lines", []) or [])
                labels = list(getattr(target, "_adsr_labels", []) or [])
                scope = getattr(target, "_adsr_scope", None)
                wave = getattr(target, "_adsr_wave", None)
                dot = getattr(target, "_adsr_dot", None)
                timebase = getattr(target, "_adsr_timebase", None)

                spent = 0.0
                if bg is not None:
                    bg_time = min(0.25, create_run_time * 0.2)
                    self.play(ManimFadeIn(bg), run_time=bg_time)
                    spent += bg_time

                if lines:
                    lines_time = max(min(create_run_time - spent, create_run_time * 0.55), 0.4)
                    self.play(
                        LaggedStart(*[ManimCreate(line, rate_func=linear) for line in lines], lag_ratio=0.15),
                        run_time=lines_time,
                    )
                    spent += lines_time

                if scope is not None:
                    scope_time = min(max(create_run_time - spent, 0.15), create_run_time * 0.15)
                    self.play(ManimCreate(scope), run_time=scope_time)
                    spent += scope_time

                # Reset timebase AFTER drawing completes so dot begins at Attack.
                if isinstance(timebase, dict):
                    timebase["t0"] = self.time

                if wave is not None or dot is not None:
                    anims = []
                    if wave is not None:
                        anims.append(ManimFadeIn(wave))
                    if dot is not None:
                        anims.append(ManimFadeIn(dot))
                    if anims:
                        wd_time = min(max(create_run_time - spent, 0.2), create_run_time * 0.2)
                        self.play(*anims, run_time=wd_time)
                        spent += wd_time

                remaining = max(create_run_time - spent, 0.1)
                if labels:
                    self.play(ManimFadeIn(*labels), run_time=remaining)
                else:
                    self.wait(remaining)

                return create_run_time
            if isinstance(getattr(visual, "target", None), WaveformPanel):
                # Avoid Create(VGroup(...)) which reveals submobjects in chunks (looks like pop-in).
                # Draw only the curve with Create(..., rate_func=linear) and fade in the rest.
                panel = getattr(visual, "target", None)
                try:
                    x_start, x_end, _ = panel.x_range  # type: ignore[attr-defined]
                    span = float(x_end) - float(x_start)
                    dominant = max(float(panel.freq), float(getattr(panel, "freq2", panel.freq) or panel.freq))  # type: ignore[attr-defined]
                    cycles = max(1.0, span * dominant)
                    # Rough heuristic: ~0.4s per cycle for smooth draw at 30fps.
                    create_run_time = max(run_time, min(8.0, max(3.5, cycles * 0.4)))
                except Exception:
                    create_run_time = max(run_time, 3.5)
                if hasattr(target, "submobjects") and len(target.submobjects) > 1:
                    curve = target.submobjects[0]
                    background = target.submobjects[1:]
                    bg_time = min(0.35, create_run_time * 0.2)
                    self.play(ManimFadeIn(*background), run_time=bg_time)
                    self.play(
                        ManimCreate(curve, rate_func=linear),
                        run_time=max(0.1, create_run_time - bg_time),
                    )
                else:
                    self.play(ManimCreate(target, rate_func=linear), run_time=create_run_time)
            else:
                self.play(ManimCreate(target), run_time=create_run_time)
            return create_run_time

        if isinstance(visual, Animate):
            target = visual.target
            if isinstance(target, Component):
                target.animate(self, run_time=run_time, params=getattr(visual, "params", None) or {})
                return run_time
            raise TypeError("Animate visuals require a Component target")

        raise TypeError(f"Unsupported visual type: {type(visual)}")

    DeclarativeScene._execute_visual = _execute_visual

if not getattr(DeclarativeScene, "_lesson02_adsr_skip_scope_scene_patched", False):
    _orig_render_scene = DeclarativeScene._render_scene

    def _render_scene_skip_adsr_scope(self, scene):  # pragma: no cover - executed by Manim
        # lesson02_adsr_dsl embeds the oscilloscope into adsr_intro; skip the separate scene.
        if (
            getattr(getattr(self, "video", None), "title", "")
            == "Lesson 02 · Sound Lab · ADSR: The Shape of Sound"
            and getattr(scene, "name", "") == "adsr_oscilloscope"
        ):
            return
        return _orig_render_scene(self, scene)

    DeclarativeScene._render_scene = _render_scene_skip_adsr_scope
    DeclarativeScene._lesson02_adsr_skip_scope_scene_patched = True

__all__ = [
    "Video",
    "Scene",
    "Visual",
    "Audio",
    "AudioPlayback",
    "Write",
    "Create",
    "FadeIn",
    "FadeOut",
    "Animate",
    "Component",
    "Title",
    "Subtitle",
    "LabelText",
    "FixedLabelText",
    "FixedMathTex",
    "PatternText",
    "PatternBreakdown",
    "MiniNotationComparison",
    "BeatStrip",
    "BeatSymbols",
    "BeatPlayback",
    "CycleDivisionBar",
    "HitTimeline",
    "HitPlayback",
    "LayerRow",
    "TimelineShiftArrows",
    "Metronome",
    "MetronomeSwing",
    "LinearTimeline",
    "CircularReferenceView",
    "LayerDots",
    "LayerLabels",
    "LayerDotReveal",
    "RadialDotReveal",
    "MorphTransition",
    "PlayheadSweep",
    "SideBySideComparison",
    "ScaleReference",
    "BeforeAfterAudioBanner",
    "FrequencySpectrumSweep",
    "WaveformClippingDemo",
    "WaveformPanel",
    "SpiralGuideCircle",
    "SpiralNoteLabels2D",
    "SpiralRig",
    "CameraMove",
    "RoomSpec",
    "RoomRippleComparison",
    "CycleClockFace",
    "ClockHand",
    "ClockHandRotation",
    "CycleCounter",
    "CycleRotationLoop",
    "CpsAnnotation",
    # Lesson 02 components
    "PianoRoll",
    "NoteNumberLine",
    "ScaleGrid",
    "WaveformAutomation",
    "CodeBlock",
    "BeatGrid",
    "FrequencySpectrum",
    "LayerStack",
    "SignalTimeline",
    "ProbabilityGrid",
    "ParameterGraph",
    "CompositionView",
    # Sound visualization components
    "OscilloscopeView",
    "EpicycleWaveDemo",
    "HarmonicStackWaveDemo",
    "WaveformFFTDemo",
    "ADSREnvelope",
    "LowPassFilterView",
    # Animated sound components
    "LiveOscilloscope",
    "ADSRWaveMultiplication",
    "PercussiveVsPadComparison",
    "DeclarativeScene",
    "DeclarativeThreeDScene",
    "PatternAudioRequest",
]
