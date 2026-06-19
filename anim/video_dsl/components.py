"""Runtime component implementations for the declarative video DSL."""

import colorsys
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, List, Literal, Optional, Sequence, Tuple, Union

import numpy as np

from anim.animation_constants import (
    AudioLevels,
    CycleClockLayout,
    MorphView,
    ReferencePattern,
    Typography,
)
from manim import (
    AnimationGroup,
    Arrow,
    Arc,
    Axes,
    BOLD,
    Code,
    Circle,
    Create,
    DashedLine,
    DL,
    DR,
    DOWN,
    Dot,
    Dot3D,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    LaggedStart,
    LEFT,
    Line,
    MathTex,
    ORIGIN,
    ParametricFunction,
    PI,
    Rectangle,
    RIGHT,
    Succession,
    TAU,
    Text,
    UL,
    UR,
    UP,
    VGroup,
    VMobject,
    Wait,
    linear,
    smooth,
    Rotate,
    Transform,
    UpdateFromAlphaFunc,
    ValueTracker,
    WHITE,
    always_redraw,
)
from manim.mobject.mobject import Mobject
from pydantic import BaseModel, Field

from anim.pattern_utils import (
    PatternParser,
    PatternMetadata,
    ReferencePatternVisualizer,
    extract_pattern_metadata,
)
from anim.manim_utils import ClockHelpers, Colors, VoiceoverHelpers
from anim.reference_scene_utils import (
    animate_dots_by_layer,
    get_pattern_audio_path,
    group_dots_by_layer,
    group_dots_by_radius,
)
from anim.tuning_helpers import (
    WaveformHelpers,
    SpiralGeometry,
    FIFTHS_ORDER,
    PURE_COLOR,
    ET_COLOR,
    NOTE_COLOR,
    COMMA_COLOR,
)
from .audio_utils import PatternAudioRequest, require_cached_audio
from .reference_pattern_utils import (
    build_linear_timeline,
    resolve_radii,
    wrap_timeline_into_circle,
)

if TYPE_CHECKING:  # pragma: no cover - typing helper only
    from .runtime import DeclarativeScene


_POSITION_MAP = {
    "UP": UP,
    "DOWN": DOWN,
    "LEFT": LEFT,
    "RIGHT": RIGHT,
    "UL": UL,
    "UR": UR,
    "DL": DL,
    "DR": DR,
}


class Component(BaseModel):
    """Base class for declarative components rendered at runtime."""

    ref_name: Optional[str] = None
    color: str = str(Colors.HIGHLIGHT)
    buff: float = 0.5
    position: Optional[str] = None
    layout_role: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True

    def build(self, scene: "DeclarativeScene") -> Mobject:
        raise NotImplementedError

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        raise NotImplementedError

    def to_manim_code(self) -> str:  # pragma: no cover - compatibility shim
        raise NotImplementedError

    def audio_requirements(self) -> List["PatternAudioRequest"]:
        """Return any pattern audio stems required by this component."""

        return []


class Title(Component):
    """Title text component."""

    layout_role: str = "header"
    text: str
    font_size: int = Typography.SECTION
    color: str = "WHITE"
    weight: Optional[str] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        weight = BOLD if self.weight == "bold" else self.weight
        kwargs = {
            "text": self.text,
            "font_size": self.font_size,
            "color": self.color,
        }
        if weight:
            kwargs["weight"] = weight
        text = Text(**kwargs)
        if self.position:
            direction = _POSITION_MAP.get(self.position)
            if direction is None:
                raise ValueError(
                    f"Unsupported position '{self.position}' for Title component"
                )
            text.to_edge(direction, buff=self.buff)
            text._auto_layout_enabled = False
        else:
            text._auto_layout_enabled = True
        return text


class Subtitle(Component):
    """Subtitle text component."""

    layout_role: str = "header"
    text: str
    font: str = "Monospace"
    font_size: int = Typography.SUBTITLE
    color: str = "#AAAAAA"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        subtitle = Text(
            self.text,
            font=self.font,
            font_size=self.font_size,
            color=self.color,
        )
        if self.position:
            direction = _POSITION_MAP.get(self.position)
            if direction is None:
                raise ValueError(
                    f"Unsupported position '{self.position}' for Subtitle component"
                )
            subtitle.to_edge(direction, buff=self.buff)
            subtitle._auto_layout_enabled = False
        else:
            subtitle._auto_layout_enabled = True
        return subtitle


class LabelText(Component):
    """Generic text label component with optional positioning."""

    text: str
    font: Optional[str] = None
    font_size: int = Typography.LABEL
    color: str = "WHITE"
    position: Optional[str] = None
    shift: Optional[Tuple[float, float, float]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        kwargs = {
            "text": self.text,
            "font_size": self.font_size,
            "color": self.color,
        }
        if self.font:
            kwargs["font"] = self.font
        label = Text(**kwargs)
        if self.position:
            direction = _POSITION_MAP.get(self.position)
            if direction is None:
                raise ValueError(
                    f"Unsupported position '{self.position}' for LabelText component"
                )
            label.to_edge(direction, buff=self.buff)
            label._auto_layout_enabled = False
        if self.shift:
            label.shift(np.array(self.shift))
            label._auto_layout_enabled = False
        if not self.position and not self.shift:
            label._auto_layout_enabled = True
        return label


class FixedLabelText(LabelText):
    """Text label fixed to the camera frame (3D scenes)."""

    def build(self, scene: "DeclarativeScene") -> Mobject:
        label = super().build(scene)
        setattr(label, "_fixed_in_frame", True)
        return label


class FixedMathTex(Component):
    """MathTeX label fixed to the camera frame (3D scenes)."""

    text: str
    font_size: int = Typography.LABEL
    color: str = "WHITE"
    position: Optional[str] = None
    shift: Optional[Tuple[float, float, float]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        label = MathTex(self.text, font_size=self.font_size, color=self.color)
        if self.position:
            direction = _POSITION_MAP.get(self.position)
            if direction is None:
                raise ValueError(
                    f"Unsupported position '{self.position}' for FixedMathTex component"
                )
            label.to_edge(direction, buff=self.buff)
            label._auto_layout_enabled = False
        if self.shift:
            label.shift(np.array(self.shift))
            label._auto_layout_enabled = False
        setattr(label, "_fixed_in_frame", True)
        return label


class PatternText(Component):
    """Monospaced pattern snippet for Strudel mini-notation examples."""

    layout_role: str = "main"
    text: str
    font_size: int = 40
    font: str = "Monospace"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        snippet = Text(
            self.text,
            font_size=self.font_size,
            color=self.color,
            font=self.font,
        )
        position = (self.position or "UR").upper()
        if position == "DOWN":
            position = "UR"
        direction = _POSITION_MAP.get(position)
        if direction is None:
            raise ValueError(
                f"Unsupported position '{self.position}' for PatternText component"
            )
        if position in {"UL", "UR", "DL", "DR"}:
            snippet.to_corner(direction, buff=self.buff)
        else:
            snippet.to_edge(direction, buff=self.buff)
        if self.ref_name:
            scene.register_ref(self.ref_name, snippet)
        return snippet


class PatternBreakdownItem(BaseModel):
    text: str
    label: Optional[str] = None
    color: str = "WHITE"
    weight: Optional[str] = None
    monospace: bool = False


class PatternBreakdown(Component):
    """Break a pattern into labeled chunks (sound, operator, count, etc.)."""

    layout_role: str = "main"
    items: Sequence[PatternBreakdownItem]
    font_size: int = 36
    label_font_size: int = 22
    spacing: float = 0.4

    def build(self, scene: "DeclarativeScene") -> Mobject:
        groups = VGroup()
        for item in self.items:
            text_kwargs = {
                "font_size": self.font_size,
                "color": item.color,
            }
            weight = BOLD if item.weight == "bold" else item.weight
            if weight:
                text_kwargs["weight"] = weight
            if item.monospace:
                text_kwargs["font"] = "Monospace"
            text = Text(item.text, **text_kwargs)
            if item.label:
                label = Text(
                    item.label, font_size=self.label_font_size, color=Colors.NEUTRAL
                )
                label.next_to(text, DOWN, buff=0.25)
                group = VGroup(text, label)
            else:
                group = VGroup(text)
            groups.add(group)

        groups.arrange(RIGHT, buff=self.spacing)
        if self.ref_name:
            scene.register_ref(self.ref_name, groups)
        return groups


class MiniNotationComparisonItem(BaseModel):
    pattern: str
    events: int
    color: str = "WHITE"


class MiniNotationComparison(Component):
    """Display multiple pattern variations with dot counts."""

    items: Sequence[MiniNotationComparisonItem]
    font_size: int = 28
    dot_color: str = str(Colors.CYCLE)
    dot_radius: float = 0.07
    row_spacing: float = 0.6

    def build(self, scene: "DeclarativeScene") -> Mobject:
        rows = VGroup()
        for item in self.items:
            pattern_text = Text(
                f'"{item.pattern}"',
                font_size=self.font_size,
                color=item.color,
                font="Monospace",
            )
            dots = VGroup(
                *[
                    Dot(radius=self.dot_radius, color=self.dot_color)
                    for _ in range(max(1, item.events))
                ]
            ).arrange(RIGHT, buff=0.15)
            dots.next_to(pattern_text, RIGHT, buff=0.4)
            row = VGroup(pattern_text, dots)
            rows.add(row)

        rows.arrange(DOWN, buff=self.row_spacing, aligned_edge=LEFT)
        if self.ref_name:
            scene.register_ref(self.ref_name, rows)
        return rows


class BeatStrip(Component):
    """Horizontal beat line with evenly spaced centers and optional labels."""

    width: float = 10.0
    beats: int = 4
    color: str = "WHITE"
    marker_color: str = str(Colors.NEUTRAL)
    label_prefix: str = "Beat"
    show_labels: bool = True

    def build(self, scene: "DeclarativeScene") -> Mobject:
        line = Line(
            LEFT * self.width / 2,
            RIGHT * self.width / 2,
            color=self.color,
            stroke_width=3,
        )
        markers = VGroup()
        labels = VGroup()
        beat_centers: List[np.ndarray] = []

        for idx in range(self.beats):
            fraction = (idx + 0.5) / self.beats
            center = line.point_from_proportion(fraction)
            beat_centers.append(center)

            marker_pos = line.point_from_proportion(idx / self.beats)
            marker = Line(
                UP * 0.25, DOWN * 0.25, color=self.marker_color, stroke_width=3
            ).move_to(marker_pos)
            markers.add(marker)
            if self.show_labels:
                label = Text(
                    f"{self.label_prefix} {idx + 1}",
                    font_size=20,
                    color=self.marker_color,
                )
                label.next_to(marker, DOWN, buff=0.25)
                labels.add(label)

        group = VGroup(line, markers, labels)
        if self.position:
            direction = _POSITION_MAP.get(self.position)
            if direction is None:
                raise ValueError(
                    f"Unsupported position '{self.position}' for BeatStrip component"
                )
            group.shift(direction * self.buff)

        group.beat_centers = beat_centers
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group


class BeatSymbolSpec(BaseModel):
    label: str
    kind: Literal["sound", "rest"] = "sound"
    color: str = str(Colors.SUCCESS)


class BeatSymbols(Component):
    """Place per-beat symbols (sounds vs rests) above a beat strip."""

    strip_ref: str
    symbols: Sequence[BeatSymbolSpec]
    sound_radius: float = 0.14
    rest_text: str = "∅"
    vertical_offset: float = 1.0

    def build(self, scene: "DeclarativeScene") -> Mobject:
        strip = scene.get_ref(self.strip_ref)
        try:
            beat_centers: List[np.ndarray] = strip.beat_centers
        except AttributeError:
            raise ValueError("BeatStrip reference does not expose beat_centers")
        if len(beat_centers) < len(self.symbols):
            raise ValueError("Not enough beat centers for provided symbols")

        groups = VGroup()
        symbol_groups: List[Mobject] = []
        for center, spec in zip(beat_centers, self.symbols):
            target = center + UP * self.vertical_offset
            if spec.kind == "rest":
                symbol = Text(self.rest_text, font_size=40, color=Colors.ERROR)
                symbol.move_to(target)
            else:
                dot = Dot(point=target, radius=self.sound_radius, color=spec.color)
                label = Text(
                    spec.label.upper(), font_size=20, color=spec.color, weight=BOLD
                )
                label.next_to(dot, UP, buff=0.15)
                symbol = VGroup(dot, label)
            groups.add(symbol)
            symbol_groups.append(symbol)

        groups.symbol_groups = symbol_groups
        groups.symbol_specs = list(self.symbols)
        if self.ref_name:
            scene.register_ref(self.ref_name, groups)
        return groups


class BeatPlayback(Component):
    """Animate an indicator across beats, highlighting sounds vs rests."""

    action: Literal["create", "play"] = "create"
    strip_ref: str
    symbols_ref: Optional[str] = None
    indicator_height: float = 1.3
    cycles: int = 1
    beat_duration: float = 0.5
    sound_scale: float = 1.5
    rest_dim_opacity: float = 0.3

    def build(self, scene: "DeclarativeScene") -> Mobject:
        if self.action != "create":
            raise RuntimeError("BeatPlayback can only be built in create mode")
        strip = scene.get_ref(self.strip_ref)
        try:
            beat_centers: List[np.ndarray] = strip.beat_centers
        except AttributeError:
            raise ValueError("Beat strip does not expose beat centers")

        indicator = Line(
            UP * self.indicator_height,
            DOWN * self.indicator_height,
            color=self.color,
            stroke_width=5,
        )
        indicator.move_to(beat_centers[0])
        if self.ref_name:
            scene.register_ref(self.ref_name, indicator)
        return indicator

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if self.action != "play":
            raise RuntimeError("BeatPlayback must be in play mode to animate")

        if not self.ref_name:
            raise ValueError(
                "BeatPlayback sweep mode requires ref_name to reference the indicator"
            )

        indicator = scene.get_ref(self.ref_name)
        strip = scene.get_ref(self.strip_ref)
        try:
            beat_centers: List[np.ndarray] = strip.beat_centers
        except AttributeError:
            raise ValueError("BeatStrip reference does not expose beat_centers")
        if not beat_centers:
            return

        beat_duration = self.beat_duration
        total_beats = len(beat_centers) * max(1, self.cycles)
        if run_time > 0:
            beat_duration = max(run_time / total_beats, 0.1)

        symbol_group = scene.get_ref(self.symbols_ref) if self.symbols_ref else None
        if symbol_group is None:
            symbol_specs = []
            symbol_mobs = []
        else:
            try:
                symbol_specs = symbol_group.symbol_specs
                symbol_mobs = symbol_group.symbol_groups
            except AttributeError:
                raise ValueError("Symbol group does not expose expected attributes")

        for _ in range(self.cycles):
            for idx, center in enumerate(beat_centers):
                scene.play(
                    indicator.animate.move_to(center),
                    run_time=beat_duration,
                    rate_func=linear,
                )

                if not symbol_group or idx >= len(symbol_mobs):
                    continue

                symbol = symbol_mobs[idx]
                spec = symbol_specs[idx]
                if spec.kind == "sound":
                    scene.play(
                        symbol.animate.scale(self.sound_scale),
                        run_time=beat_duration * 0.4,
                    )
                    scene.play(
                        symbol.animate.scale(1 / self.sound_scale),
                        run_time=beat_duration * 0.2,
                    )
                else:
                    scene.play(
                        symbol.animate.set_opacity(self.rest_dim_opacity),
                        run_time=beat_duration * 0.4,
                    )
                    scene.play(
                        symbol.animate.set_opacity(1.0), run_time=beat_duration * 0.2
                    )


class HitTimeline(Component):
    """Timeline with evenly spaced hits and optional per-hit offsets."""

    divisions: int = 8
    width: float = 10.0
    color: str = "WHITE"
    stroke_width: float = 3
    dot_color: str = str(Colors.SUCCESS)
    dot_radius: float = 0.12
    offsets: Sequence[float] = ()
    vertical_shift: float = 0.0
    active_indices: Optional[Sequence[int]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        line = Line(
            LEFT * self.width / 2,
            RIGHT * self.width / 2,
            color=self.color,
            stroke_width=self.stroke_width,
        )
        if abs(self.vertical_shift) > 1e-6:
            line.shift(UP * self.vertical_shift)

        dots = VGroup()
        hit_centers: List[np.ndarray] = []
        for idx in range(self.divisions):
            proportion = (idx + 0.5) / self.divisions
            base_position = line.point_from_proportion(proportion)
            offset = self.offsets[idx] if idx < len(self.offsets) else 0.0
            position = base_position + RIGHT * offset
            dot = Dot(point=position, radius=self.dot_radius, color=self.dot_color)
            dot.base_color = self.dot_color
            dots.add(dot)
            hit_centers.append(position)

        group = VGroup(line, dots)
        group.hit_centers = hit_centers
        group.hit_dots = list(dots.submobjects)
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group


class HitPlayback(Component):
    """Animate a playhead across hit centers from a HitTimeline."""

    action: Literal["create", "play"] = "create"
    timeline_ref: str
    indicator_height: float = 0.6
    highlight_scale: float = 1.4
    highlight_color: Optional[str] = str(Colors.HIGHLIGHT)
    reset_color: Optional[str] = None
    durations: Optional[Sequence[float]] = None
    cycles: int = 1

    def build(self, scene: "DeclarativeScene") -> Mobject:
        if self.action != "create":
            raise RuntimeError("HitPlayback can only be built in create mode")

        timeline = scene.get_ref(self.timeline_ref)
        try:
            hit_centers: List[np.ndarray] = timeline.hit_centers
        except AttributeError:
            raise ValueError("HitTimeline reference does not expose hit centers")

        indicator = Line(
            UP * self.indicator_height,
            DOWN * self.indicator_height,
            color=self.color,
            stroke_width=5,
        )
        indicator.move_to(hit_centers[0])
        if self.ref_name:
            scene.register_ref(self.ref_name, indicator)
        return indicator

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if self.action != "play":
            raise RuntimeError("HitPlayback must be in play mode to animate")

        if not self.ref_name:
            raise ValueError(
                "HitPlayback sweep mode requires ref_name to locate the indicator"
            )

        indicator = scene.get_ref(self.ref_name)
        timeline = scene.get_ref(self.timeline_ref)
        try:
            hit_centers: List[np.ndarray] = timeline.hit_centers
        except AttributeError:
            raise ValueError("HitTimeline reference does not expose hit_centers")
        try:
            hit_dots = timeline.hit_dots
        except AttributeError:
            hit_dots = []
        try:
            hit_active_flags = timeline.hit_active_flags
        except AttributeError:
            hit_active_flags = [True] * len(hit_centers)
        if not hit_centers:
            return

        per_hit_durations = list(self.durations) if self.durations else None
        total_hits = len(hit_centers)
        if per_hit_durations is None:
            base_duration = max(
                run_time / max(total_hits * max(1, self.cycles), 1), 0.1
            )
            per_hit_durations = [base_duration] * total_hits
        elif len(per_hit_durations) < total_hits:
            per_hit_durations = list(per_hit_durations) + [per_hit_durations[-1]] * (
                total_hits - len(per_hit_durations)
            )

        for _ in range(self.cycles):
            for idx, center in enumerate(hit_centers):
                duration = per_hit_durations[idx]
                scene.play(
                    indicator.animate.move_to(center),
                    run_time=duration,
                    rate_func=linear,
                )

                if idx >= len(hit_dots) or (
                    idx < len(hit_active_flags) and not hit_active_flags[idx]
                ):
                    continue

                dot = hit_dots[idx]
                try:
                    base_color = dot.base_color
                except AttributeError:
                    base_color = dot.get_color()
                highlight_color = self.highlight_color or base_color
                reset_color = self.reset_color or base_color

                scene.play(
                    dot.animate.scale(self.highlight_scale).set_color(highlight_color),
                    run_time=duration * 0.6,
                )
                scene.play(
                    dot.animate.scale(1 / self.highlight_scale).set_color(reset_color),
                    run_time=duration * 0.3,
                )


class LayerRow(Component):
    """Label + code snippet + mini timeline for explaining stack layers."""

    label: str
    code: str
    color: str = str(Colors.EVENT)
    divisions: int = 4
    active_indices: Optional[Sequence[int]] = None
    width: float = 6.0
    y_offset: float = 0.0
    spacing: float = 0.5

    def build(self, scene: "DeclarativeScene") -> Mobject:
        label = Text(self.label, font_size=28, color=self.color, weight=BOLD)
        code = Text(self.code, font_size=30, color=self.color, font="Monospace")
        timeline = HitTimeline(
            divisions=self.divisions,
            width=self.width,
            dot_color=self.color,
            active_indices=self.active_indices,
        ).build(scene)
        timeline.scale(0.85)
        row = VGroup(label, code, timeline)
        row.arrange(RIGHT, buff=self.spacing, aligned_edge=DOWN)
        if abs(self.y_offset) > 1e-6:
            row.shift(UP * self.y_offset)
        if self.ref_name:
            scene.register_ref(self.ref_name, row)
        return row


class TimelineShiftArrows(Component):
    """Draw arrows that highlight offsets between two hit timelines."""

    source_ref: str
    target_ref: str
    indices: Optional[Sequence[int]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        source = scene.get_ref(self.source_ref)
        target = scene.get_ref(self.target_ref)
        try:
            source_centers: List[np.ndarray] = source.hit_centers
        except AttributeError:
            source_centers = []
        try:
            target_centers: List[np.ndarray] = target.hit_centers
        except AttributeError:
            target_centers = []

        max_len = min(len(source_centers), len(target_centers))
        indices = self.indices or list(range(max_len))
        arrows = VGroup()
        for idx in indices:
            if idx >= max_len:
                continue
            start = source_centers[idx] + DOWN * 0.3
            end = target_centers[idx] + UP * 0.3
            arrow = Arrow(start, end, buff=0.1, stroke_width=3, color=self.color)
            arrows.add(arrow)

        if self.ref_name:
            scene.register_ref(self.ref_name, arrows)
        return arrows


class Metronome(Component):
    """Simple metronome base with swinging arm."""

    arm_length: float = 2.0
    color: str = str(Colors.CYCLE)
    base_color: str = "WHITE"
    vertical_shift: float = -1.5

    def build(self, scene: "DeclarativeScene") -> Mobject:
        arm = Line(ORIGIN, UP * self.arm_length, color=self.color, stroke_width=6)
        arm.add_tip(tip_length=0.2)
        arm.shift(DOWN * (abs(self.vertical_shift)))

        base = Arc(
            radius=0.4, start_angle=PI, angle=PI, color=self.base_color, stroke_width=4
        )
        base.shift(DOWN * (abs(self.vertical_shift)))

        group = VGroup(base, arm)
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
            scene.register_ref(f"{self.ref_name}_arm", arm)
        return group


class MetronomeSwing(Component):
    """Animate a metronome arm swinging at a given CPS."""

    arm_ref: str
    cps: float = 0.9
    swings: int = 4
    angle: float = PI / 6

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError("MetronomeSwing must be used via Animate")

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        arm = scene.get_ref(self.arm_ref)
        half_period = max(1 / (2 * max(self.cps, 0.01)), 0.1)

        for _ in range(self.swings):
            scene.play(
                Rotate(
                    arm,
                    self.angle,
                    about_point=arm.get_start(),
                ),
                run_time=half_period,
            )
            scene.play(
                Rotate(
                    arm,
                    -self.angle,
                    about_point=arm.get_start(),
                ),
                run_time=half_period,
            )


class CycleDivisionBar(Component):
    """Cycle bar split into labeled segments for bracket explanations."""

    segments: Sequence[str]
    width: float = 10.0
    height: float = 0.8
    color: str = "WHITE"
    divider_color: str = str(Colors.HIGHLIGHT)
    label_color: str = str(Colors.HIGHLIGHT)
    top_label: Optional[str] = None
    top_label_color: str = str(Colors.NEUTRAL)

    def build(self, scene: "DeclarativeScene") -> Mobject:
        bar = Rectangle(
            width=self.width, height=self.height, color=self.color, stroke_width=3
        )
        segment_centers: List[np.ndarray] = []
        dividers = VGroup()
        bottom_labels = VGroup()

        for idx in range(1, len(self.segments)):
            fraction = idx / len(self.segments)
            divider = Line(
                UP * self.height / 2,
                DOWN * self.height / 2,
                color=self.divider_color,
                stroke_width=3,
            )
            divider.move_to(bar.get_left() + RIGHT * self.width * fraction)
            dividers.add(divider)

        for idx, segment in enumerate(self.segments):
            fraction = (idx + 0.5) / len(self.segments)
            center = bar.get_left() + RIGHT * self.width * fraction
            segment_centers.append(center)
            label = Text(segment, font_size=22, color=self.label_color)
            label.next_to(center, DOWN, buff=0.4)
            bottom_labels.add(label)

        elements = VGroup(bar, dividers, bottom_labels)
        if self.top_label:
            top = Text(self.top_label, font_size=28, color=self.top_label_color)
            top.next_to(bar, UP, buff=0.6)
            elements.add(top)

        elements.segment_centers = segment_centers
        if self.ref_name:
            scene.register_ref(self.ref_name, elements)
        return elements


class LinearTimeline(Component):
    """Linear timeline visualization component."""

    pattern: str = ReferencePattern.MINI_NOTATION
    width: float = ReferencePattern.TIMELINE_WIDTH
    height: float = ReferencePattern.TIMELINE_HEIGHT

    def build(self, scene: "DeclarativeScene") -> Mobject:
        timeline_group, dots, metadata = build_linear_timeline(
            self.pattern,
            width=self.width,
            height=self.height,
        )

        if dots in timeline_group.submobjects:
            timeline_group.remove(dots)

        events = PatternParser.parse_mini_notation(self.pattern)
        timeline_group.pattern_metadata = metadata
        timeline_group.pattern_events = events
        dots.pattern_metadata = metadata
        dots.pattern_events = events

        if self.ref_name:
            scene.register_ref(f"{self.ref_name}_dots", dots)
        return timeline_group


class CircularReferenceView(Component):
    """Circular visualization using concentric rings and pattern dots."""

    pattern: str = ReferencePattern.MINI_NOTATION
    radii_template: Sequence[float] = ReferencePattern.CIRCULAR_RADII

    def build(self, scene: "DeclarativeScene") -> Mobject:
        metadata = extract_pattern_metadata(self.pattern)
        radii = resolve_radii(tuple(self.radii_template), metadata.layer_count)

        circles, dots = ReferencePatternVisualizer.create_circular_view(
            self.pattern,
            radii=radii,
            metadata=metadata,
        )

        if dots in circles.submobjects:
            circles.remove(dots)

        events = PatternParser.parse_mini_notation(self.pattern)
        circles.pattern_metadata = metadata
        circles.pattern_events = events
        dots.pattern_metadata = metadata
        dots.pattern_events = events
        dots.pattern_radii = radii

        if self.ref_name:
            scene.register_ref(f"{self.ref_name}_dots", dots)
        return circles


class LayerDots(Component):
    """Standalone dot layer for linear timelines."""

    pattern: str = ReferencePattern.MINI_NOTATION
    width: float = ReferencePattern.TIMELINE_WIDTH
    height: float = ReferencePattern.TIMELINE_HEIGHT

    def build(self, scene: "DeclarativeScene") -> Mobject:
        _, dots, _ = build_linear_timeline(
            self.pattern,
            width=self.width,
            height=self.height,
        )
        events = PatternParser.parse_mini_notation(self.pattern)
        dots.pattern_events = events
        return dots


class CycleClockFace(Component):
    """Concentric clock face with beat labels."""

    radius: float = CycleClockLayout.RADIUS
    major_divisions: int = 4
    minor_divisions: int = 12
    label_names: Sequence[str] = ("Beat 1", "Beat 2", "Beat 3", "Beat 4")
    label_radius: float = CycleClockLayout.LABEL_RADIUS
    label_margin: float = 0.2
    label_color: str = str(Colors.BEAT)

    def build(self, scene: "DeclarativeScene") -> Mobject:
        clock, center_dot = ClockHelpers.create_clock(
            radius=self.radius, color=Colors.CYCLE
        )
        major_markers, minor_markers = ClockHelpers.create_clock_markers(
            radius=self.radius,
            num_major=self.major_divisions,
            num_minor=self.minor_divisions,
            major_color=self.label_color,
            minor_color=Colors.NEUTRAL,
        )

        labels = VGroup()
        if self.label_names:
            for idx, name in enumerate(self.label_names):
                angle = idx * (TAU / len(self.label_names))
                direction = np.array(
                    [
                        np.cos(angle + PI / 2),
                        np.sin(angle + PI / 2),
                        0,
                    ]
                )
                label = Text(
                    name, font_size=Typography.SMALL_LABEL, color=self.label_color
                )
                # Offset by the projected half-extent of the text along the radial direction.
                radial_extent = (label.width / 2) * abs(direction[0]) + (
                    label.height / 2
                ) * abs(direction[1])
                radius = self.label_radius + self.label_margin + radial_extent
                label.move_to(direction * radius)
                labels.add(label)

        face = VGroup(clock, center_dot, major_markers)
        if len(minor_markers) > 0:
            face.add(minor_markers)
        if len(labels) > 0:
            face.add(labels)

        if self.ref_name:
            scene.register_ref(self.ref_name, face)
        return face


class ClockHand(Component):
    """Clock hand component for cycle visuals."""

    length: float = CycleClockLayout.HAND_LENGTH
    color: str = str(Colors.EVENT)
    stroke_width: float = 6
    start_angle: float = PI / 2

    def build(self, scene: "DeclarativeScene") -> Mobject:
        hand = ClockHelpers.create_clock_hand(
            length=self.length, color=self.color, stroke_width=self.stroke_width
        )
        if abs(self.start_angle - PI / 2) > 1e-6:
            hand.rotate(self.start_angle - PI / 2, about_point=ORIGIN)
        if self.ref_name:
            scene.register_ref(self.ref_name, hand)
        return hand


class ClockHandRotation(Component):
    """Rotate an existing clock hand around the origin."""

    hand_ref: str
    rotations: float = 1.0
    rate: str = "linear"

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError("ClockHandRotation is animation-only; wrap it in Animate")

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        hand = scene.get_ref(self.hand_ref)
        rate_func = linear if self.rate == "linear" else linear
        scene.play(
            Rotate(
                hand,
                TAU * self.rotations,
                about_point=ORIGIN,
                rate_func=rate_func,
                run_time=run_time,
            )
        )


class CycleCounter(Component):
    """Displays the current cycle number."""

    label_text: str = "Cycle"
    initial_value: int = 1
    color: str = str(Colors.CYCLE)
    corner: str = "UL"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        label = Text(
            f"{self.label_text}:",
            font_size=Typography.EXPLANATION,
            color=self.color,
        )
        value = Text(
            str(self.initial_value),
            font_size=Typography.COUNTER,
            color=self.color,
        )
        group = VGroup(label, value).arrange(RIGHT, buff=0.2)
        direction = _POSITION_MAP.get(self.corner, UL)
        group.to_corner(direction, buff=self.buff)

        group.counter_value = self.initial_value
        group.counter_value_mobject = value
        group.counter_color = self.color

        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group


class CycleRotationLoop(Component):
    """Rotate a hand multiple times and optionally increment a counter."""

    hand_ref: str
    counter_ref: Optional[str] = None
    cycles: int = 3
    cycle_duration: float = 2.0

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError("CycleRotationLoop is animation-only; wrap it in Animate")

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        hand = scene.get_ref(self.hand_ref)
        counter = scene.get_ref(self.counter_ref) if self.counter_ref else None

        for _ in range(self.cycles):
            animations = [
                Rotate(
                    hand,
                    TAU,
                    about_point=ORIGIN,
                    rate_func=linear,
                    run_time=self.cycle_duration,
                )
            ]

            if counter is not None:
                try:
                    value_mobj = counter.counter_value_mobject
                except AttributeError:
                    value_mobj = None
                try:
                    current_value = counter.counter_value
                except AttributeError:
                    current_value = 1
                new_value = current_value + 1
                if value_mobj is not None:
                    try:
                        counter_color = counter.counter_color
                    except AttributeError:
                        counter_color = Colors.CYCLE
                    replacement = Text(
                        str(new_value),
                        font_size=value_mobj.font_size,
                        color=counter_color,
                    ).move_to(value_mobj)
                    animations.append(
                        Transform(
                            value_mobj,
                            replacement,
                            run_time=self.cycle_duration * 0.5,
                        )
                    )
                    counter.counter_value = new_value

            scene.play(
                AnimationGroup(*animations, lag_ratio=0),
                run_time=self.cycle_duration,
            )


class CpsAnnotation(Component):
    """Stacked CPS explanation text."""

    setcps_text: str = "setcps(0.9)"
    cps_text: str = "= 0.9 cycles per second"
    cycle_duration_text: str = "= One cycle every 1.11 seconds"
    position: str = "DOWN"
    offset: Optional[Sequence[float]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        top = Text(
            self.setcps_text, font_size=Typography.COUNTER, color=Colors.HIGHLIGHT
        )
        middle = Text(
            self.cps_text, font_size=Typography.EXPLANATION, color=Colors.NEUTRAL
        )
        bottom = Text(
            self.cycle_duration_text, font_size=Typography.INFO, color=Colors.NEUTRAL
        )
        group = VGroup(top, middle, bottom).arrange(DOWN, buff=0.3)

        position = (self.position or "DOWN").upper()
        direction = _POSITION_MAP.get(position, DOWN)
        if position in {"UL", "UR", "DL", "DR"}:
            group.to_corner(direction, buff=self.buff)
        else:
            group.to_edge(direction, buff=self.buff)

        if self.offset:
            offset = list(self.offset)
            if len(offset) < 3:
                offset = offset + [0.0] * (3 - len(offset))
            group.shift(np.array(offset))

        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group


class LayerLabels(Component):
    position: Optional[str] = None
    """Layer labels positioned to the left of the timeline."""

    pattern: str = ReferencePattern.MINI_NOTATION
    timeline_ref: Optional[str] = None
    width: float = ReferencePattern.TIMELINE_WIDTH
    height: float = ReferencePattern.TIMELINE_HEIGHT

    def build(self, scene: "DeclarativeScene") -> Mobject:
        metadata = None
        if self.timeline_ref:
            try:
                timeline = scene.get_ref(self.timeline_ref)
                try:
                    metadata = timeline.pattern_metadata
                except AttributeError:
                    metadata = None
            except KeyError:
                metadata = None
        metadata = metadata or extract_pattern_metadata(self.pattern)

        labels = VGroup()
        label_texts = ReferencePattern.generate_timeline_labels(metadata)
        colors = ReferencePattern.generate_timeline_colors(metadata.layer_count)
        spacing = self.height / (metadata.layer_count + 1)
        positions = ReferencePattern.generate_timeline_positions(
            metadata.layer_count, spacing
        )

        for text, color, y_pos in zip(label_texts, colors, positions):
            label = Text(text, font_size=Typography.SMALL_LABEL, color=color)
            label.move_to(LEFT * ReferencePattern.TIMELINE_LABEL_X_OFFSET + UP * y_pos)
            labels.add(label)

        if self.ref_name:
            scene.register_ref(self.ref_name, labels)

        return labels


class BaseReveal(Component):
    dots_ref: str
    pattern: str = ReferencePattern.MINI_NOTATION
    play_audio_stems: bool = False
    audio_cps: float = 0.9
    audio_cycles: int = 4
    audio_tail: float = 0.4
    audio_gain: float = AudioLevels.REFERENCE_GAIN
    audio_start_offset: float = 0.0
    audio_fade_out: float = 0.2
    audio_sample_pack: Optional[str] = None
    audio_sequence_mode: Literal["per_layer", "cumulative"] = "per_layer"

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError(
            f"{self.__class__.__name__} is animation-only; wrap it in Animate"
        )

    def audio_requirements(self) -> List[PatternAudioRequest]:
        return self._build_audio_requests()

    def _build_audio_sequences(self, metadata: PatternMetadata) -> List[str]:
        """Return a list of pattern sequences to use for per-layer audio.

        Defaults to per-layer sequences or cumulative sequences based on
        self.audio_sequence_mode. Subclasses may override if needed.
        """
        layers = [layer for layer in (metadata.layer_strings or []) if layer]
        if not layers:
            return [metadata.pattern_text]
        if self.audio_sequence_mode == "cumulative":
            sequences: List[str] = []
            for idx in range(len(layers)):
                sequences.append(", ".join(layers[: idx + 1]))
            return sequences
        return layers

    def _build_audio_requests(self, metadata=None) -> List[PatternAudioRequest]:
        """Build PatternAudioRequest objects for the configured sequences."""
        if not self.play_audio_stems:
            return []
        metadata = metadata or extract_pattern_metadata(self.pattern)
        pattern_sequences = self._build_audio_sequences(metadata)
        self._audio_sequences = pattern_sequences
        requests: List[PatternAudioRequest] = []
        for pattern_text in pattern_sequences:
            requests.append(
                PatternAudioRequest(
                    pattern=pattern_text,
                    cps=self.audio_cps,
                    cycles=self.audio_cycles,
                    tail=self.audio_tail,
                    sample_pack=self.audio_sample_pack,
                )
            )
        return requests

    def _prepare_audio_paths(self, metadata: PatternMetadata) -> List[tuple[str, Optional[str]]]:
        """Resolve pre-rendered audio paths for the provided metadata.

        Raises a RuntimeError when expected stems are missing to guide users to
        preload stems via the CLI.
        """
        requests = self._build_audio_requests(metadata)
        try:
            sequences = self._audio_sequences
        except AttributeError:
            sequences = []
        audio_paths: list[tuple[str, Optional[str]]] = []
        for idx, request in enumerate(requests):
            try:
                audio_paths.append((sequences[idx], str(require_cached_audio(request))))
            except FileNotFoundError as exc:
                raise RuntimeError(
                    "Missing pre-rendered audio stem for reveal component. "
                    "Run video_dsl.cli with --preload-audio to generate stems."
                ) from exc
        return audio_paths

    def _schedule_layer_audio(
        self,
        scene,
        audio_path: Optional[str],
        remaining: float,
        pattern_text: Optional[str] = None,
    ):
        """Schedule a pattern audio asset to play for the remaining duration.

        Returns a context manager from VoiceoverHelpers or None on failure.
        """
        if not audio_path or remaining <= 0:
            return None
        stop_after = max(0.0, remaining)
        try:
            ctx = VoiceoverHelpers.pattern_audio_asset(
                scene,
                audio_path=audio_path,
                gain=self.audio_gain,
                start_after=self.audio_start_offset,
                stop_after=stop_after,
                fade_out=self.audio_fade_out,
            )
            if pattern_text:
                scene.show_debug_audio_info(
                    pattern_text=pattern_text,
                    audio_file=Path(audio_path).name,
                    animate=False,
                )
            return ctx
        except Exception as exc:
            print(f"[BaseReveal] Skipping stem playback for '{audio_path}': {exc}")
            return None

    def _get_layer_groups(self, dots, metadata) -> List[VGroup]:
        """Subclasses must implement to return a sequence of VGroup layer groups."""
        raise NotImplementedError

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        """Generic reveal animate flow that subclasses can specialize via _get_layer_groups.

        Steps:
        - resolve dots and metadata
        - compute layer groups via _get_layer_groups
        - ensure dots added to scene
        - prepare audio assets and schedule per-layer playback
        - call animate_dots_by_layer with optional on_layer_start callback
        """
        dots = scene.get_ref(self.dots_ref)
        try:
            metadata = dots.pattern_metadata
        except AttributeError:
            metadata = extract_pattern_metadata(self.pattern)

        layer_groups = self._get_layer_groups(dots, metadata)

        if dots not in scene.mobjects:
            scene.add(dots)

        audio_assets = self._prepare_audio_paths(metadata) if self.play_audio_stems else []

        with ExitStack() as audio_stack:

            def handle_layer(idx, param, elapsed, total_duration):
                if not audio_assets or idx >= len(audio_assets):
                    return
                remaining = max(total_duration - elapsed, 0.0)
                pattern_text, audio_path = audio_assets[idx]
                if remaining <= 0 or audio_path is None:
                    return
                ctx = self._schedule_layer_audio(scene, audio_path, remaining, pattern_text=pattern_text)
                if ctx is not None:
                    audio_stack.enter_context(ctx)

            animate_dots_by_layer(
                scene,
                layer_groups,
                on_layer_start=handle_layer if audio_assets else None,
            )


class LayerDotReveal(BaseReveal):
    """Sequentially reveal dot layers with friendly animation."""

    height: float = ReferencePattern.TIMELINE_HEIGHT

    def _get_layer_groups(self, dots, metadata) -> List[VGroup]:
        return group_dots_by_layer(dots, self.height, metadata.layer_count)


class RadialDotReveal(BaseReveal):
    """Reveal concentric dot layers for circular views."""

    radii_template: Sequence[float] = ReferencePattern.CIRCULAR_RADII

    def _get_layer_groups(self, dots: "VGroup", metadata: PatternMetadata) -> List[VGroup]:
        # Prefer direct attribute access on a typed VGroup; fall back to computed radii.
        try:
            radii = dots.pattern_radii
        except AttributeError:
            radii = resolve_radii(tuple(self.radii_template), metadata.layer_count)
        return group_dots_by_radius(dots, radii)

    def audio_requirements(self) -> List[PatternAudioRequest]:
        return self._build_audio_requests()


class MorphTransition(Component):
    """Wrap a linear timeline into a circular visualization."""

    pattern: str = ReferencePattern.MINI_NOTATION
    timeline_ref: str = "timeline"
    dots_ref: str = "timeline_dots"
    radii_template: Sequence[float] = MorphView.CIRCULAR_RADII
    timeline_width: float = MorphView.TIMELINE_WIDTH
    timeline_height: float = MorphView.TIMELINE_HEIGHT
    mirror_lines: bool = False
    connection_angle: float = PI / 2

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError("MorphTransition is animation-only")

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        timeline = scene.get_ref(self.timeline_ref)
        dots = scene.get_ref(self.dots_ref)
        try:
            metadata = timeline.pattern_metadata
        except AttributeError:
            metadata = extract_pattern_metadata(self.pattern)
        try:
            events = timeline.pattern_events
        except AttributeError:
            events = PatternParser.parse_mini_notation(self.pattern)
        radii = resolve_radii(tuple(self.radii_template), metadata.layer_count)

        circle_outline, circle_dots = wrap_timeline_into_circle(
            scene,
            pattern_text=self.pattern,
            timeline_width=self.timeline_width,
            timeline_height=self.timeline_height,
            timeline=timeline,
            timeline_dots=dots,
            radii=radii,
            mirror_lines=self.mirror_lines,
            events=events,
            layer_count=metadata.layer_count,
            run_time=run_time,
        )

        circle_outline.pattern_metadata = metadata
        circle_outline.pattern_events = events
        circle_dots.pattern_metadata = metadata
        circle_dots.pattern_events = events
        circle_dots.pattern_radii = radii

        scene.register_ref(self.timeline_ref, circle_outline)
        scene.register_ref(self.dots_ref, circle_dots)
        if self.ref_name:
            scene.register_ref(self.ref_name, circle_outline)
            scene.register_ref(f"{self.ref_name}_dots", circle_dots)


class PlayheadSweep(Component):
    """Create or animate playhead sweeps for linear/circular views."""

    mode: str = "circular"  # "linear" or "circular"
    action: str = "create"  # "create" or "sweep"
    playhead_ref: Optional[str] = None
    timeline_ref: Optional[str] = None
    dots_ref: Optional[str] = None
    pattern: str = ReferencePattern.MINI_NOTATION
    length: float = MorphView.PLAYHEAD_LENGTH
    start_angle: float = PI / 2
    rotations: float = 1.0
    highlight_scale: float = ReferencePattern.CIRCULAR_DOT_HIGHLIGHT_SCALE
    linear_width: float = ReferencePattern.LINEAR_PLAYHEAD_WIDTH
    linear_height: float = ReferencePattern.LINEAR_PLAYHEAD_HEIGHT

    def build(self, scene: "DeclarativeScene") -> Mobject:
        if self.action != "create":
            raise RuntimeError("PlayheadSweep in sweep mode cannot be built directly")

        if self.mode == "linear":
            playhead = ReferencePatternVisualizer.create_playhead(
                width=self.linear_width,
                height=self.linear_height,
            )
        else:
            playhead = ReferencePatternVisualizer.create_circular_playhead(
                length=self.length,
                start_angle=self.start_angle,
            )

        if self.ref_name:
            scene.register_ref(self.ref_name, playhead)
        return playhead

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if self.action != "sweep":
            raise RuntimeError("PlayheadSweep must be in sweep mode to animate")

        playhead_name = self.playhead_ref or self.ref_name
        if not playhead_name:
            raise ValueError(
                "PlayheadSweep sweep mode requires playhead_ref or ref_name"
            )

        playhead = scene.get_ref(playhead_name)
        total_duration = max(run_time, 0.1)

        if self.mode == "linear":
            if not self.timeline_ref:
                raise ValueError("Linear playhead sweep requires timeline_ref")
            timeline = scene.get_ref(self.timeline_ref)
            target_position = timeline.get_right()

            highlight_anims = []
            if self.dots_ref:
                try:
                    dots_group = scene.get_ref(self.dots_ref)
                    try:
                        events = dots_group.pattern_events
                    except AttributeError:
                        events = PatternParser.parse_mini_notation(self.pattern)
                    highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                        dots_group,
                        events,
                        total_duration=total_duration,
                        scale_factor=ReferencePattern.LINEAR_DOT_HIGHLIGHT_SCALE,
                    )
                except KeyError:
                    highlight_anims = []

            playhead_motion = playhead.animate(rate_func=linear).move_to(
                target_position
            )
            scene.play(
                AnimationGroup(
                    playhead_motion,
                    *highlight_anims,
                    lag_ratio=0,
                ),
                run_time=total_duration,
            )
            return

        dots_group = scene.get_ref(self.dots_ref) if self.dots_ref else None
        events = PatternParser.parse_mini_notation(self.pattern)
        highlight_anims = []
        if dots_group is not None:
            highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                dots_group,
                events,
                total_duration=total_duration,
                scale_factor=self.highlight_scale,
            )

        scene.play(
            AnimationGroup(
                Rotate(
                    playhead,
                    TAU * self.rotations,
                    about_point=ORIGIN,
                    rate_func=linear,
                    run_time=total_duration,
                ),
                *highlight_anims,
                lag_ratio=0,
            )
        )


class SideBySideComparison(Component):
    """Animate the linear vs circular comparison view."""

    pattern: str = ReferencePattern.MINI_NOTATION
    circle_ref: Optional[str] = None
    playhead_ref: Optional[str] = None
    dots_ref: Optional[str] = None
    loop_count: int = 1
    loop_pause: float = 0.0
    cleanup_fade_duration: float = MorphView.SIDE_BY_SIDE_CLEANUP_FADE
    intro_fade_duration: float = MorphView.SIDE_BY_SIDE_INTRO_FADE
    playhead_fade_duration: float = MorphView.SIDE_BY_SIDE_PLAYHEAD_FADE

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError("SideBySideComparison is animation-only")

    @property
    def setup_duration(self) -> float:
        total = max(0.0, self.intro_fade_duration) + max(
            0.0, self.playhead_fade_duration
        )
        if self._expects_cleanup:
            total += max(0.0, self.cleanup_fade_duration)
        return total

    @property
    def _expects_cleanup(self) -> bool:
        return any([self.circle_ref, self.playhead_ref, self.dots_ref])

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        metadata = extract_pattern_metadata(self.pattern)
        events = PatternParser.parse_mini_notation(self.pattern)

        fades = []
        if self.circle_ref:
            try:
                fades.append(FadeOut(scene.get_ref(self.circle_ref)))
            except KeyError:
                pass
        if self.playhead_ref:
            try:
                fades.append(FadeOut(scene.get_ref(self.playhead_ref)))
            except KeyError:
                pass
        dots_ref_name = self.dots_ref
        if not dots_ref_name and self.circle_ref:
            dots_ref_name = f"{self.circle_ref}_dots"
        if dots_ref_name:
            try:
                fades.append(FadeOut(scene.get_ref(dots_ref_name)))
            except KeyError:
                pass
        if fades:
            scene.play(*fades, run_time=self.cleanup_fade_duration)

        timeline_left, dots_left = ReferencePatternVisualizer.create_linear_timeline(
            self.pattern,
            width=MorphView.SIDE_BY_SIDE_LINEAR_WIDTH,
            height=MorphView.SIDE_BY_SIDE_LINEAR_HEIGHT,
            metadata=metadata,
        )
        timeline_left.shift(
            LEFT * MorphView.SIDE_BY_SIDE_LINEAR_SHIFT
            + UP * MorphView.SIDE_BY_SIDE_LINEAR_OFFSET
        )

        linear_label = Text("Linear", font_size=Typography.LABEL, color="WHITE")
        linear_label.next_to(timeline_left, UP, buff=0.3)

        side_radii = resolve_radii(
            MorphView.SIDE_BY_SIDE_CIRCULAR_RADII, metadata.layer_count
        )
        circles_right, dots_right = ReferencePatternVisualizer.create_circular_view(
            self.pattern,
            radii=side_radii,
            metadata=metadata,
        )
        connection_angle = PI / 2
        circles_right.rotate(connection_angle - PI / 2, about_point=ORIGIN)
        circles_right.shift(RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT)

        circular_label = Text("Circular", font_size=Typography.LABEL, color="WHITE")
        circular_label.move_to(
            RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT
            + UP * MorphView.SIDE_BY_SIDE_CIRCULAR_LABEL_Y
        )

        scene.play(
            FadeIn(timeline_left),
            FadeIn(linear_label),
            FadeIn(circles_right),
            FadeIn(circular_label),
            run_time=self.intro_fade_duration,
        )

        playhead_left = ReferencePatternVisualizer.create_playhead(
            width=MorphView.SIDE_BY_SIDE_LINEAR_WIDTH,
            height=MorphView.SIDE_BY_SIDE_LINEAR_HEIGHT,
        )
        playhead_left.move_to(timeline_left.get_left())

        playhead_right = ReferencePatternVisualizer.create_circular_playhead(
            length=MorphView.SIDE_BY_SIDE_PLAYHEAD_LENGTH,
            start_angle=connection_angle,
        )
        playhead_right.shift(RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT)
        playhead_right_center = playhead_right.get_start()

        scene.play(
            FadeIn(playhead_left),
            FadeIn(playhead_right),
            run_time=self.playhead_fade_duration,
        )

        loop_count = max(1, int(self.loop_count))
        total_runtime = max(run_time, 0.1)
        loop_duration = total_runtime / loop_count

        left_point = timeline_left.get_left()
        right_point = timeline_left.get_right()
        delta_vector = right_point - left_point

        def update_linear_playhead(mobject, alpha):
            cycles_progress = loop_count * alpha
            fractional = cycles_progress % 1.0
            mobject.move_to(left_point + delta_vector * fractional)

        linear_motion = UpdateFromAlphaFunc(
            playhead_left,
            update_linear_playhead,
            rate_func=linear,
            run_time=total_runtime,
        )

        circular_rotation = Rotate(
            playhead_right,
            TAU * loop_count,
            about_point=playhead_right_center,
            rate_func=linear,
            run_time=total_runtime,
        )

        def build_loop_highlights(dots_group, scale_factor):
            highlights: list = []
            for loop_index in range(loop_count):
                delay = loop_index * loop_duration
                loop_highlights = (
                    ReferencePatternVisualizer.build_dot_highlight_animations(
                        dots_group,
                        events,
                        total_duration=loop_duration,
                        scale_factor=scale_factor,
                    )
                )
                if delay > 0:
                    loop_highlights = [
                        Succession(Wait(delay), anim) for anim in loop_highlights
                    ]
                highlights.extend(loop_highlights)
            return highlights

        linear_highlights = build_loop_highlights(
            dots_left,
            MorphView.LINEAR_HIGHLIGHT_SCALE,
        )
        circular_highlights = build_loop_highlights(
            dots_right,
            MorphView.CIRCULAR_HIGHLIGHT_SCALE,
        )

        scene.play(
            AnimationGroup(
                linear_motion,
                circular_rotation,
                *linear_highlights,
                *circular_highlights,
                lag_ratio=0,
            ),
            run_time=total_runtime,
        )


class ScaleReference(Component):
    """Uniformly scale an existing component reference."""

    target_ref: str
    scale: float = 1.0

    def build(self, scene: "DeclarativeScene") -> Mobject:  # pragma: no cover
        raise RuntimeError("ScaleReference must be used with Animate")

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        target = scene.get_ref(self.target_ref)
        scene.play(target.animate.scale(self.scale), run_time=run_time)


class BeforeAfterAudioBanner(Component):
    """Display a before/after caption row for A/B style demos."""

    before_label: str = "Before"
    after_label: str = "After"
    arrow_text: str = "→"
    before_color: str = str(Colors.NEUTRAL)
    after_color: str = str(Colors.HIGHLIGHT)
    arrow_color: str = str(Colors.NEUTRAL)
    font_size: int = Typography.EXPLANATION
    position: str = "DOWN"
    spacing: float = 0.4
    audio_patterns: Sequence[str] = ()
    audio_cps: float = 0.9
    audio_cycles: int = 4
    audio_tail: float = 0.4
    audio_sample_pack: Optional[str] = None
    audio_pattern_mode: str = "mini"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        before = Text(
            self.before_label, font_size=self.font_size, color=self.before_color
        )
        arrow = Text(self.arrow_text, font_size=self.font_size, color=self.arrow_color)
        after = Text(self.after_label, font_size=self.font_size, color=self.after_color)
        banner = VGroup(before, arrow, after).arrange(RIGHT, buff=self.spacing)

        position = (self.position or "DOWN").upper()
        direction = _POSITION_MAP.get(position, DOWN)
        if position in {"UL", "UR", "DL", "DR"}:
            banner.to_corner(direction, buff=self.buff)
        else:
            banner.to_edge(direction, buff=self.buff)

        if self.ref_name:
            scene.register_ref(self.ref_name, banner)
        return banner

    def audio_requirements(self) -> List[PatternAudioRequest]:
        requests: List[PatternAudioRequest] = []
        for pattern in self.audio_patterns:
            requests.append(
                PatternAudioRequest(
                    pattern=pattern,
                    cps=self.audio_cps,
                    cycles=self.audio_cycles,
                    tail=self.audio_tail,
                    sample_pack=self.audio_sample_pack,
                    mode=self.audio_pattern_mode,
                )
            )
        return requests


class FrequencySpectrumSweep(Component):
    """Low-pass filter visualization that can sweep multiple cutoff values."""

    action: Literal["create", "sweep"] = "create"
    spectrum_ref: Optional[str] = None
    freq_max: int = 20000
    freq_step: int = 5000
    y_max: float = 1.2
    x_length: float = 8.0
    y_length: float = 3.0
    base_color: str = str(Colors.SUCCESS)
    filtered_color: str = str(Colors.EVENT)
    cutoff_color: str = str(Colors.HIGHLIGHT)
    label_color: str = str(Colors.NEUTRAL)
    axis_label_color: str = str(Colors.NEUTRAL)
    cutoff_values: Sequence[int] = (8000,)
    label_texts: Sequence[str] = ("Bright",)
    code_texts: Sequence[str] = ("cutoff(8000)",)
    x_label: str = "Frequency (Hz)"
    y_label: str = "Level"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        if self.action != "create":
            raise RuntimeError(
                "FrequencySpectrumSweep build only supports action='create'"
            )

        axes = Axes(
            x_range=[0, self.freq_max, self.freq_step],
            y_range=[0, self.y_max, 0.5],
            x_length=self.x_length,
            y_length=self.y_length,
            axis_config={
                "color": self.axis_label_color,
                "include_tip": False,
                "include_numbers": False,
            },
        )
        axes.shift(DOWN * 0.3)

        base_curve = axes.plot(
            lambda x: self._spectrum_profile(x, self.freq_max * 1.05),
            x_range=[0, self.freq_max],
            color=self.base_color,
            stroke_width=4,
        )

        cutoff_line = None
        if self.cutoff_values:
            cutoff_line = self._build_cutoff_line(axes, self.cutoff_values[0])

        state_label = Text(
            self.label_texts[0],
            font_size=Typography.INFO,
            color=self.label_color,
        ).next_to(axes, UP, buff=0.4)
        code_label = Text(
            self.code_texts[0],
            font_size=Typography.SMALL_LABEL,
            color=self.label_color,
            font="Monospace",
        ).next_to(state_label, DOWN, buff=0.15)

        x_label = Text(
            self.x_label, font_size=Typography.SMALL_LABEL, color=self.axis_label_color
        )
        x_label.next_to(axes.x_axis, DOWN, buff=0.25)
        y_label = Text(
            self.y_label, font_size=Typography.SMALL_LABEL, color=self.axis_label_color
        )
        y_label.next_to(axes.y_axis, LEFT, buff=0.15)

        parts = [axes, base_curve, state_label, code_label, x_label, y_label]
        if cutoff_line is not None:
            parts.append(cutoff_line)
        spectrum = VGroup(*parts)

        spectrum.spectrum_axes = axes
        spectrum.spectrum_curve = base_curve
        spectrum.cutoff_line = cutoff_line
        spectrum.state_label = state_label
        spectrum.code_label = code_label

        if self.ref_name:
            scene.register_ref(self.ref_name, spectrum)
        return spectrum

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if self.action != "sweep":
            raise RuntimeError("FrequencySpectrumSweep animate requires action='sweep'")
        target_name = self.spectrum_ref or self.ref_name
        if not target_name:
            raise ValueError(
                "FrequencySpectrumSweep sweep mode requires spectrum_ref or ref_name"
            )

        spectrum = scene.get_ref(target_name)
        try:
            axes = spectrum.spectrum_axes
            curve = spectrum.spectrum_curve
        except AttributeError:
            raise ValueError("Spectrum reference missing required parts (spectrum_axes, spectrum_curve)")
        try:
            cutoff_line = spectrum.cutoff_line
        except AttributeError:
            cutoff_line = None
        try:
            state_label = spectrum.state_label
        except AttributeError:
            state_label = None
        try:
            code_label = spectrum.code_label
        except AttributeError:
            code_label = None

        values = list(self.cutoff_values)
        if not values:
            return

        total_steps = len(values)
        step_time = max(run_time / total_steps, 0.1)

        for idx, cutoff in enumerate(values):
            new_curve = axes.plot(
                lambda x, cutoff=cutoff: self._filtered_profile(x, cutoff),
                x_range=[0, self.freq_max],
                color=self.filtered_color,
                stroke_width=4,
            )
            animations = [Transform(curve, new_curve)]

            if cutoff_line is not None:
                new_line = self._build_cutoff_line(axes, cutoff)
                animations.append(Transform(cutoff_line, new_line))

            label_index = min(idx, len(self.label_texts) - 1)
            code_index = min(idx, len(self.code_texts) - 1)

            if state_label is not None:
                new_label = Text(
                    self.label_texts[label_index],
                    font_size=state_label.font_size,
                    color=self.label_color,
                ).move_to(state_label)
                animations.append(Transform(state_label, new_label))

            if code_label is not None:
                new_code = Text(
                    self.code_texts[code_index],
                    font_size=code_label.font_size,
                    color=self.label_color,
                    font="Monospace",
                ).move_to(code_label)
                animations.append(Transform(code_label, new_code))

            scene.play(*animations, run_time=step_time)

    def _build_cutoff_line(self, axes, cutoff):
        cutoff = max(0, min(cutoff, self.freq_max))
        return DashedLine(
            axes.c2p(cutoff, 0),
            axes.c2p(cutoff, self.y_max),
            color=self.cutoff_color,
            stroke_width=3,
        )

    @staticmethod
    def _spectrum_profile(x: float, cutoff: float) -> float:
        if x <= cutoff:
            return 1.0
        return np.exp(-(x - cutoff) / 2000.0)

    @staticmethod
    def _filtered_profile(x: float, cutoff: float) -> float:
        if cutoff <= 0:
            return 0.0
        if x <= cutoff:
            return 1.0
        return np.exp(-(x - cutoff) / 1500.0)


class WaveformClippingDemo(Component):
    """Show how distortion shapes a waveform."""

    action: Literal["create", "morph"] = "create"
    demo_ref: Optional[str] = None
    x_length: float = 8.0
    y_length: float = 3.5
    x_range: Sequence[float] = (0, 4, 1)
    y_range: Sequence[float] = (-1.5, 1.5, 0.5)
    clean_color: str = str(Colors.SUCCESS)
    distorted_color: str = str(Colors.EVENT)
    label_color: str = str(Colors.NEUTRAL)
    shape_values: Sequence[float] = (0.0, 0.2, 0.5, 0.8)
    label_texts: Sequence[str] = ("shape(0)", "shape(0.2)", "shape(0.5)", "shape(0.8)")
    description_texts: Sequence[str] = (
        "Clean",
        "Warm",
        "Grit",
        "Fuzz",
    )

    def build(self, scene: "DeclarativeScene") -> Mobject:
        if self.action != "create":
            raise RuntimeError(
                "WaveformClippingDemo build only supports action='create'"
            )

        axes = Axes(
            x_range=self.x_range,
            y_range=self.y_range,
            x_length=self.x_length,
            y_length=self.y_length,
            axis_config={
                "color": Colors.NEUTRAL,
                "include_tip": False,
                "include_numbers": False,
            },
        )
        axes.shift(DOWN * 0.2)

        base_wave = axes.plot(
            lambda x: np.sin(2 * PI * x),
            x_range=[self.x_range[0], self.x_range[1]],
            color=self.clean_color,
            stroke_width=3,
        )

        label = Text(
            self.description_texts[0], font_size=Typography.INFO, color=self.label_color
        )
        label.next_to(axes, UP, buff=0.4)
        code = Text(
            self.label_texts[0],
            font_size=Typography.SMALL_LABEL,
            color=self.label_color,
            font="Monospace",
        ).next_to(label, DOWN, buff=0.15)

        demo = VGroup(axes, base_wave, label, code)
        demo.wave_axes = axes
        demo.wave_curve = base_wave
        demo.wave_label = label
        demo.wave_code = code

        if self.ref_name:
            scene.register_ref(self.ref_name, demo)
        return demo

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if self.action != "morph":
            raise RuntimeError("WaveformClippingDemo animate requires action='morph'")
        target_name = self.demo_ref or self.ref_name
        if not target_name:
            raise ValueError(
                "WaveformClippingDemo morph mode requires demo_ref or ref_name"
            )

        demo = scene.get_ref(target_name)
        try:
            axes = demo.wave_axes
            curve = demo.wave_curve
        except AttributeError:
            raise ValueError("Demo reference missing required parts (wave_axes, wave_curve)")
        try:
            label = demo.wave_label
        except AttributeError:
            label = None
        try:
            code = demo.wave_code
        except AttributeError:
            code = None

        values = list(self.shape_values)
        if not values:
            return

        step_time = max(run_time / len(values), 0.1)
        for idx, shape in enumerate(values):
            new_curve = axes.plot(
                lambda x, shape=shape: self._distorted_wave(x, shape),
                x_range=[self.x_range[0], self.x_range[1]],
                color=self.distorted_color if shape > 0 else self.clean_color,
                stroke_width=3,
            )
            animations = [Transform(curve, new_curve)]

            label_index = min(idx, len(self.description_texts) - 1)
            code_index = min(idx, len(self.label_texts) - 1)

            if label is not None:
                new_label = Text(
                    self.description_texts[label_index],
                    font_size=label.font_size,
                    color=self.label_color,
                ).move_to(label)
                animations.append(Transform(label, new_label))

            if code is not None:
                new_code = Text(
                    self.label_texts[code_index],
                    font_size=code.font_size,
                    color=self.label_color,
                    font="Monospace",
                ).move_to(code)
                animations.append(Transform(code, new_code))

            scene.play(*animations, run_time=step_time)

    @staticmethod
    def _distorted_wave(x: float, shape: float) -> float:
        base = np.sin(2 * PI * x)
        if shape <= 0:
            return base
        drive = 1 + shape * 6
        return np.tanh(base * drive) * (1 - 0.15 * shape)


class RoomSpec(BaseModel):
    """Room configuration for RoomRippleComparison."""

    label: str
    description: str
    width: float = 3.0
    height: float = 2.0
    color: str = str(Colors.CYCLE)
    ripple_count: int = 3
    ripple_spacing: float = 0.4


class RoomRippleComparison(Component):
    """Compare reverb lengths using rectangular rooms with ripples."""

    action: Literal["create", "animate"] = "create"
    comparison_ref: Optional[str] = None
    rooms: Sequence[RoomSpec] = ()
    spacing: float = 3.5
    ripple_color: str = str(Colors.HIGHLIGHT)
    source_color: str = str(Colors.EVENT)

    def build(self, scene: "DeclarativeScene") -> Mobject:
        if self.action != "create":
            raise RuntimeError(
                "RoomRippleComparison build only supports action='create'"
            )

        specs = list(self.rooms) or [
            RoomSpec(label="room(0.1)", description="Small room", ripple_count=3),
            RoomSpec(
                label="room(0.9)",
                description="Hall",
                width=4.5,
                height=3.2,
                ripple_count=5,
            ),
        ]

        room_groups: List[VGroup] = []
        room_details: List[dict] = []

        for spec in specs:
            rect = Rectangle(
                width=spec.width, height=spec.height, color=spec.color, stroke_width=3
            )
            label = Text(
                spec.label,
                font_size=Typography.SMALL_LABEL,
                color=spec.color,
                font="Monospace",
            )
            label.next_to(rect, DOWN, buff=0.2)
            desc = Text(
                spec.description, font_size=Typography.INFO, color=Colors.NEUTRAL
            )
            desc.next_to(label, DOWN, buff=0.15)
            source = Dot(rect.get_center(), radius=0.08, color=self.source_color)
            group = VGroup(rect, source, label, desc)
            room_groups.append(group)
            room_details.append(
                {
                    "spec": spec,
                    "rect": rect,
                    "source": source,
                }
            )

        container = VGroup(*room_groups)
        container.arrange(RIGHT, buff=self.spacing)

        for detail, group in zip(room_details, room_groups):
            detail["center"] = group[0].get_center()

        container.room_details = room_details

        if self.ref_name:
            scene.register_ref(self.ref_name, container)
        return container

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if self.action != "animate":
            raise RuntimeError("RoomRippleComparison animate requires action='animate'")
        target_name = self.comparison_ref or self.ref_name
        if not target_name:
            raise ValueError(
                "RoomRippleComparison animate requires comparison_ref or ref_name"
            )

        container = scene.get_ref(target_name)
        try:
            room_details = container.room_details
        except AttributeError:
            room_details = []
        if not room_details:
            return

        step_time = max(run_time / len(room_details), 0.4)

        for detail in room_details:
            center = detail.get("center", detail["rect"].get_center())
            spec: RoomSpec = detail["spec"]
            ripples = VGroup()
            for idx in range(max(1, spec.ripple_count)):
                radius = 0.25 + idx * spec.ripple_spacing
                circle = Circle(radius=radius, color=self.ripple_color, stroke_width=2)
                circle.move_to(center)
                ripples.add(circle)

            scene.play(
                LaggedStart(
                    *[GrowFromCenter(circle) for circle in ripples], lag_ratio=0.2
                ),
                run_time=step_time * 0.7,
            )
            scene.play(FadeOut(ripples), run_time=step_time * 0.3)


# ============================================================================
# LESSON 02: MELODIC STORYTELLING COMPONENTS
# ============================================================================


class PianoRoll(Component):
    """Piano roll visualization for melodic patterns.
    
    Shows notes as dots on a time (horizontal) vs pitch (vertical) grid.
    Optionally displays a piano keyboard on the left edge.
    
    Accepts notes in two formats:
    1. List of tuples: [(pitch, start_time, duration), ...]
    2. Separate lists: notes=[pitches], durations=[durations] (start times auto-spaced)
    """
    
    layout_role: str = "main"
    notes: List[Tuple[int, float, float]]  # (pitch, start_time, duration)
    durations: Optional[List[float]] = None  # Used if notes are just integers  
    scale: Optional[str] = None  # For compatibility, not used in rendering
    highlight_color: Optional[str] = None  # For compatibility
    highlight_notes: Optional[List[int]] = None  # For compatibility
    width: float = 10.0
    height: float = 6.0
    time_range: Tuple[float, float] = (0, 4)  # seconds
    pitch_range: Tuple[int, int] = (-12, 12)  # semitones from middle C
    show_piano_keys: bool = True
    show_grid: bool = True
    color_scheme: str = "gradient"  # gradient, layer, velocity
    dot_radius: float = 0.12
    grid_color: str = "#333333"
    grid_opacity: float = 0.3
    playback_highlight: bool = True
    
    def __init__(self, **data):
        """Preprocess notes if they're integers."""
        notes = data.get('notes', [])
        durations = data.get('durations')
        
        # If notes are integers, convert to tuples before validation
        if notes and isinstance(notes[0], int):
            durs = durations if durations else [0.5] * len(notes)
            converted = []
            start_time = 0
            for pitch, dur in zip(notes, durs):
                converted.append((pitch, start_time, dur))
                start_time += dur
            data['notes'] = converted
        
        super().__init__(**data)
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the piano roll with optional piano keyboard."""
        group = VGroup()
        normalized_notes = self._normalize_note_events()
        
        # Create the main grid/background
        if self.show_grid:
            grid = self._create_grid()
            group.add(grid)
        
        # Create piano keyboard on left if enabled
        if self.show_piano_keys:
            keyboard = self._create_keyboard()
            keyboard.to_edge(LEFT, buff=0.5)
            group.add(keyboard)
            # Shift grid to accommodate keyboard
            grid_x_offset = keyboard.get_right()[0] + 0.3
        else:
            grid_x_offset = -self.width / 2
        target_grid_center = np.array([grid_x_offset + self.width / 2, 0, 0])

        # Position grid
        if self.show_grid:
            frame = getattr(grid, "grid_frame", grid)
            grid.shift(target_grid_center - frame.get_center())
        
        # Create note dots
        dots = self._create_note_dots(normalized_notes)
        dots.move_to(target_grid_center)
        group.add(dots)
        
        # Store metadata
        group.notes = normalized_notes
        group.time_range = self.time_range
        group.pitch_range = self.pitch_range
        group.grid_bounds = {
            "x_min": grid_x_offset,
            "x_max": grid_x_offset + self.width,
            "y_min": -self.height / 2,
            "y_max": self.height / 2,
        }
        if self.playback_highlight:
            self._attach_playback_highlight(scene, dots, normalized_notes)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
            scene.register_ref(f"{self.ref_name}_dots", dots)
        
        return group

    def _normalize_note_events(self) -> List[Tuple[int, float, float]]:
        """Normalize note timing so notes stay in bounds and read chronologically.

        If all notes share the same start time, convert them into a sequential
        staircase (arpeggio-style) ordering, then scale to fit the visible range.
        """
        time_start, time_end = self.time_range
        available = max(1e-6, time_end - time_start)
        events = [(pitch, start, max(0.05, dur)) for pitch, start, dur in self.notes]
        if not events:
            return []

        events = sorted(events, key=lambda note: note[1])
        starts = [start for _, start, _ in events]
        all_same_start = (max(starts) - min(starts)) < 1e-6 and len(events) > 1

        if all_same_start:
            cursor = time_start
            sequential: List[Tuple[int, float, float]] = []
            for pitch, _, duration in events:
                sequential.append((pitch, cursor, duration))
                cursor += duration
            events = sequential
        else:
            min_start = min(starts)
            events = [
                (pitch, (start - min_start) + time_start, duration)
                for pitch, start, duration in events
            ]

        max_end = max(start + duration for _, start, duration in events)
        if max_end > time_end:
            span = max_end - time_start
            scale = available / max(span, 1e-6)
            events = [
                (
                    pitch,
                    time_start + (start - time_start) * scale,
                    max(0.02, duration * scale),
                )
                for pitch, start, duration in events
            ]
        return events
    
    def _create_grid(self) -> Mobject:
        """Create the time/pitch grid background and left-side note labels.

        Draw horizontal lines for each semitone row and position labels to the
        left so that note rectangles align visually with the rows (DAW-style).
        """
        # Time divisions (vertical lines)
        time_start, time_end = self.time_range
        num_beats = max(1, int(time_end - time_start))
        
        # Pitch divisions (horizontal lines)
        pitch_start, pitch_end = self.pitch_range
        
        lines = VGroup()
        pitch_positions: List[float] = []
        
        # Vertical lines (time)
        for beat in range(num_beats + 1):
            x = (beat / num_beats) * self.width - self.width / 2
            line = Line(
                [x, -self.height / 2, 0],
                [x, self.height / 2, 0],
                color=self.grid_color,
                stroke_width=1,
                stroke_opacity=self.grid_opacity,
            )
            lines.add(line)
        
        # Horizontal lines (pitch) - one per semitone row. Also record center y positions.
        num_pitches = pitch_end - pitch_start + 1
        for i in range(num_pitches):
            y = (i / (num_pitches - 1)) * self.height - self.height / 2
            pitch_positions.append(y)
            line = Line(
                [-self.width / 2, y, 0],
                [self.width / 2, y, 0],
                color=self.grid_color,
                stroke_width=1,
                stroke_opacity=self.grid_opacity,
            )
            lines.add(line)

        # Frame border
        border = Rectangle(
            width=self.width,
            height=self.height,
            color=self.grid_color,
            stroke_width=2,
        )
        lines.add(border)
        # Attach helpers so note rectangles align to the same visual frame.
        lines.pitch_positions = pitch_positions
        lines.grid_frame = border
        
        return lines

    def _create_keyboard(self) -> Mobject:
        """Create a simplified piano keyboard visualization."""
        pitch_start, pitch_end = self.pitch_range
        num_pitches = pitch_end - pitch_start + 1
        key_height = self.height / num_pitches
        
        keys = VGroup()
        
        # White/black key pattern (C chromatic)
        # 0=C(w), 1=C#(b), 2=D(w), 3=D#(b), 4=E(w), 5=F(w), 6=F#(b), 7=G(w), 8=G#(b), 9=A(w), 10=A#(b), 11=B(w)
        white_keys = [0, 2, 4, 5, 7, 9, 11]
        
        for i, pitch in enumerate(range(pitch_start, pitch_end + 1)):
            y = (i / (num_pitches - 1)) * self.height - self.height / 2
            
            # Determine if white or black key
            pitch_class = pitch % 12
            is_white = pitch_class in white_keys
            
            key = Rectangle(
                width=0.6 if is_white else 0.4,
                height=key_height * 0.9,
                fill_opacity=1.0 if is_white else 0.8,
                fill_color="#EEEEEE" if is_white else "#222222",
                stroke_color="#666666",
                stroke_width=1,
            )
            key.move_to([0, y, 0])
            keys.add(key)
        
        return keys
    
    def _create_note_dots(self, note_events: Sequence[Tuple[int, float, float]]) -> VGroup:
        """Create dots/rectangles for each note, sized to the row height so they
        visually align with the horizontal grid lines (DAW-style rectangles).
        """
        pitch_start, pitch_end = self.pitch_range
        time_start, time_end = self.time_range
        
        num_pitches = pitch_end - pitch_start + 1
        time_duration = max(1e-6, time_end - time_start)
        
        row_height = self.height / max(1, num_pitches)
        rect_height = row_height * 0.8
        dots = VGroup()
        
        for pitch, start_time, duration in note_events:
            # Map pitch to y position (center of row)
            if pitch < pitch_start or pitch > pitch_end:
                continue  # Skip notes outside range
            
            pitch_index = pitch - pitch_start
            y = (pitch_index / max(1, (num_pitches - 1))) * self.height - self.height / 2
            
            # Clip to visible grid range so note rectangles never overflow.
            note_start = max(time_start, start_time)
            note_end = min(time_end - 1e-4, start_time + max(0.0, duration))
            if note_end <= note_start:
                continue

            time_normalized = (note_start - time_start) / time_duration
            x = time_normalized * self.width - self.width / 2
            
            # Color based on scheme
            if self.color_scheme == "gradient":
                color = self._pitch_to_color(pitch, pitch_start, pitch_end)
            else:
                color = self.color
            
            # Create rectangle for duration visualization sized to row height.
            visible_duration = note_end - note_start
            if visible_duration > 0:
                duration_width = (visible_duration / time_duration) * self.width
                rect = Rectangle(
                    width=duration_width,
                    height=rect_height,
                    fill_opacity=0.9,
                    fill_color=color,
                    stroke_width=0,
                )
                # Position rectangle so its center aligns with the row center
                rect.move_to([x + duration_width / 2, y, 0])
                note_mobj = rect
            else:
                # For zero-duration notes, draw a small rectangle matching row height
                rect = Rectangle(
                    width=self.dot_radius * 2,
                    height=rect_height,
                    fill_opacity=0.9,
                    fill_color=color,
                    stroke_width=0,
                )
                rect.move_to([x, y, 0])
                note_mobj = rect
            
            note_mobj.pitch = pitch
            note_mobj.start_time = note_start
            note_mobj.duration = visible_duration
            note_mobj.base_opacity = 0.75
            note_mobj.base_stroke_width = 0
            note_mobj.set_fill(opacity=note_mobj.base_opacity)
            dots.add(note_mobj)
        
        return dots

    def _attach_playback_highlight(
        self,
        scene: "DeclarativeScene",
        dots: VGroup,
        note_events: Sequence[Tuple[int, float, float]],
    ) -> None:
        """Highlight the currently playing note rectangle during scene runtime."""
        if len(dots.submobjects) == 0:
            return
        if len(note_events) == 0:
            return

        sorted_events = sorted(note_events, key=lambda note: note[1])
        timeline_start = sorted_events[0][1]
        timeline_end = max(start + duration for _, start, duration in sorted_events)
        timeline_span = max(0.1, timeline_end - timeline_start)
        note_mobjects = list(dots.submobjects)

        for note in note_mobjects:
            note.set_fill(opacity=getattr(note, "base_opacity", 0.75))
            note.set_stroke(width=0)

        def update_highlight(_mobj: Mobject, dt: float):
            current_time = getattr(scene, "time", 0.0)
            play_time = timeline_start + ((current_time - timeline_start) % timeline_span)
            active_index = None
            for idx, (_, start, duration) in enumerate(sorted_events):
                if start <= play_time < (start + max(0.02, duration)):
                    active_index = idx
                    break

            for idx, note in enumerate(note_mobjects):
                if idx == active_index:
                    note.set_fill(opacity=1.0)
                    note.set_stroke(color=self.highlight_color or "#FFFF00", width=2.5)
                else:
                    note.set_fill(opacity=getattr(note, "base_opacity", 0.75))
                    note.set_stroke(width=0)

        dots.add_updater(update_highlight)
    
    def _pitch_to_color(self, pitch: int, pitch_min: int, pitch_max: int) -> str:
        """Convert pitch to color gradient (blue->cyan->yellow->red)."""
        if pitch_max == pitch_min:
            normalized = 0.5
        else:
            normalized = (pitch - pitch_min) / (pitch_max - pitch_min)
        
        # HSV color space: Hue from 240° (blue) to 0° (red)
        hue = (1.0 - normalized) * 0.66  # 240° to 0° in range [0, 1]
        rgb = colorsys.hsv_to_rgb(hue, 0.8, 0.95)
        return f"#{int(rgb[0]*255):02x}{int(rgb[1]*255):02x}{int(rgb[2]*255):02x}"


class NoteNumberLine(Component):
    """Vertical number line showing pitch numbers with optional piano keyboard.
    
    Visualizes the concept that notes are numbers (0 = middle C).
    """
    
    layout_role: str = "main"
    range_start: int = -5
    range_end: int = 12
    height: float = 6.0
    show_piano: bool = True
    show_labels: bool = True
    highlight_notes: Optional[List[int]] = None
    vertical_nudge: float = 0.38
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the vertical number line."""
        group = VGroup()
        
        # Create main vertical line
        line = Line(
            [0, -self.height / 2, 0],
            [0, self.height / 2, 0],
            color="#888888",
            stroke_width=3,
        )
        group.add(line)
        
        # Add number labels
        num_steps = self.range_end - self.range_start
        labels = VGroup()
        
        for i, note_num in enumerate(range(self.range_start, self.range_end + 1)):
            y = (i / num_steps) * self.height - self.height / 2
            
            # Tick mark
            tick = Line(
                [-0.15, y, 0],
                [0.15, y, 0],
                color="#888888",
                stroke_width=2,
            )
            group.add(tick)
            
            # Number label
            if self.show_labels:
                label = Text(
                    str(note_num),
                    font_size=20,
                    color="#CCCCCC" if note_num != 0 else "#FFFF00",
                )
                label.next_to(tick, LEFT, buff=0.3)
                labels.add(label)
                
                # Scale-degree style naming aligns with lesson note indices (0-2-4 => C-E-G)
                note_names = ["C", "D", "E", "F", "G", "A", "B"]
                note_name = note_names[note_num % 7]
                name_label = Text(
                    note_name,
                    font_size=18,
                    color="#888888",
                )
                name_label.next_to(tick, RIGHT, buff=0.3)
                labels.add(name_label)
        
        group.add(labels)
        
        # Highlight specific notes if provided
        if self.highlight_notes:
            highlights = VGroup()
            for note_num in self.highlight_notes:
                if self.range_start <= note_num <= self.range_end:
                    i = note_num - self.range_start
                    y = (i / num_steps) * self.height - self.height / 2
                    dot = Dot(
                        point=[0, y, 0],
                        radius=0.15,
                        color=self.color,
                    )
                    highlights.add(dot)
            group.add(highlights)
            if self.ref_name:
                scene.register_ref(f"{self.ref_name}_highlights", highlights)

        if self.position:
            direction = _POSITION_MAP.get(self.position)
            if direction is None:
                raise ValueError(
                    f"Unsupported position '{self.position}' for NoteNumberLine component"
                )
            if self.position in {"UL", "UR", "DL", "DR"}:
                group.to_corner(direction, buff=self.buff)
            else:
                group.to_edge(direction, buff=self.buff)
        if abs(self.vertical_nudge) > 1e-6:
            group.shift(UP * self.vertical_nudge)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class ScaleGrid(Component):
    """Grid showing chromatic scale with active scale degrees highlighted.
    
    Visualizes how scales filter the chromatic scale.
    """
    
    layout_role: str = "main"
    scale: str = "C:major"  # "note:scale_name"
    octaves: int = 3
    width: float = 8.0
    height: float = 4.0
    dot_radius: float = 0.12
    active_color: str = "#4CAF50"
    inactive_color: str = "#333333"
    inactive_opacity: float = 0.2
    
    # Scale definitions (semitone intervals from root)
    SCALES: ClassVar = {
        "major": [0, 2, 4, 5, 7, 9, 11],
        "minor": [0, 2, 3, 5, 7, 8, 10],
        "dorian": [0, 2, 3, 5, 7, 9, 10],
        "phrygian": [0, 1, 3, 5, 7, 8, 10],
        "lydian": [0, 2, 4, 6, 7, 9, 11],
        "mixolydian": [0, 2, 4, 5, 7, 9, 10],
        "aeolian": [0, 2, 3, 5, 7, 8, 10],  # natural minor
        "locrian": [0, 1, 3, 5, 6, 8, 10],
        "pentatonic": [0, 2, 4, 7, 9],
        "blues": [0, 3, 5, 6, 7, 10],
    }
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the scale grid."""
        # Parse scale string
        parts = self.scale.split(":")
        root_note = parts[0] if len(parts) > 0 else "C"
        scale_name = parts[1].lower() if len(parts) > 1 else "major"
        
        # Get scale intervals
        intervals = self.SCALES.get(scale_name, self.SCALES["major"])
        
        # Create grid of dots
        dots = VGroup()
        
        # 12 chromatic notes per octave
        cols = 12
        rows = self.octaves
        
        col_spacing = self.width / (cols - 1)
        row_spacing = self.height / (rows - 1)
        
        for row in range(rows):
            for col in range(cols):
                x = col * col_spacing - self.width / 2
                y = row * row_spacing - self.height / 2
                
                # Check if this note is in the scale
                is_active = col in intervals
                
                dot = Dot(
                    point=[x, y, 0],
                    radius=self.dot_radius,
                    color=self.active_color if is_active else self.inactive_color,
                    fill_opacity=1.0 if is_active else self.inactive_opacity,
                )
                dot.is_active = is_active
                dot.pitch_class = col
                dot.octave = row
                dots.add(dot)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, dots)
        
        return dots


class WaveformAutomation(Component):
    """Visualization of signal automation (sine, saw, square, etc.).
    
    Shows how parameters change over time using waveforms.
    """
    
    signal_type: str = "sine"  # sine, saw, square, triangle, rand
    range_min: float = 0.0
    range_max: float = 1.0
    duration: float = 4.0  # cycles
    width: float = 10.0
    height: float = 2.0
    label: str = "automation"
    show_range_lines: bool = True
    num_samples: int = 100
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the waveform visualization."""
        group = VGroup()
        
        # Generate waveform points
        t = np.linspace(0, self.duration, self.num_samples)
        
        if self.signal_type == "sine":
            values = np.sin(2 * np.pi * t / self.duration)
        elif self.signal_type == "saw":
            values = 2 * (t / self.duration - np.floor(t / self.duration + 0.5))
        elif self.signal_type == "square":
            values = np.sign(np.sin(2 * np.pi * t / self.duration))
        elif self.signal_type == "triangle":
            values = 2 * np.abs(2 * (t / self.duration - np.floor(t / self.duration + 0.5))) - 1
        elif self.signal_type == "rand":
            np.random.seed(42)  # Consistent random
            values = np.random.uniform(-1, 1, self.num_samples)
        else:
            values = np.zeros(self.num_samples)
        
        # Normalize to range
        values = (values + 1) / 2  # [0, 1]
        values = values * (self.range_max - self.range_min) + self.range_min
        
        # Create path
        points = []
        for i, (time, value) in enumerate(zip(t, values)):
            x = (time / self.duration) * self.width - self.width / 2
            # Normalize value to height
            y = ((value - self.range_min) / (self.range_max - self.range_min)) * self.height - self.height / 2
            points.append([x, y, 0])
        
        # Draw waveform
        from manim import VMobject
        wave = VMobject()
        wave.set_points_smoothly([np.array(p) for p in points])
        wave.set_stroke(color=self.color, width=3)
        group.add(wave)
        
        # Range lines
        if self.show_range_lines:
            # Max line
            max_line = DashedLine(
                [-self.width / 2, self.height / 2, 0],
                [self.width / 2, self.height / 2, 0],
                color="#666666",
                stroke_width=1,
            )
            max_label = Text(
                f"{self.range_max:.0f}",
                font_size=16,
                color="#888888",
            )
            max_label.next_to(max_line, LEFT, buff=0.2)
            
            # Min line
            min_line = DashedLine(
                [-self.width / 2, -self.height / 2, 0],
                [self.width / 2, -self.height / 2, 0],
                color="#666666",
                stroke_width=1,
            )
            min_label = Text(
                f"{self.range_min:.0f}",
                font_size=16,
                color="#888888",
            )
            min_label.next_to(min_line, LEFT, buff=0.2)
            
            group.add(max_line, max_label, min_line, min_label)
        
        # Label
        label_text = Text(
            self.label,
            font_size=20,
            color=self.color,
        )
        label_text.next_to(group, DOWN, buff=0.3)
        group.add(label_text)
        
        # Store waveform data
        group.waveform_data = {
            "signal_type": self.signal_type,
            "range": (self.range_min, self.range_max),
            "duration": self.duration,
            "values": values,
            "times": t,
        }
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
            scene.register_ref(f"{self.ref_name}_wave", wave)
        
        return group


class CodeBlock(Component):
    """Monospaced code block with syntax highlighting."""

    layout_role: str = "code"
    code: str
    language: str = "javascript"
    font_size: int = 24
    font: str = "Monospace"
    background: bool = True
    background_color: str = "#1E1E1E"
    background_padding: float = 0.3
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the code block."""
        background_mode = "rectangle" if self.background else "window"
        code_block = Code(
            code_string=self.code,
            language=self.language,
            tab_width=2,
            add_line_numbers=False,
            background=background_mode,
        )
        # Match legacy size control while using Manim's syntax-highlighted Code visual.
        code_block.scale(max(0.2, self.font_size / 48))
        group = VGroup(code_block)

        # Position code blocks as an overlay; default/DOWN maps to top-right to
        # avoid covering center visuals like PianoRoll timelines.
        position = (self.position or "UR").upper()
        if position == "DOWN":
            position = "UR"
        direction = _POSITION_MAP.get(position)
        if direction is not None:
            if position in {"UL", "UR", "DL", "DR"}:
                group.to_corner(direction, buff=self.buff)
            else:
                group.to_edge(direction, buff=self.buff)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
            scene.register_ref(f"{self.ref_name}_text", code_block)
        
        return group


class BeatGrid(Component):
    """Grid showing rhythmic divisions with beat markers.
    
    Visualizes time subdivisions and rhythm patterns.
    """
    
    beats: int = 4
    subdivisions: int = 4  # How many subdivisions per beat
    width: float = 10.0
    height: float = 2.0
    show_labels: bool = True
    highlight_beats: Optional[List[int]] = None
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the beat grid."""
        group = VGroup()
        
        total_divisions = self.beats * self.subdivisions
        div_width = self.width / total_divisions
        
        # Draw vertical lines for each subdivision
        for i in range(total_divisions + 1):
            x = i * div_width - self.width / 2
            is_beat = i % self.subdivisions == 0
            
            line = Line(
                [x, -self.height / 2, 0],
                [x, self.height / 2, 0],
                color="#FFFFFF" if is_beat else "#666666",
                stroke_width=3 if is_beat else 1,
                stroke_opacity=1.0 if is_beat else 0.4,
            )
            group.add(line)
            
            # Add beat numbers
            if is_beat and self.show_labels and i < total_divisions:
                beat_num = i // self.subdivisions + 1
                label = Text(
                    str(beat_num),
                    font_size=24,
                    color="#CCCCCC",
                )
                label.next_to(line, DOWN, buff=0.3)
                group.add(label)
        
        # Highlight specific beats if provided
        if self.highlight_beats:
            for beat_idx in self.highlight_beats:
                if 0 <= beat_idx < self.beats:
                    x = (beat_idx * self.subdivisions) * div_width - self.width / 2
                    highlight = Rectangle(
                        width=div_width * self.subdivisions,
                        height=self.height,
                        fill_color=self.color,
                        fill_opacity=0.2,
                        stroke_width=0,
                    )
                    highlight.move_to([x + (div_width * self.subdivisions / 2), 0, 0])
                    group.add(highlight)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class FrequencySpectrum(Component):
    """Frequency spectrum visualization showing bass/mid/treble ranges.
    
    Displays audio frequency content with frequency on x-axis and amplitude on y-axis.
    """
    
    frequencies: List[Tuple[float, float]] = []  # (freq_hz, amplitude)
    width: float = 10.0
    height: float = 4.0
    freq_range: Tuple[float, float] = (20, 20000)  # Hz
    show_labels: bool = True
    show_regions: bool = True  # Show bass/mid/treble regions
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the frequency spectrum."""
        group = VGroup()
        
        # Draw axes
        axes = Axes(
            x_range=[np.log10(self.freq_range[0]), np.log10(self.freq_range[1]), 1],
            y_range=[0, 1, 0.25],
            x_length=self.width,
            y_length=self.height,
            axis_config={"color": "#666666", "stroke_width": 2},
        )
        group.add(axes)
        
        # Add frequency region labels if enabled
        if self.show_regions:
            regions = [
                ("Bass", 20, 250, "#FF5555"),
                ("Mid", 250, 4000, "#FFAA55"),
                ("Treble", 4000, 20000, "#55AAFF"),
            ]
            
            for name, f_min, f_max, color in regions:
                x_min = np.log10(f_min)
                x_max = np.log10(f_max)
                x_center = (x_min + x_max) / 2
                
                # Region box
                box_width = x_max - x_min
                region_box = Rectangle(
                    width=box_width * (self.width / (np.log10(self.freq_range[1]) - np.log10(self.freq_range[0]))),
                    height=self.height,
                    fill_color=color,
                    fill_opacity=0.1,
                    stroke_width=0,
                )
                region_box.move_to(axes.c2p(x_center, 0.5))
                group.add(region_box)
                
                # Label
                if self.show_labels:
                    label = Text(name, font_size=18, color=color)
                    label.next_to(region_box, UP, buff=0.2)
                    group.add(label)
        
        # Plot frequency data
        if self.frequencies:
            bars = VGroup()
            for freq_hz, amplitude in self.frequencies:
                if self.freq_range[0] <= freq_hz <= self.freq_range[1]:
                    x_log = np.log10(freq_hz)
                    bar = Line(
                        axes.c2p(x_log, 0),
                        axes.c2p(x_log, amplitude),
                        color=self.color,
                        stroke_width=4,
                    )
                    bars.add(bar)
            group.add(bars)
            
            if self.ref_name:
                scene.register_ref(f"{self.ref_name}_bars", bars)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class LayerStack(Component):
    """Visualization of stacked audio layers (melody, harmony, bass, drums).
    
    Shows multiple horizontal layers representing different musical parts.
    
    Accepts layers in two formats:
    1. List of tuples: [("name", "color"), ...]
    2. List of dicts: [{"label": "name", "color": "color", ...}, ...]
    """
    
    layout_role: str = "main"
    layers: List[Tuple[str, str]] = []  # (name, color)
    width: float = 10.0
    layer_height: float = 1.0
    spacing: float = 0.2
    show_labels: bool = True
    
    def __init__(self, **data):
        """Preprocess layers if they're dicts."""
        layers = data.get('layers', [])
        
        # If layers are dicts, convert to tuples before validation
        if layers and isinstance(layers[0], dict):
            converted = []
            for layer_dict in layers:
                name = layer_dict.get("label", "Layer")
                color = layer_dict.get("color", "#3b82f6")
                converted.append((name, color))
            data['layers'] = converted
        
        super().__init__(**data)
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the layer stack."""
        group = VGroup()
        
        total_height = len(self.layers) * (self.layer_height + self.spacing) - self.spacing
        y_start = total_height / 2
        
        for i, (name, color) in enumerate(self.layers):
            y = y_start - i * (self.layer_height + self.spacing)
            
            # Layer rectangle
            layer = Rectangle(
                width=self.width,
                height=self.layer_height,
                fill_color=color,
                fill_opacity=0.6,
                stroke_color=color,
                stroke_width=2,
            )
            layer.move_to([0, y, 0])
            group.add(layer)
            
            # Layer label
            if self.show_labels:
                label = Text(
                    name,
                    font_size=20,
                    color="#FFFFFF",
                )
                label.move_to(layer.get_center())
                group.add(label)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class SignalTimeline(Component):
    """Timeline showing signal alternation (angle brackets <> behavior).
    
    Visualizes how patterns alternate cycle by cycle.
    """
    
    cycles: int = 8
    patterns: List[str] = []  # Pattern labels for each cycle
    width: float = 10.0
    height: float = 2.0
    show_cycle_numbers: bool = True
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the signal timeline."""
        group = VGroup()
        
        cycle_width = self.width / self.cycles
        
        # Draw cycle boxes
        for i in range(self.cycles):
            x = i * cycle_width - self.width / 2 + cycle_width / 2
            
            # Determine pattern for this cycle
            pattern_idx = i % len(self.patterns) if self.patterns else 0
            pattern_label = self.patterns[pattern_idx] if self.patterns else str(i)
            
            # Cycle box
            box = Rectangle(
                width=cycle_width * 0.9,
                height=self.height * 0.8,
                fill_color=self.color,
                fill_opacity=0.3,
                stroke_color=self.color,
                stroke_width=2,
            )
            box.move_to([x, 0, 0])
            group.add(box)
            
            # Pattern label
            label = Text(
                pattern_label,
                font_size=18,
                color="#FFFFFF",
            )
            label.move_to(box.get_center())
            group.add(label)
            
            # Cycle number
            if self.show_cycle_numbers:
                cycle_num = Text(
                    str(i + 1),
                    font_size=14,
                    color="#888888",
                )
                cycle_num.next_to(box, DOWN, buff=0.2)
                group.add(cycle_num)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class ProbabilityGrid(Component):
    """Grid showing probability/randomness in pattern triggering.
    
    Visualizes sometimes(), rarely(), often() functions.
    """
    
    steps: int = 16
    probabilities: List[float] = []  # 0.0 to 1.0 for each step
    width: float = 10.0
    height: float = 2.0
    show_percentages: bool = True
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the probability grid."""
        group = VGroup()
        
        step_width = self.width / self.steps
        
        # Default to 50% if no probabilities provided
        if not self.probabilities:
            self.probabilities = [0.5] * self.steps
        
        for i in range(min(self.steps, len(self.probabilities))):
            x = i * step_width - self.width / 2 + step_width / 2
            prob = self.probabilities[i]
            
            # Bar height represents probability
            bar_height = prob * self.height
            
            # Color gradient from red (0%) to green (100%)
            hue = prob * 0.33  # 0 (red) to 0.33 (green) in HSV
            rgb = colorsys.hsv_to_rgb(hue, 0.8, 0.9)
            bar_color = f"#{int(rgb[0]*255):02x}{int(rgb[1]*255):02x}{int(rgb[2]*255):02x}"
            
            bar = Rectangle(
                width=step_width * 0.8,
                height=bar_height,
                fill_color=bar_color,
                fill_opacity=0.7,
                stroke_color=bar_color,
                stroke_width=1,
            )
            bar.move_to([x, bar_height / 2 - self.height / 2, 0])
            group.add(bar)
            
            # Percentage label
            if self.show_percentages and prob != 0.5:  # Only show if not default
                pct_text = Text(
                    f"{int(prob * 100)}%",
                    font_size=12,
                    color="#FFFFFF",
                )
                pct_text.move_to([x, bar.get_top()[1] + 0.2, 0])
                group.add(pct_text)
        
        # Baseline at 50%
        baseline = Line(
            [-self.width / 2, 0, 0],
            [self.width / 2, 0, 0],
            color="#666666",
            stroke_width=1,
            stroke_opacity=0.5,
        )
        group.add(baseline)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class ParameterGraph(Component):
    """Graph showing parameter value changes over time.
    
    Similar to WaveformAutomation but for discrete parameter changes.
    """
    
    values: List[float] = []  # Parameter values over time
    width: float = 10.0
    height: float = 3.0
    y_range: Tuple[float, float] = (0, 1)
    parameter_name: str = "value"
    show_grid: bool = True
    interpolate: bool = True  # Smooth curve vs step function
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the parameter graph."""
        group = VGroup()
        
        # Create axes
        axes = Axes(
            x_range=[0, len(self.values) - 1 if self.values else 1, 1],
            y_range=[self.y_range[0], self.y_range[1], (self.y_range[1] - self.y_range[0]) / 4],
            x_length=self.width,
            y_length=self.height,
            axis_config={"color": "#666666", "stroke_width": 1} if self.show_grid else {"color": "#00000000"},
        )
        group.add(axes)
        
        # Parameter name label
        if self.parameter_name:
            label = Text(
                self.parameter_name,
                font_size=20,
                color=self.color,
            )
            label.next_to(axes, UP, buff=0.2)
            group.add(label)
        
        # Plot values
        if self.values and len(self.values) > 1:
            if self.interpolate:
                # Smooth curve
                points = [axes.c2p(i, v) for i, v in enumerate(self.values)]
                curve = VMobject(color=self.color, stroke_width=3)
                curve.set_points_smoothly(points)
                group.add(curve)
            else:
                # Step function
                lines = VGroup()
                for i in range(len(self.values) - 1):
                    p1 = axes.c2p(i, self.values[i])
                    p2 = axes.c2p(i + 1, self.values[i])
                    p3 = axes.c2p(i + 1, self.values[i + 1])
                    
                    line1 = Line(p1, p2, color=self.color, stroke_width=3)
                    line2 = Line(p2, p3, color=self.color, stroke_width=3)
                    lines.add(line1, line2)
                group.add(lines)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class CompositionView(Component):
    """Multi-track DAW-style view of a complete composition.
    
    Shows all layers (melody, harmony, bass, drums) on a timeline.
    """
    
    tracks: List[Tuple[str, List[Tuple[float, float]]]] = []  # (name, [(start, duration)])
    duration: float = 8.0  # Total duration in beats
    width: float = 12.0
    track_height: float = 0.8
    spacing: float = 0.2
    show_beat_markers: bool = True
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the composition view."""
        group = VGroup()
        
        # Calculate dimensions
        total_height = len(self.tracks) * (self.track_height + self.spacing)
        y_start = total_height / 2
        
        # Draw beat markers
        if self.show_beat_markers:
            beats = int(self.duration)
            for beat in range(beats + 1):
                x = (beat / self.duration) * self.width - self.width / 2
                line = Line(
                    [x, -total_height / 2, 0],
                    [x, total_height / 2, 0],
                    color="#444444",
                    stroke_width=1,
                    stroke_opacity=0.5,
                )
                group.add(line)
                
                # Beat number
                if beat < beats:
                    num = Text(str(beat + 1), font_size=14, color="#888888")
                    num.move_to([x + (self.width / self.duration / 2), total_height / 2 + 0.3, 0])
                    group.add(num)
        
        # Draw tracks
        for i, (track_name, events) in enumerate(self.tracks):
            y = y_start - i * (self.track_height + self.spacing) - self.track_height / 2
            
            # Track background
            track_bg = Rectangle(
                width=self.width,
                height=self.track_height,
                fill_color="#1A1A1A",
                fill_opacity=0.5,
                stroke_color="#444444",
                stroke_width=1,
            )
            track_bg.move_to([0, y, 0])
            group.add(track_bg)
            
            # Track name
            name_label = Text(
                track_name,
                font_size=16,
                color="#CCCCCC",
            )
            name_label.next_to(track_bg, LEFT, buff=0.3)
            group.add(name_label)
            
            # Event blocks
            for start_time, event_duration in events:
                x_start = (start_time / self.duration) * self.width - self.width / 2
                block_width = (event_duration / self.duration) * self.width
                
                event_block = Rectangle(
                    width=block_width,
                    height=self.track_height * 0.7,
                    fill_color=self.color,
                    fill_opacity=0.7,
                    stroke_color=self.color,
                    stroke_width=1,
                )
                event_block.move_to([x_start + block_width / 2, y, 0])
                group.add(event_block)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class WaveformPanel(Component):
    """Waveform plot with axes and optional frequency label."""

    mode: str = "sine"  # sine | interference
    freq: float = 4.0
    freq2: Optional[float] = None
    amplitude: float = 1.0
    x_range: Tuple[float, float, float] = (0, 4, 1)
    y_range: Tuple[float, float, float] = (-1.2, 1.2, 0.5)
    x_length: float = 10.0
    y_length: float = 2.5
    stroke_width: float = 2.5
    color: str = "WHITE"
    label_text: Optional[str] = None
    label_color: Optional[str] = None
    label_font_size: int = 20
    label_position: str = "LEFT"
    label_buff: float = 0.2
    shift: Optional[Tuple[float, float, float]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        axes = WaveformHelpers.create_wave_axes(
            x_range=self.x_range,
            y_range=self.y_range,
            x_length=self.x_length,
            y_length=self.y_length,
        )

        if self.mode == "interference":
            if self.freq2 is None:
                raise ValueError("WaveformPanel interference mode requires freq2")
            plot_func = WaveformHelpers.interference_func(self.freq, self.freq2, self.amplitude)
        else:
            plot_func = WaveformHelpers.sine_wave_func(self.freq, self.amplitude)

        x_start, x_end, _ = self.x_range
        wave = ParametricFunction(
            lambda t: axes.c2p(t, plot_func(t)),
            t_range=[x_start, x_end],
            color=self.color,
            stroke_width=self.stroke_width,
        )

        # Keep wave first so Create() spends its reveal budget on the curve.
        group = VGroup(wave, axes)

        if self.label_text:
            label = Text(
                self.label_text,
                font_size=self.label_font_size,
                color=self.label_color or self.color,
            )
            direction = _POSITION_MAP.get(self.label_position)
            if direction is None:
                raise ValueError(
                    f"Unsupported label position '{self.label_position}' for WaveformPanel"
                )
            label.next_to(axes, direction, buff=self.label_buff)
            group.add(label)

        if self.shift:
            group.shift(np.array(self.shift))

        if self.ref_name:
            scene.register_ref(self.ref_name, group)

        return group


class SpiralGuideCircle(Component):
    """Guide circle for the spiral of fifths."""

    radius: float = 2.5
    color: str = "#888888"
    stroke_width: float = 1.5
    stroke_opacity: float = 0.4

    def build(self, scene: "DeclarativeScene") -> Mobject:
        circle = Circle(
            radius=self.radius,
            color=self.color,
            stroke_width=self.stroke_width,
            stroke_opacity=self.stroke_opacity,
        )
        if self.ref_name:
            scene.register_ref(self.ref_name, circle)
        return circle


class SpiralNoteLabels2D(Component):
    """2D note labels arranged around the circle of fifths."""

    radius: float = 2.5
    offset: float = 0.45
    font_size: int = 20
    color: str = str(NOTE_COLOR)
    note_names: Optional[Sequence[str]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        labels = VGroup()
        names = list(self.note_names) if self.note_names else list(FIFTHS_ORDER)
        for i, name in enumerate(names):
            angle = i * (7 / 12) * 2 * np.pi - np.pi / 2
            pos = (self.radius + self.offset) * np.array([np.cos(angle), np.sin(angle), 0])
            label = Text(str(name), font_size=self.font_size, color=self.color)
            label.move_to(pos)
            labels.add(label)
        if self.ref_name:
            scene.register_ref(self.ref_name, labels)
        return labels


class SpiralRig(Component):
    """3D spiral of fifths rig with dots, labels, and segments."""

    radius: float = 2.5
    height_per_step: float = 0.18
    num_steps: int = 12
    note_names: Optional[Sequence[str]] = None

    def build(self, scene: "DeclarativeScene") -> Mobject:
        points = SpiralGeometry.spiral_points(
            radius=self.radius,
            height_per_step=self.height_per_step,
            num_steps=self.num_steps,
        )
        dots = VGroup()
        labels = VGroup()
        segments = VGroup()

        names = list(self.note_names) if self.note_names else list(FIFTHS_ORDER)

        for i, pt in enumerate(points):
            dot = Dot3D(point=pt, radius=0.08, color=NOTE_COLOR)
            dot.set_opacity(0)
            dots.add(dot)

            if i <= self.num_steps:
                name = names[i % len(names)]
                suffix = "'" if i == self.num_steps else ""
                label = Text(f"{name}{suffix}", font_size=18, color=NOTE_COLOR)
                label_pos = pt + 0.4 * np.array([
                    np.cos(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                    np.sin(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                    0,
                ])
                label.move_to(label_pos)
                label.set_opacity(0)
                labels.add(label)

            if i > 0:
                seg = Line(
                    start=points[i - 1],
                    end=pt,
                    color=PURE_COLOR,
                    stroke_width=3,
                )
                seg.set_opacity(0)
                segments.add(seg)

        group = VGroup(segments, dots, labels)
        group._spiral_state = {
            "points": points,
            "dots": dots,
            "labels": labels,
            "segments": segments,
            "gap_line": None,
        }

        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group

    def animate(self, scene: "DeclarativeScene", *, run_time: float, params: Optional[dict] = None) -> None:
        params = params or {}
        action = params.get("action", "build_spiral")
        state = getattr(self, "_cached_state", None)
        if state is None:
            rig = scene.get_ref(self.ref_name) if self.ref_name else None
            state = getattr(rig, "_spiral_state", None)
            self._cached_state = state
        if state is None:
            raise RuntimeError("SpiralRig animate requires built state")

        dots = state["dots"]
        labels = state["labels"]
        segments = state["segments"]
        points = state["points"]

        if action == "build_spiral":
            scene.play(FadeIn(dots[0]), FadeIn(labels[0]), run_time=0.5)
            for i in range(1, 7):
                anims = [Create(segments[i - 1]), FadeIn(dots[i])]
                if i < len(labels):
                    anims.append(FadeIn(labels[i]))
                scene.play(*anims, run_time=0.5)
            for i in range(7, len(points), 2):
                anims = [Create(segments[i - 1]), FadeIn(dots[i])]
                if i < len(labels):
                    anims.append(FadeIn(labels[i]))
                if i + 1 < len(points):
                    anims.extend([Create(segments[i]), FadeIn(dots[i + 1])])
                    if i + 1 < len(labels):
                        anims.append(FadeIn(labels[i + 1]))
                scene.play(*anims, run_time=0.6)
        elif action == "show_gap":
            start_pt = points[0]
            end_pt = points[-1]
            gap_line = Line(
                start=np.array([start_pt[0], start_pt[1], start_pt[2]]),
                end=np.array([end_pt[0], end_pt[1], end_pt[2]]),
                color=COMMA_COLOR,
                stroke_width=5,
            )
            state["gap_line"] = gap_line
            scene.play(Create(gap_line), run_time=1)
        elif action == "hide_gap":
            gap_line = state.get("gap_line")
            if gap_line is not None:
                scene.play(FadeOut(gap_line), run_time=0.5)
                state["gap_line"] = None
        elif action == "compress":
            flat_pts = SpiralGeometry.flat_circle_points(
                radius=self.radius, num_points=self.num_steps + 1,
            )
            dot_anims = []
            for i, dot in enumerate(dots):
                if i < len(flat_pts):
                    dot_anims.append(dot.animate.move_to(flat_pts[i]))
            seg_anims = []
            for i, seg in enumerate(segments):
                if i + 1 < len(flat_pts):
                    new_seg = Line(
                        start=flat_pts[i],
                        end=flat_pts[i + 1],
                        color=ET_COLOR,
                        stroke_width=3,
                    )
                    seg_anims.append(Transform(seg, new_seg))
            label_anims = []
            for i, label in enumerate(labels):
                if i < len(flat_pts):
                    new_pos = flat_pts[i] + 0.4 * np.array([
                        np.cos(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                        np.sin(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                        0,
                    ])
                    label_anims.append(label.animate.move_to(new_pos))
            scene.play(*dot_anims, *seg_anims, *label_anims, run_time=3)
        elif action == "fade_all":
            rig = scene.get_ref(self.ref_name) if self.ref_name else None
            if rig is not None:
                scene.play(FadeOut(rig), run_time=run_time)
        else:
            raise ValueError(f"Unknown SpiralRig action: {action}")


class CameraMove(Component):
    """Camera movement helper for 3D scenes."""

    phi: float = 0.0
    theta: float = 0.0
    run_time: float = 2.0
    rate_func: str = "smooth"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        placeholder = VGroup()
        return placeholder

    def animate(self, scene: "DeclarativeScene", *, run_time: float, params: Optional[dict] = None) -> None:
        params = params or {}
        action = params.get("action", "move")
        rate = smooth if (rate_func := params.get("rate_func", self.rate_func)) == "smooth" else linear
        if action == "set":
            scene.set_camera_orientation(phi=self.phi, theta=self.theta)
            return
        scene.move_camera(phi=self.phi, theta=self.theta, run_time=self.run_time, rate_func=rate)


class OscilloscopeView(Component):
    """Oscilloscope-style waveform visualization showing wave shape.
    
    Displays the actual waveform shape (sine, triangle, sawtooth, square)
    as it would appear on an oscilloscope.
    """
    
    waveform: str = "sine"  # sine, triangle, sawtooth, square
    cycles_shown: float = 2.0  # Number of wave cycles to display
    width: float = 8.0
    height: float = 3.0
    wave_color: str = "#58C4DD"
    grid_color: str = "#333333"
    show_grid: bool = True
    show_labels: bool = True
    amplitude: float = 1.0
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the oscilloscope visualization."""
        group = VGroup()
        
        # Background
        bg = Rectangle(
            width=self.width + 0.4,
            height=self.height + 0.4,
            fill_color="#0A0A0A",
            fill_opacity=0.9,
            stroke_color="#444444",
            stroke_width=2,
        )
        group.add(bg)
        
        # Grid lines
        if self.show_grid:
            # Vertical grid lines
            for i in range(int(self.cycles_shown * 4) + 1):
                x = (i / (self.cycles_shown * 4)) * self.width - self.width / 2
                line = Line(
                    start=[x, -self.height / 2, 0],
                    end=[x, self.height / 2, 0],
                    color=self.grid_color,
                    stroke_width=0.5,
                )
                group.add(line)
            
            # Horizontal grid lines
            for i in range(5):
                y = (i / 4) * self.height - self.height / 2
                line = Line(
                    start=[-self.width / 2, y, 0],
                    end=[self.width / 2, y, 0],
                    color=self.grid_color,
                    stroke_width=0.5 if i != 2 else 1.0,
                )
                group.add(line)
        
        # Generate waveform
        num_points = 500
        x_vals = np.linspace(0, self.cycles_shown * 2 * np.pi, num_points)
        
        if self.waveform == "sine":
            y_vals = np.sin(x_vals) * self.amplitude
        elif self.waveform == "triangle":
            y_vals = 2 * np.abs(2 * (x_vals / (2 * np.pi) - np.floor(x_vals / (2 * np.pi) + 0.5))) - 1
            y_vals *= self.amplitude
        elif self.waveform == "sawtooth":
            y_vals = 2 * (x_vals / (2 * np.pi) - np.floor(x_vals / (2 * np.pi) + 0.5))
            y_vals *= self.amplitude
        elif self.waveform == "square":
            y_vals = np.sign(np.sin(x_vals)) * self.amplitude
        else:
            y_vals = np.sin(x_vals) * self.amplitude
        
        # Scale to display coordinates
        x_display = (x_vals / (self.cycles_shown * 2 * np.pi)) * self.width - self.width / 2
        y_display = y_vals * (self.height / 2) * 0.8
        
        # Create waveform path
        points = [[x_display[i], y_display[i], 0] for i in range(num_points)]
        wave_path = VMobject()
        wave_path.set_points_smoothly([np.array(p) for p in points])
        wave_path.set_stroke(color=self.wave_color, width=3)
        group.add(wave_path)
        
        # Waveform label
        if self.show_labels:
            label = Text(
                self.waveform.upper(),
                font_size=20,
                color=self.wave_color,
                weight=BOLD,
            )
            label.move_to([0, self.height / 2 + 0.35, 0])
            group.add(label)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class EpicycleWaveDemo(Component):
    """Epicycle demo that links harmonic circles to a waveform shape."""

    harmonics: List[Tuple[int, float]]
    timbre_label: str = "Sine Timbre"
    main_origin: Tuple[float, float, float] = (-3.8, -1.0, 0.0)
    axes_shift: Tuple[float, float, float] = (3.4, -1.0, 0.0)
    overview_origin: Tuple[float, float, float] = (0.0, 2.4, 0.0)
    overview_scale: float = 0.7
    overview_speed: float = 0.65
    axis_color: str = "#6B6B6B"
    arrow_color: str = "#58C4DD"
    wave_color: str = "#FFFF00"
    circle_opacity: float = 0.2

    def build(self, scene: "DeclarativeScene") -> Mobject:
        group = VGroup()

        axes = Axes(
            x_range=[0, TAU, PI],
            y_range=[-1.4, 1.4, 1],
            x_length=6.0,
            y_length=2.2,
            axis_config={"stroke_color": self.axis_color, "stroke_width": 2, "include_ticks": False},
        )
        axes.shift(np.array(self.axes_shift))

        freq_trackers = [ValueTracker(freq) for freq, _ in self.harmonics]
        amp_trackers = [ValueTracker(amp) for _, amp in self.harmonics]
        time_tracker = ValueTracker(0.0)

        epicycles = always_redraw(
            lambda: self._build_epicycles(
                freq_trackers,
                amp_trackers,
                time_tracker.get_value(),
                np.array(self.main_origin),
                1.0,
            )
        )

        overview = always_redraw(
            lambda: self._build_overview(
                freq_trackers,
                amp_trackers,
                time_tracker.get_value() * self.overview_speed,
                np.array(self.overview_origin),
                self.overview_scale,
            )
        )

        wave_path = always_redraw(
            lambda: self._build_wave_path(
                axes,
                freq_trackers,
                amp_trackers,
                time_tracker.get_value(),
            )
        )

        timbre_label = Text(
            self.timbre_label,
            font_size=Typography.LABEL,
            color=self.wave_color,
        )
        timbre_label.next_to(axes, UP, buff=0.35)

        overview_label = Text("Harmonic Circles", font_size=Typography.LABEL, color=WHITE)
        overview_label.next_to(overview, DOWN, buff=0.15)

        group.add(axes, wave_path, epicycles, overview, timbre_label, overview_label)
        group._epicycle_state = {
            "axes": axes,
            "freq_trackers": freq_trackers,
            "amp_trackers": amp_trackers,
            "time_tracker": time_tracker,
            "timbre_label": timbre_label,
            "overview_label": overview_label,
        }

        if self.ref_name:
            scene.register_ref(self.ref_name, group)

        return group

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if not self.ref_name:
            raise ValueError("EpicycleWaveDemo requires ref_name for animation")

        params = params or {}
        action = params.get("action", "spin")
        demo = scene.get_ref(self.ref_name)
        state = demo._epicycle_state
        time_tracker = state["time_tracker"]

        if action == "spin":
            time_tracker.set_value(0.0)
            scene.play(time_tracker.animate.set_value(TAU), run_time=run_time, rate_func=linear)
            return

        if action == "transition":
            harmonics = params.get("harmonics")
            label = params.get("label")
            animations = []
            if harmonics:
                for tracker, (_, amp) in zip(state["amp_trackers"], harmonics):
                    animations.append(tracker.animate.set_value(amp))
                for tracker, (freq, _) in zip(state["freq_trackers"], harmonics):
                    animations.append(tracker.animate.set_value(freq))
            if animations:
                scene.play(AnimationGroup(*animations, lag_ratio=0), run_time=run_time)
            if label:
                new_label = Text(label, font_size=Typography.LABEL, color=self.wave_color)
                new_label.move_to(state["timbre_label"])
                scene.play(Transform(state["timbre_label"], new_label), run_time=0.6)
            return

        raise ValueError(f"Unknown EpicycleWaveDemo action: {action}")

    def _build_epicycles(
        self,
        freq_trackers: Sequence[ValueTracker],
        amp_trackers: Sequence[ValueTracker],
        t_value: float,
        origin: np.ndarray,
        scale: float,
    ) -> VGroup:
        group = VGroup()
        center = origin
        for freq_tracker, amp_tracker in zip(freq_trackers, amp_trackers):
            amp = amp_tracker.get_value()
            freq = freq_tracker.get_value()
            phase = 0 if amp >= 0 else PI
            radius = abs(amp) * 1.4 * scale
            circle = Circle(radius=radius, color=self.axis_color, stroke_width=1.2)
            circle.set_opacity(self.circle_opacity)
            circle.move_to(center)
            angle = freq * t_value + phase
            end_point = center + np.array([
                radius * np.cos(angle),
                radius * np.sin(angle),
                0.0,
            ])
            vector = Line(center, end_point, color=self.arrow_color, stroke_width=2.4)
            if radius > 0.02:
                vector.add_tip(tip_length=0.12, tip_width=0.12)
            group.add(circle, vector)
            center = end_point

        group.add(Dot(center, color=self.wave_color, radius=0.05))
        return group

    def _build_overview(
        self,
        freq_trackers: Sequence[ValueTracker],
        amp_trackers: Sequence[ValueTracker],
        t_value: float,
        origin: np.ndarray,
        scale: float,
    ) -> VGroup:
        badges = VGroup()
        for freq_tracker, amp_tracker in zip(freq_trackers, amp_trackers):
            freq = freq_tracker.get_value()
            amp = amp_tracker.get_value()
            phase = 0 if amp >= 0 else PI
            radius = abs(amp) * 1.4 * scale
            circle = Circle(radius=radius, color=self.axis_color, stroke_width=1.1)
            circle.set_opacity(self.circle_opacity)
            angle = freq * t_value + phase
            end_point = np.array([
                radius * np.cos(angle),
                radius * np.sin(angle),
                0.0,
            ])
            arrow = Line(ORIGIN, end_point, color=self.arrow_color, stroke_width=2.0)
            if radius > 0.02:
                arrow.add_tip(tip_length=0.1, tip_width=0.1)
            omega_label = Text(
                f"ω={int(round(freq))}f" if int(round(freq)) != 1 else "ω=f",
                font_size=Typography.SMALL_LABEL,
                color=WHITE,
            )
            omega_label.next_to(circle, DOWN, buff=0.08)
            badge = VGroup(circle, arrow, omega_label)
            if radius <= 0.02:
                badge.add(Dot(ORIGIN, color=self.arrow_color, radius=0.03))
            badges.add(badge)

        badges.arrange(RIGHT, buff=0.45)
        badges.move_to(origin)
        return badges

    def _build_wave_path(
        self,
        axes: Axes,
        freq_trackers: Sequence[ValueTracker],
        amp_trackers: Sequence[ValueTracker],
        t_value: float,
    ) -> VMobject:
        samples = 240
        max_t = max(0.01, t_value)
        points = []
        for idx in range(samples):
            u = max_t * idx / (samples - 1)
            y = sum(
                amp.get_value() * np.sin(freq.get_value() * u)
                for freq, amp in zip(freq_trackers, amp_trackers)
            )
            points.append(axes.c2p(u, 0.9 * y))
        path = VMobject()
        path.set_points_smoothly(points)
        path.set_stroke(color=self.wave_color, width=4)
        return path


class HarmonicStackWaveDemo(Component):
    """Stacked harmonics on the left and resultant waveform on the right."""

    harmonics: List[Tuple[int, float]]
    timbre_label: str = "Sine Timbre"
    stack_count: int = 5
    stack_origin: Tuple[float, float, float] = (-4.2, -0.2, 0.0)
    result_axes_shift: Tuple[float, float, float] = (3.4, 0.0, 0.0)
    stack_wave_width: float = 3.0
    stack_wave_height: float = 0.75
    result_wave_width: float = 6.0
    result_wave_height: float = 2.2
    amplitude_scale: float = 1.4
    harmonic_color: str = "#58C4DD"
    axis_color: str = "#6B6B6B"
    wave_color: str = "#FFFF00"
    harmonic_opacity: float = 0.95

    def build(self, scene: "DeclarativeScene") -> Mobject:
        harmonics = list(self.harmonics[: self.stack_count])
        if len(harmonics) < self.stack_count:
            harmonics.extend([(1, 0.0)] * (self.stack_count - len(harmonics)))

        freq_trackers = [ValueTracker(freq) for freq, _ in harmonics]
        amp_trackers = [ValueTracker(amp) for _, amp in harmonics]
        time_tracker = ValueTracker(0.0)
        # Controls the "stacking" reveal (0 = none of the partials, 1 = full stack).
        stack_progress = ValueTracker(1.0)

        stack_group = always_redraw(
            lambda: self._build_stack_waves(
                freq_trackers,
                amp_trackers,
                np.array(self.stack_origin),
                stack_progress.get_value(),
            )
        )
        pure_label = Text("Pure Tones", font_size=Typography.LABEL, color=WHITE)
        pure_label.next_to(stack_group, UP, buff=0.2)

        result_axes = Axes(
            x_range=[0, TAU, PI],
            y_range=[-1.4, 1.4, 1],
            x_length=self.result_wave_width,
            y_length=self.result_wave_height,
            axis_config={
                "stroke_color": self.axis_color,
                "stroke_width": 2,
                "include_ticks": False,
            },
        )
        result_axes.shift(np.array(self.result_axes_shift))

        result_wave = always_redraw(
            lambda: self._build_result_wave(
                result_axes,
                freq_trackers,
                amp_trackers,
                time_tracker.get_value(),
                stack_progress.get_value(),
            )
        )
        timbre_label = Text(self.timbre_label, font_size=Typography.LABEL, color=self.wave_color)
        timbre_label.next_to(result_axes, UP, buff=0.35)

        group = VGroup(stack_group, pure_label, result_axes, result_wave, timbre_label)
        group._stack_wave_state = {
            "freq_trackers": freq_trackers,
            "amp_trackers": amp_trackers,
            "time_tracker": time_tracker,
            "stack_progress": stack_progress,
            "timbre_label": timbre_label,
        }

        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if not self.ref_name:
            raise ValueError("HarmonicStackWaveDemo requires ref_name for animation")
        params = params or {}
        action = params.get("action", "spin")

        demo = scene.get_ref(self.ref_name)
        state = demo._stack_wave_state
        time_tracker = state["time_tracker"]
        stack_progress = state.get("stack_progress")

        if action == "spin":
            time_tracker.set_value(0.0)
            if stack_progress is not None:
                stack_progress.set_value(0.0)
                scene.play(
                    time_tracker.animate.set_value(TAU),
                    stack_progress.animate.set_value(1.0),
                    run_time=run_time,
                    rate_func=linear,
                )
            else:
                scene.play(
                    time_tracker.animate.set_value(TAU),
                    run_time=run_time,
                    rate_func=linear,
                )
            return

        if action == "transition":
            harmonics = list(params.get("harmonics", []))
            if len(harmonics) < len(state["amp_trackers"]):
                harmonics.extend([(1, 0.0)] * (len(state["amp_trackers"]) - len(harmonics)))
            animations = []
            for tracker, (_, amp) in zip(state["amp_trackers"], harmonics):
                animations.append(tracker.animate.set_value(amp))
            for tracker, (freq, _) in zip(state["freq_trackers"], harmonics):
                animations.append(tracker.animate.set_value(freq))
            if stack_progress is not None:
                stack_progress.set_value(0.0)
                animations.append(stack_progress.animate.set_value(1.0))
            if animations:
                scene.play(AnimationGroup(*animations, lag_ratio=0), run_time=run_time)
            label = params.get("label")
            if label:
                new_label = Text(label, font_size=Typography.LABEL, color=self.wave_color)
                new_label.move_to(state["timbre_label"])
                scene.play(Transform(state["timbre_label"], new_label), run_time=0.5)
            return

        raise ValueError(f"Unknown HarmonicStackWaveDemo action: {action}")

    def _build_stack_waves(
        self,
        freq_trackers: Sequence[ValueTracker],
        amp_trackers: Sequence[ValueTracker],
        origin: np.ndarray,
        progress: float = 1.0,
    ) -> VGroup:
        groups = VGroup()
        progress = float(np.clip(progress, 0.0, 1.0))
        reveal_window = max(1, len(amp_trackers))
        for idx, (freq_tracker, amp_tracker) in enumerate(zip(freq_trackers, amp_trackers)):
            freq = max(1.0, float(freq_tracker.get_value()))
            amp = float(amp_tracker.get_value())
            reveal = np.clip(progress * reveal_window - idx, 0.0, 1.0)
            axes = Axes(
                x_range=[0, TAU, PI],
                y_range=[-self.amplitude_scale, self.amplitude_scale, 1],
                x_length=self.stack_wave_width,
                y_length=self.stack_wave_height,
                axis_config={
                    "stroke_color": self.axis_color,
                    "stroke_width": 1,
                    "include_ticks": False,
                },
            )
            wave = axes.plot(
                lambda x, f=freq, a=amp * reveal: self.amplitude_scale * a * np.sin(f * x),
                color=self.harmonic_color,
                stroke_width=2,
            )
            wave.set_opacity(self.harmonic_opacity * reveal)
            harmonic_n = int(round(freq))
            label_text = "f" if harmonic_n == 1 else f"{harmonic_n}f"
            label = Text(label_text, font_size=Typography.SMALL_LABEL, color=WHITE)
            label.next_to(axes, LEFT, buff=0.2)
            label.set_opacity(reveal)
            group = VGroup(axes, wave, label)
            groups.add(group)
            groups[idx].shift(DOWN * idx * (self.stack_wave_height + 0.25))

        groups.move_to(origin)
        return groups

    def _build_result_wave(
        self,
        axes: Axes,
        freq_trackers: Sequence[ValueTracker],
        amp_trackers: Sequence[ValueTracker],
        t_value: float,
        progress: float = 1.0,
    ) -> VMobject:
        samples = 240
        max_t = max(0.01, t_value)
        progress = float(np.clip(progress, 0.0, 1.0))
        reveal_window = max(1, len(amp_trackers))
        points = []
        for idx in range(samples):
            u = max_t * idx / (samples - 1)
            y = 0.0
            for layer_idx, (freq, amp) in enumerate(zip(freq_trackers, amp_trackers)):
                reveal = np.clip(progress * reveal_window - layer_idx, 0.0, 1.0)
                if reveal <= 0:
                    continue
                y += (amp.get_value() * reveal) * np.sin(freq.get_value() * u)
            points.append(axes.c2p(u, 0.9 * y))
        path = VMobject()
        path.set_points_smoothly(points)
        path.set_stroke(color=self.wave_color, width=4)
        return path


class WaveformFFTDemo(Component):
    """Animated FFT-style bar spectrum for waveform harmonic content."""

    amplitudes: List[float]
    timbre_label: str = "Sine Spectrum"
    axis_color: str = "#6B6B6B"
    bar_color: str = "#58C4DD"
    label_color: str = "#FFFF00"
    bar_count: int = 8
    x_length: float = 9.0
    y_length: float = 3.2
    y_max: float = 1.1

    @staticmethod
    def _infer_waveform(label: str) -> str:
        lowered = (label or "").lower()
        if "triangle" in lowered:
            return "triangle"
        if "saw" in lowered:
            return "sawtooth"
        if "square" in lowered:
            return "square"
        return "sine"

    def build(self, scene: "DeclarativeScene") -> Mobject:
        # Make the "aha" moment concrete: show time-domain waveform next to FFT bars.
        waveform = self._infer_waveform(self.timbre_label)
        # Boost visual amplitude for sine/triangle so the shape reads clearly.
        scope_amp = 1.35 if waveform in {"sine", "triangle"} else 1.15

        amps = list(self.amplitudes[: self.bar_count])
        if len(amps) < self.bar_count:
            amps.extend([0.0] * (self.bar_count - len(amps)))
        amp_trackers = [ValueTracker(max(0.0, amp)) for amp in amps]

        scope = OscilloscopeView(
            waveform=waveform,
            cycles_shown=2.6,
            width=7.0,
            height=2.8,
            wave_color=self.bar_color,
            amplitude=scope_amp,
            show_labels=False,
            show_grid=True,
        ).build(scene)
        scope_title = Text(
            "Time (waveform)",
            font_size=Typography.SMALL_LABEL,
            color=WHITE,
        ).next_to(scope, UP, buff=0.25)
        time_group = VGroup(scope, scope_title)

        axes = Axes(
            x_range=[0, self.bar_count + 1, 1],
            y_range=[0, self.y_max, 0.25],
            # Sized to fit alongside the oscilloscope panel.
            x_length=5.4,
            y_length=2.8,
            axis_config={
                "stroke_color": self.axis_color,
                "stroke_width": 2,
                "include_ticks": False,
            },
        )
        axes.shift(DOWN * 0.25)

        bars = always_redraw(lambda: self._build_bars(axes, amp_trackers))
        x_label = Text("Frequency Multiples", font_size=Typography.SMALL_LABEL, color=WHITE)
        x_label.next_to(axes, DOWN, buff=0.25)
        y_label = Text("Amplitude", font_size=Typography.SMALL_LABEL, color=WHITE)
        y_label.next_to(axes, LEFT, buff=0.2).rotate(PI / 2)
        timbre_label = Text(self.timbre_label, font_size=Typography.LABEL, color=self.label_color)
        timbre_label.next_to(axes, UP, buff=0.35)

        freq_group = VGroup(axes, bars, x_label, y_label, timbre_label)

        group = VGroup(time_group, freq_group).arrange(RIGHT, buff=0.8)
        group.shift(DOWN * 0.15)
        group._fft_state = {
            "amp_trackers": amp_trackers,
            "timbre_label": timbre_label,
        }
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        return group

    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        if not self.ref_name:
            raise ValueError("WaveformFFTDemo requires ref_name for animation")
        params = params or {}
        if params.get("action", "transition") != "transition":
            raise ValueError("WaveformFFTDemo only supports action='transition'")

        demo = scene.get_ref(self.ref_name)
        state = demo._fft_state
        amplitudes = list(params.get("amplitudes", []))
        if len(amplitudes) < len(state["amp_trackers"]):
            amplitudes.extend([0.0] * (len(state["amp_trackers"]) - len(amplitudes)))

        animations = []
        for tracker, amp in zip(state["amp_trackers"], amplitudes):
            animations.append(tracker.animate.set_value(max(0.0, amp)))
        if animations:
            scene.play(AnimationGroup(*animations, lag_ratio=0), run_time=run_time)

        label = params.get("label")
        if label:
            new_label = Text(label, font_size=Typography.LABEL, color=self.label_color)
            new_label.move_to(state["timbre_label"])
            scene.play(Transform(state["timbre_label"], new_label), run_time=0.5)

    def _build_bars(self, axes: Axes, amp_trackers: Sequence[ValueTracker]) -> VGroup:
        bars = VGroup()
        for idx, tracker in enumerate(amp_trackers, start=1):
            amplitude = max(0.0, float(tracker.get_value()))
            bar = Line(
                axes.c2p(idx, 0),
                axes.c2p(idx, min(amplitude, self.y_max)),
                color=self.bar_color,
                stroke_width=7,
            )
            freq_label = Text("f" if idx == 1 else f"{idx}f", font_size=16, color=WHITE)
            freq_label.next_to(axes.c2p(idx, 0), DOWN, buff=0.1)
            bars.add(bar, freq_label)
        return bars


class ADSREnvelope(Component):
    """ADSR envelope visualization with labeled stages.
    
    Shows the Attack, Decay, Sustain, Release envelope shape
    with annotations and optional value labels.
    """
    
    attack: float = 0.1  # 0-1 normalized time
    decay: float = 0.2
    sustain: float = 0.6  # 0-1 sustain level
    release: float = 0.3
    width: float = 8.0
    height: float = 3.0
    envelope_color: str = "#FFD93D"
    stage_colors: List[str] = None  # Optional per-stage colors
    show_labels: bool = True
    show_values: bool = True
    animated: bool = False
    include_live_scope: bool = False
    scope_height: float = 1.7
    scope_wave_color: str = "#00FF66"
    # Use a sustained tone so the ADSR shape is easy to hear.
    demo_pattern: str = (
        's("triangle").note("a3").attack(0.05).decay(0.4).sustain(0.75).release(0.5).gain(1.1)'
    )
    demo_audio_cps: float = 0.9
    demo_audio_cycles: int = 2
    demo_audio_tail: float = 0.6
    demo_audio_gain_db: float = -4.0
    scope_time_scale: float = 0.15  # <1 = slower envelope progression

    def _adsr_value(self, t: float, sustain_hold: float = 0.3) -> float:
        attack_end = self.attack
        decay_end = attack_end + self.decay
        release_start = attack_end + self.decay + sustain_hold
        total_time = release_start + self.release

        if t <= 0:
            return 0.0
        if t < attack_end:
            return t / self.attack if self.attack > 0 else 1.0
        if t < decay_end:
            progress = (t - attack_end) / self.decay if self.decay > 0 else 1.0
            return 1.0 - progress * (1.0 - self.sustain)
        if t < release_start:
            return self.sustain
        if t < total_time:
            progress = (t - release_start) / self.release if self.release > 0 else 1.0
            return self.sustain * (1.0 - min(progress, 1.0))
        return 0.0
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the ADSR envelope visualization."""
        group = VGroup()
        
        colors = self.stage_colors or ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4"]
        
        # Background
        bg = Rectangle(
            width=self.width + 0.4,
            height=self.height + 0.6,
            fill_color="#1A1A1A",
            fill_opacity=0.8,
            stroke_color="#444444",
            stroke_width=1,
        )
        # When we shift the plot up (to make room for the scope), move the container too.
        group.add(bg)
        
        # Calculate envelope points
        # Normalize times
        total_time = self.attack + self.decay + 0.3 + self.release  # 0.3 for sustain hold
        
        x_scale = self.width / total_time
        y_scale = self.height * 0.8
        
        # Key points
        x0 = -self.width / 2
        x1 = x0 + self.attack * x_scale  # End of attack
        x2 = x1 + self.decay * x_scale   # End of decay
        x3 = x2 + 0.3 * x_scale          # End of sustain
        x4 = x3 + self.release * x_scale # End of release
        
        y_base = -self.height / 2 + 0.2
        y_peak = y_base + y_scale
        y_sustain = y_base + self.sustain * y_scale

        include_live_scope = self.include_live_scope or self.ref_name == "intro_envelope"
        graph_shift = 1.1 if include_live_scope else 0.0
        if graph_shift:
            bg.shift(UP * graph_shift)

        envelope_lines: list[Mobject] = []
        envelope_labels: list[Mobject] = []

        # Draw envelope segments
        # Attack (rise to peak)
        attack_line = Line(
            start=[x0, y_base, 0],
            end=[x1, y_peak, 0],
            color=colors[0],
            stroke_width=4,
        )
        attack_line.shift(UP * graph_shift)
        envelope_lines.append(attack_line)
        group.add(attack_line)
        
        # Decay (fall to sustain)
        decay_line = Line(
            start=[x1, y_peak, 0],
            end=[x2, y_sustain, 0],
            color=colors[1],
            stroke_width=4,
        )
        decay_line.shift(UP * graph_shift)
        envelope_lines.append(decay_line)
        group.add(decay_line)
        
        # Sustain (hold)
        sustain_line = Line(
            start=[x2, y_sustain, 0],
            end=[x3, y_sustain, 0],
            color=colors[2],
            stroke_width=4,
        )
        sustain_line.shift(UP * graph_shift)
        envelope_lines.append(sustain_line)
        group.add(sustain_line)
        
        # Release (fall to zero)
        release_line = Line(
            start=[x3, y_sustain, 0],
            end=[x4, y_base, 0],
            color=colors[3],
            stroke_width=4,
        )
        release_line.shift(UP * graph_shift)
        envelope_lines.append(release_line)
        group.add(release_line)
        
        # Stage labels
        if self.show_labels:
            labels = ["A", "D", "S", "R"]
            positions = [
                ((x0 + x1) / 2, y_base - 0.35),
                ((x1 + x2) / 2, y_base - 0.35),
                ((x2 + x3) / 2, y_base - 0.35),
                ((x3 + x4) / 2, y_base - 0.35),
            ]
            for i, (label, (px, py)) in enumerate(zip(labels, positions)):
                txt = Text(label, font_size=24, color=colors[i], weight=BOLD)
                txt.move_to([px, py, 0])
                txt.shift(UP * graph_shift)
                envelope_labels.append(txt)
                group.add(txt)
        
        # Value labels
        if self.show_values:
            val_labels = [
                (f"{self.attack:.2f}", (x0 + x1) / 2, y_peak + 0.3),
                (f"{self.decay:.2f}", (x1 + x2) / 2, (y_peak + y_sustain) / 2 + 0.3),
                (f"{self.sustain:.1f}", (x2 + x3) / 2, y_sustain + 0.25),
                (f"{self.release:.2f}", (x3 + x4) / 2, y_sustain / 2 + 0.2),
            ]
            for val, px, py in val_labels:
                txt = Text(val, font_size=16, color="#AAAAAA")
                txt.move_to([px, py, 0])
                txt.shift(UP * graph_shift)
                envelope_labels.append(txt)
                group.add(txt)
        
        # Axis labels
        time_label = Text("Time →", font_size=16, color="#666666")
        time_label.move_to([self.width / 2 - 0.5, y_base - 0.6, 0])
        time_label.shift(UP * graph_shift)
        envelope_labels.append(time_label)
        group.add(time_label)
        
        level_label = Text("Level", font_size=16, color="#666666")
        level_label.rotate(PI / 2)
        level_label.move_to([-self.width / 2 - 0.4, 0, 0])
        level_label.shift(UP * graph_shift)
        envelope_labels.append(level_label)
        group.add(level_label)

        if include_live_scope:
            total_env_time = self.attack + self.decay + 0.3 + self.release
            # Mutable time base so Create() can "arm" the loop after drawing completes.
            timebase = {"t0": scene.time}

            scope_width = self.width * 0.95
            scope = Rectangle(
                width=scope_width,
                height=self.scope_height,
                fill_color="#001100",
                fill_opacity=0.85,
                stroke_color=self.scope_wave_color,
                stroke_width=1.5,
            )
            scope.move_to([0, -self.height / 2 - 1.1, 0])
            group.add(scope)

            wave_x = np.linspace(-scope_width / 2 + 0.15, scope_width / 2 - 0.15, 220)

            def get_scope_wave():
                # Use Scene.time so it updates during Wait() (not just during play()).
                elapsed = max(scene.time - timebase["t0"], 0.0)
                t = (elapsed * self.scope_time_scale) % max(total_env_time, 0.001)
                amp = self._adsr_value(t)
                phase = t * 8 * PI
                y_vals = np.sin(np.linspace(0, 4 * PI, 220) + phase) * amp * (self.scope_height * 0.32)
                points = [np.array([wave_x[i], y_vals[i], 0]) for i in range(len(wave_x))]
                wave = VMobject()
                wave.set_points_smoothly(points)
                wave.set_stroke(color=self.scope_wave_color, width=2.5)
                wave.move_to(scope.get_center())
                return wave

            wave = always_redraw(get_scope_wave)
            group.add(wave)

            x_scale = self.width / total_env_time
            graph_y_base = y_base + graph_shift
            graph_y_scale = y_scale

            def get_envelope_dot():
                elapsed = max(scene.time - timebase["t0"], 0.0)
                t = (elapsed * self.scope_time_scale) % max(total_env_time, 0.001)
                x = x0 + t * x_scale
                y = graph_y_base + self._adsr_value(t) * graph_y_scale
                return Dot(point=[x, y, 0], radius=0.12, color="#FFFF00")

            envelope_dot = always_redraw(get_envelope_dot)
            group.add(envelope_dot)

            request = PatternAudioRequest(
                pattern=self.demo_pattern,
                cps=self.demo_audio_cps,
                cycles=self.demo_audio_cycles,
                tail=self.demo_audio_tail,
                mode="js",
            )
            audio_path = require_cached_audio(request)
            scene.add_sound(str(audio_path), gain=self.demo_audio_gain_db)

            group._adsr_scope = scope
            group._adsr_wave = wave
            group._adsr_dot = envelope_dot
            group._adsr_timebase = timebase

        group._adsr_bg = bg
        group._adsr_lines = envelope_lines
        group._adsr_labels = envelope_labels

        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group

    def audio_requirements(self) -> List["PatternAudioRequest"]:
        if self.include_live_scope or self.ref_name == "intro_envelope":
            return [
                PatternAudioRequest(
                    pattern=self.demo_pattern,
                    cps=self.demo_audio_cps,
                    cycles=self.demo_audio_cycles,
                    tail=self.demo_audio_tail,
                    mode="js",
                )
            ]
        return []


class LowPassFilterView(Component):
    """Low-pass filter visualization showing frequency response.
    
    Displays how a low-pass filter attenuates frequencies above the cutoff.
    """
    
    cutoff: float = 1000.0  # Cutoff frequency in Hz
    resonance: float = 0.0  # Q/resonance amount (0-1)
    width: float = 8.0
    height: float = 3.0
    pass_color: str = "#4ECDC4"  # Color for passed frequencies
    cut_color: str = "#FF6B6B"   # Color for cut frequencies
    cutoff_color: str = "#FFD93D"
    show_labels: bool = True
    freq_range: Tuple[float, float] = (20, 20000)
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the LPF visualization."""
        group = VGroup()
        
        # Background
        bg = Rectangle(
            width=self.width + 0.4,
            height=self.height + 0.6,
            fill_color="#1A1A1A",
            fill_opacity=0.8,
            stroke_color="#444444",
            stroke_width=1,
        )
        group.add(bg)
        
        # Frequency axis (log scale)
        log_min = np.log10(self.freq_range[0])
        log_max = np.log10(self.freq_range[1])
        log_cutoff = np.log10(self.cutoff)
        
        # Normalize cutoff position
        cutoff_x = ((log_cutoff - log_min) / (log_max - log_min)) * self.width - self.width / 2
        
        # Draw frequency regions
        # Passed region (below cutoff)
        pass_width = cutoff_x + self.width / 2
        if pass_width > 0:
            pass_rect = Rectangle(
                width=pass_width,
                height=self.height * 0.7,
                fill_color=self.pass_color,
                fill_opacity=0.3,
                stroke_width=0,
            )
            pass_rect.move_to([-self.width / 2 + pass_width / 2, 0, 0])
            group.add(pass_rect)
        
        # Cut region (above cutoff) with gradient fade
        cut_width = self.width / 2 - cutoff_x
        if cut_width > 0:
            # Create fading rectangles
            num_segments = 20
            for i in range(num_segments):
                seg_width = cut_width / num_segments
                seg_x = cutoff_x + i * seg_width + seg_width / 2
                opacity = 0.3 * (1 - i / num_segments) ** 2
                seg_rect = Rectangle(
                    width=seg_width,
                    height=self.height * 0.7 * (1 - i / num_segments * 0.8),
                    fill_color=self.cut_color,
                    fill_opacity=opacity,
                    stroke_width=0,
                )
                seg_rect.move_to([seg_x, -(i / num_segments) * 0.3, 0])
                group.add(seg_rect)
        
        # Cutoff line
        cutoff_line = DashedLine(
            start=[cutoff_x, -self.height / 2, 0],
            end=[cutoff_x, self.height / 2, 0],
            color=self.cutoff_color,
            stroke_width=3,
        )
        group.add(cutoff_line)
        
        # Resonance peak (if any)
        if self.resonance > 0:
            peak_height = self.height * 0.35 + self.resonance * self.height * 0.3
            peak = Arc(
                radius=0.3,
                start_angle=0,
                angle=PI,
                color=self.cutoff_color,
                stroke_width=3,
            )
            peak.move_to([cutoff_x, peak_height / 2, 0])
            group.add(peak)
        
        # Labels
        if self.show_labels:
            # Cutoff frequency label
            cutoff_label = Text(
                f"{int(self.cutoff)} Hz",
                font_size=20,
                color=self.cutoff_color,
                weight=BOLD,
            )
            cutoff_label.move_to([cutoff_x, self.height / 2 + 0.35, 0])
            group.add(cutoff_label)
            
            # Region labels
            pass_label = Text("PASS", font_size=18, color=self.pass_color)
            pass_label.move_to([cutoff_x / 2 - self.width / 4, 0, 0])
            group.add(pass_label)
            
            cut_label = Text("CUT", font_size=18, color=self.cut_color)
            cut_label.move_to([cutoff_x / 2 + self.width / 4, 0, 0])
            group.add(cut_label)
            
            # Frequency range
            low_freq = Text("20 Hz", font_size=14, color="#666666")
            low_freq.move_to([-self.width / 2 + 0.4, -self.height / 2 - 0.3, 0])
            group.add(low_freq)
            
            high_freq = Text("20 kHz", font_size=14, color="#666666")
            high_freq.move_to([self.width / 2 - 0.4, -self.height / 2 - 0.3, 0])
            group.add(high_freq)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group


class LiveOscilloscope(Component):
    """Animated oscilloscope showing continuously moving waveform.
    
    The wave scrolls horizontally like a real oscilloscope, with amplitude
    modulated by an optional ADSR envelope. Perfect for showing what sound
    "looks like" in real-time.
    
    Usage in DSL spec:
        Animate(
            target=LiveOscilloscope(
                waveform="sine",
                frequency=2.0,
                adsr_attack=0.1,
                adsr_decay=0.2,
                adsr_sustain=0.6,
                adsr_release=0.3,
                ref_name="scope",
            ),
            duration=4.0,
        )
    """
    
    waveform: str = "sine"  # sine, triangle, sawtooth, square
    frequency: float = 2.0  # Cycles visible on screen
    width: float = 10.0
    height: float = 4.0
    wave_color: str = "#00FF00"
    screen_color: str = "#001100"
    grid_color: str = "#003300"
    show_grid: bool = True
    
    # ADSR envelope (optional - if all zero, full amplitude)
    adsr_attack: float = 0.0
    adsr_decay: float = 0.0
    adsr_sustain: float = 1.0
    adsr_release: float = 0.0
    
    def _adsr_value(self, t: float, total_time: float) -> float:
        """Calculate ADSR envelope value at time t."""
        if self.adsr_attack == 0 and self.adsr_decay == 0 and self.adsr_release == 0:
            return 1.0  # No envelope
        
        # Normalize times
        attack_end = self.adsr_attack
        decay_end = attack_end + self.adsr_decay
        # Sustain holds until release starts
        release_start = total_time - self.adsr_release
        
        if t < attack_end:
            return t / self.adsr_attack if self.adsr_attack > 0 else 1.0
        elif t < decay_end:
            progress = (t - attack_end) / self.adsr_decay if self.adsr_decay > 0 else 1.0
            return 1.0 - progress * (1.0 - self.adsr_sustain)
        elif t < release_start:
            return self.adsr_sustain
        else:
            progress = (t - release_start) / self.adsr_release if self.adsr_release > 0 else 1.0
            return self.adsr_sustain * (1.0 - progress)
    
    def _wave_value(self, x: float) -> float:
        """Calculate wave value at position x (in radians)."""
        if self.waveform == "sine":
            return np.sin(x)
        elif self.waveform == "triangle":
            return 2 * np.abs(2 * (x / (2 * np.pi) - np.floor(x / (2 * np.pi) + 0.5))) - 1
        elif self.waveform == "sawtooth":
            return 2 * (x / (2 * np.pi) - np.floor(x / (2 * np.pi) + 0.5))
        elif self.waveform == "square":
            return np.sign(np.sin(x))
        return np.sin(x)
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the oscilloscope screen (static elements)."""
        group = VGroup()
        
        # Screen background
        screen = Rectangle(
            width=self.width,
            height=self.height,
            fill_color=self.screen_color,
            fill_opacity=0.9,
            stroke_color=self.wave_color,
            stroke_width=2,
        )
        group.add(screen)
        
        # Grid lines
        if self.show_grid:
            # Vertical lines
            for i in range(int(self.frequency * 4) + 1):
                x = (i / (self.frequency * 4)) * self.width - self.width / 2
                line = Line(
                    start=[x, -self.height / 2 + 0.1, 0],
                    end=[x, self.height / 2 - 0.1, 0],
                    color=self.grid_color,
                    stroke_width=0.5,
                )
                group.add(line)
            
            # Horizontal lines
            for i in range(5):
                y = (i / 4) * (self.height - 0.2) - (self.height - 0.2) / 2
                line = Line(
                    start=[-self.width / 2 + 0.1, y, 0],
                    end=[self.width / 2 - 0.1, y, 0],
                    color=self.grid_color,
                    stroke_width=0.5 if i != 2 else 1.5,  # Center line thicker
                )
                group.add(line)
        
        # The wave will be added during animation
        # Store reference for animate() to use
        group._scope_config = {
            "width": self.width,
            "height": self.height,
            "frequency": self.frequency,
            "waveform": self.waveform,
            "wave_color": self.wave_color,
            "adsr_attack": self.adsr_attack,
            "adsr_decay": self.adsr_decay,
            "adsr_sustain": self.adsr_sustain,
            "adsr_release": self.adsr_release,
        }
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group
    
    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        """Animate the oscilloscope with scrolling waveform."""
        from manim import ValueTracker, always_redraw
        
        scope_ref = self.ref_name
        if not scope_ref:
            raise ValueError("LiveOscilloscope requires ref_name for animation")
        
        scope = scene.get_ref(scope_ref)
        config = scope._scope_config
        
        time_tracker = ValueTracker(0)
        total_time = run_time
        
        def get_wave():
            t = time_tracker.get_value()
            adsr = self._adsr_value(t, total_time)
            
            # Generate wave points
            num_points = 300
            x_vals = np.linspace(0, config["frequency"] * 2 * np.pi, num_points)
            
            # Wave with time offset for scrolling effect
            phase_offset = t * config["frequency"] * 2 * np.pi
            y_vals = np.array([self._wave_value(x + phase_offset) for x in x_vals])
            y_vals *= adsr  # Apply envelope
            
            # Scale to screen coordinates
            x_display = (x_vals / (config["frequency"] * 2 * np.pi)) * config["width"] - config["width"] / 2
            y_display = y_vals * (config["height"] / 2) * 0.8
            
            # Create wave path
            points = [[x_display[i], y_display[i], 0] for i in range(num_points)]
            wave = VMobject()
            wave.set_points_smoothly([np.array(p) for p in points])
            wave.set_stroke(color=config["wave_color"], width=3)
            return wave
        
        wave = always_redraw(get_wave)
        scene.add(wave)
        
        scene.play(
            time_tracker.animate.set_value(total_time),
            run_time=run_time,
            rate_func=linear,
        )
        
        wave.clear_updaters()
        # Keep final state visible
        scene.remove(wave)
        final_wave = get_wave()
        scope.add(final_wave)


class ADSRWaveMultiplication(Component):
    """Visualize ADSR envelope multiplying a waveform.
    
    Shows three rows:
    1. Raw waveform (constant amplitude)
    2. ADSR envelope 
    3. Result (wave × envelope)
    
    This teaches that ADSR is simply amplitude modulation over time.
    """
    
    waveform: str = "sine"
    frequency: float = 4.0
    total_time: float = 4.0
    width: float = 10.0
    row_height: float = 1.8
    
    attack: float = 0.3
    decay: float = 0.4
    sustain: float = 0.6
    release: float = 1.0
    
    wave_color: str = "#58C4DD"
    envelope_color: str = "#FFD93D"
    result_color: str = "#00FF00"
    
    show_labels: bool = True
    show_operators: bool = True
    
    def _adsr_value(self, t: float) -> float:
        """Calculate ADSR envelope value at time t."""
        attack_end = self.attack
        decay_end = attack_end + self.decay
        sustain_end = self.total_time - self.release
        
        if t < 0:
            return 0
        elif t < attack_end:
            return t / self.attack if self.attack > 0 else 1.0
        elif t < decay_end:
            progress = (t - attack_end) / self.decay if self.decay > 0 else 1.0
            return 1.0 - progress * (1.0 - self.sustain)
        elif t < sustain_end:
            return self.sustain
        elif t < self.total_time:
            progress = (t - sustain_end) / self.release if self.release > 0 else 1.0
            return self.sustain * (1.0 - min(progress, 1.0))
        return 0
    
    def _wave_value(self, x: float) -> float:
        """Calculate wave value."""
        if self.waveform == "sine":
            return np.sin(x * 2 * np.pi * self.frequency / self.total_time)
        elif self.waveform == "triangle":
            phase = x * self.frequency / self.total_time
            return 2 * np.abs(2 * (phase - np.floor(phase + 0.5))) - 1
        elif self.waveform == "sawtooth":
            phase = x * self.frequency / self.total_time
            return 2 * (phase - np.floor(phase + 0.5))
        elif self.waveform == "square":
            return np.sign(np.sin(x * 2 * np.pi * self.frequency / self.total_time))
        return np.sin(x * 2 * np.pi * self.frequency / self.total_time)
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the three-row visualization."""
        group = VGroup()
        
        num_points = 500
        x_vals = np.linspace(0, self.total_time, num_points)
        x_display = (x_vals / self.total_time) * self.width - self.width / 2
        
        # Row 1: Raw wave
        raw_wave_y = np.array([self._wave_value(x) for x in x_vals])
        raw_wave_display = raw_wave_y * self.row_height * 0.4
        
        raw_points = [[x_display[i], raw_wave_display[i], 0] for i in range(num_points)]
        raw_wave = VMobject()
        raw_wave.set_points_smoothly([np.array(p) for p in raw_points])
        raw_wave.set_stroke(color=self.wave_color, width=2)
        raw_wave.shift(UP * (self.row_height + 0.5))
        group.add(raw_wave)
        
        # Row 2: ADSR envelope
        envelope_y = np.array([self._adsr_value(x) for x in x_vals])
        envelope_display = envelope_y * self.row_height * 0.4
        
        env_points = [[x_display[i], envelope_display[i], 0] for i in range(num_points)]
        envelope = VMobject()
        envelope.set_points_smoothly([np.array(p) for p in env_points])
        envelope.set_stroke(color=self.envelope_color, width=3)
        group.add(envelope)
        
        # Row 3: Result (wave × envelope)
        result_y = raw_wave_y * envelope_y
        result_display = result_y * self.row_height * 0.4
        
        result_points = [[x_display[i], result_display[i], 0] for i in range(num_points)]
        result_wave = VMobject()
        result_wave.set_points_smoothly([np.array(p) for p in result_points])
        result_wave.set_stroke(color=self.result_color, width=2)
        result_wave.shift(DOWN * (self.row_height + 0.5))
        group.add(result_wave)
        
        # Labels
        if self.show_labels:
            label1 = Text("Raw Wave", font_size=20, color=self.wave_color)
            label1.next_to(raw_wave, LEFT, buff=0.3)
            group.add(label1)
            
            label2 = Text("× Envelope", font_size=20, color=self.envelope_color)
            label2.next_to(envelope, LEFT, buff=0.3)
            group.add(label2)
            
            label3 = Text("= Result", font_size=20, color=self.result_color)
            label3.next_to(result_wave, LEFT, buff=0.3)
            group.add(label3)
        
        # Operator symbols between rows
        if self.show_operators:
            times_symbol = Text("×", font_size=36, color="#FFFFFF")
            times_symbol.move_to(UP * (self.row_height / 2 + 0.25))
            times_symbol.shift(LEFT * (self.width / 2 + 0.8))
            group.add(times_symbol)
            
            equals_symbol = Text("=", font_size=36, color="#FFFFFF")
            equals_symbol.move_to(DOWN * (self.row_height / 2 + 0.25))
            equals_symbol.shift(LEFT * (self.width / 2 + 0.8))
            group.add(equals_symbol)
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group
    
    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        """Animate with a playhead sweeping across all three rows."""
        from manim import ValueTracker, always_redraw, DashedLine
        
        mult_ref = self.ref_name
        if not mult_ref:
            raise ValueError("ADSRWaveMultiplication requires ref_name for animation")
        
        mult = scene.get_ref(mult_ref)
        
        time_tracker = ValueTracker(0)
        
        def get_playhead():
            t = time_tracker.get_value()
            x = (t / run_time) * self.width - self.width / 2
            
            playhead = DashedLine(
                start=[x, self.row_height * 1.8, 0],
                end=[x, -self.row_height * 1.8, 0],
                color="#FFFFFF",
                stroke_width=2,
            )
            return playhead
        
        playhead = always_redraw(get_playhead)
        scene.add(playhead)
        
        scene.play(
            time_tracker.animate.set_value(run_time),
            run_time=run_time,
            rate_func=linear,
        )
        
        playhead.clear_updaters()
        scene.remove(playhead)


class PercussiveVsPadComparison(Component):
    """Side-by-side animated comparison of percussive vs pad ADSR.
    
    Shows two oscilloscopes with different ADSR settings running
    simultaneously, demonstrating how envelope shapes character.
    """
    
    waveform: str = "sine"
    width: float = 5.5
    height: float = 3.0
    spacing: float = 1.0
    
    # Percussive settings (left)
    perc_attack: float = 0.05
    perc_decay: float = 0.3
    perc_sustain: float = 0.0
    perc_release: float = 0.1
    perc_color: str = "#FF6B6B"
    perc_label: str = "PERCUSSIVE"
    
    # Pad settings (right)
    pad_attack: float = 0.8
    pad_decay: float = 0.3
    pad_sustain: float = 0.7
    pad_release: float = 1.2
    pad_color: str = "#4ECDC4"
    pad_label: str = "PAD"
    
    show_descriptions: bool = True
    
    def build(self, scene: "DeclarativeScene") -> Mobject:
        """Build the side-by-side comparison."""
        group = VGroup()
        
        # Left screen (percussive)
        left_screen = Rectangle(
            width=self.width,
            height=self.height,
            fill_color="#110500",
            fill_opacity=0.8,
            stroke_color=self.perc_color,
            stroke_width=2,
        )
        left_screen.shift(LEFT * (self.width / 2 + self.spacing / 2))
        group.add(left_screen)
        
        left_label = Text(self.perc_label, font_size=24, color=self.perc_color, weight=BOLD)
        left_label.next_to(left_screen, UP, buff=0.15)
        group.add(left_label)
        
        if self.show_descriptions:
            left_desc = Text(
                f"Attack: {self.perc_attack}s\nDecay: {self.perc_decay}s\nSustain: {self.perc_sustain}",
                font_size=16,
                color=self.perc_color,
            )
            left_desc.next_to(left_screen, DOWN, buff=0.15)
            group.add(left_desc)
        
        # Right screen (pad)
        right_screen = Rectangle(
            width=self.width,
            height=self.height,
            fill_color="#001111",
            fill_opacity=0.8,
            stroke_color=self.pad_color,
            stroke_width=2,
        )
        right_screen.shift(RIGHT * (self.width / 2 + self.spacing / 2))
        group.add(right_screen)
        
        right_label = Text(self.pad_label, font_size=24, color=self.pad_color, weight=BOLD)
        right_label.next_to(right_screen, UP, buff=0.15)
        group.add(right_label)
        
        if self.show_descriptions:
            right_desc = Text(
                f"Attack: {self.pad_attack}s\nSustain: {self.pad_sustain}\nRelease: {self.pad_release}s",
                font_size=16,
                color=self.pad_color,
            )
            right_desc.next_to(right_screen, DOWN, buff=0.15)
            group.add(right_desc)
        
        # Store config for animation
        group._comparison_config = {
            "width": self.width,
            "height": self.height,
            "spacing": self.spacing,
            "waveform": self.waveform,
            "perc": {
                "attack": self.perc_attack,
                "decay": self.perc_decay,
                "sustain": self.perc_sustain,
                "release": self.perc_release,
                "color": self.perc_color,
            },
            "pad": {
                "attack": self.pad_attack,
                "decay": self.pad_decay,
                "sustain": self.pad_sustain,
                "release": self.pad_release,
                "color": self.pad_color,
            },
        }
        
        if self.ref_name:
            scene.register_ref(self.ref_name, group)
        
        return group
    
    def _adsr_value(self, t: float, total_time: float, attack: float, decay: float, sustain: float, release: float) -> float:
        """Calculate ADSR envelope value."""
        attack_end = attack
        decay_end = attack_end + decay
        sustain_end = total_time - release
        
        if t < 0:
            return 0
        elif t < attack_end:
            return t / attack if attack > 0 else 1.0
        elif t < decay_end:
            progress = (t - attack_end) / decay if decay > 0 else 1.0
            return 1.0 - progress * (1.0 - sustain)
        elif t < sustain_end:
            return sustain
        elif t < total_time:
            progress = (t - sustain_end) / release if release > 0 else 1.0
            return sustain * (1.0 - min(progress, 1.0))
        return 0
    
    def _wave_value(self, x: float, waveform: str) -> float:
        """Calculate wave value."""
        if waveform == "sine":
            return np.sin(x)
        elif waveform == "triangle":
            return 2 * np.abs(2 * (x / (2 * np.pi) - np.floor(x / (2 * np.pi) + 0.5))) - 1
        elif waveform == "sawtooth":
            return 2 * (x / (2 * np.pi) - np.floor(x / (2 * np.pi) + 0.5))
        elif waveform == "square":
            return np.sign(np.sin(x))
        return np.sin(x)
    
    def animate(
        self,
        scene: "DeclarativeScene",
        *,
        run_time: float,
        params: Optional[dict] = None,
    ) -> None:
        """Animate both oscilloscopes simultaneously."""
        from manim import ValueTracker, always_redraw
        
        comp_ref = self.ref_name
        if not comp_ref:
            raise ValueError("PercussiveVsPadComparison requires ref_name for animation")
        
        comp = scene.get_ref(comp_ref)
        config = comp._comparison_config
        
        time_tracker = ValueTracker(0)
        freq = 4  # Wave frequency
        
        def make_wave(side: str):
            def get_wave():
                t = time_tracker.get_value()
                adsr_config = config["perc"] if side == "left" else config["pad"]
                
                adsr = self._adsr_value(
                    t, run_time,
                    adsr_config["attack"],
                    adsr_config["decay"],
                    adsr_config["sustain"],
                    adsr_config["release"],
                )
                
                # Generate wave
                num_points = 200
                x_vals = np.linspace(0, freq * 2 * np.pi, num_points)
                phase = t * freq * 2 * np.pi
                y_vals = np.array([self._wave_value(x + phase, config["waveform"]) for x in x_vals])
                y_vals *= adsr
                
                # Scale to screen
                half_w = config["width"] * 0.45
                half_h = config["height"] * 0.4
                x_display = (x_vals / (freq * 2 * np.pi)) * (half_w * 2) - half_w
                y_display = y_vals * half_h
                
                # Offset for side
                x_offset = -(config["width"] / 2 + config["spacing"] / 2) if side == "left" else (config["width"] / 2 + config["spacing"] / 2)
                x_display += x_offset
                
                points = [[x_display[i], y_display[i], 0] for i in range(num_points)]
                wave = VMobject()
                wave.set_points_smoothly([np.array(p) for p in points])
                wave.set_stroke(color=adsr_config["color"], width=3)
                return wave
            return get_wave
        
        left_wave = always_redraw(make_wave("left"))
        right_wave = always_redraw(make_wave("right"))
        
        scene.add(left_wave, right_wave)
        
        scene.play(
            time_tracker.animate.set_value(run_time),
            run_time=run_time,
            rate_func=linear,
        )
        
        left_wave.clear_updaters()
        right_wave.clear_updaters()
        scene.remove(left_wave, right_wave)
