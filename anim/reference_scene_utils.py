"""Shared helpers for reference pattern animations."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple, Callable, Any

from anim.animation_constants import ReferencePattern
from manim import DOWN, FadeIn, FadeOut, LaggedStart, LEFT, RIGHT, Text, UL, VGroup, Code
from anim.manim_utils import VoiceoverHelpers
from anim.pattern_utils import PatternMetadata, PatternParser, extract_pattern_metadata


@dataclass(frozen=True)
class ReferencePatternContext:
    """Precomputed data shared across reference pattern scenes."""

    pattern_text: str
    events: Sequence[Tuple[str, float, int]]
    metadata: PatternMetadata


_DEBUG_FONT_SIZE = 26
_DEBUG_COLOR = "#B0B0B0"


def _format_pattern_preview(pattern_text: str, max_chars: int = 64) -> str:
    preview = pattern_text.strip()
    if len(preview) <= max_chars:
        return preview
    return preview[: max_chars - 3] + "..."


def build_reference_debug_overlay(
    scene_name: str,
    pattern_text: str,
    audio_path: Optional[Path],
):
    """Return a text overlay summarizing scene debug info and a code preview widget."""

    audio_label = audio_path.name if audio_path else "N/A"
    pattern_preview = _format_pattern_preview(pattern_text)
    lines = [
        f"Scene: {scene_name}",
        f"Audio File: {audio_label}",
        f"Pattern: {pattern_preview}",
    ]
    texts = [
        Text(line, font_size=_DEBUG_FONT_SIZE, color=_DEBUG_COLOR)
        for line in lines
    ]
    text_group = VGroup(*texts).arrange(DOWN, aligned_edge=LEFT, buff=0.08)

    # Add a compact code preview to act as the code debug widget
    try:
        code_block = Code(
            code_string=pattern_text or "N/A",
            language="javascript",
            tab_width=4,
            add_line_numbers=False,
            background="rectangle",
        )
        code_block.scale(0.35)
        # Place the code preview at the top-left of the video and put text to its right
        code_block.set_opacity(0.95)
    except Exception:
        code_block = None

    if code_block is not None:
        # Position code block in the corner, then place the text group to its right
        code_block.to_corner(UL, buff=0.3)
        text_group.next_to(code_block, RIGHT, aligned_edge=UL, buff=0.06)
        overlay = VGroup(code_block, text_group)
    else:
        # Fallback: place text in the top-left
        overlay = text_group
        overlay.to_corner(UL, buff=0.3)

    overlay.set_opacity(0.9)
    overlay.set_z_index(1000)
    return overlay


def show_reference_debug_overlay(
    scene,
    *,
    scene_name: str,
    pattern_text: str,
    audio_path: Optional[Path],
):
    overlay = build_reference_debug_overlay(scene_name, pattern_text, audio_path)
    scene.play(FadeIn(overlay, run_time=0.2))
    return overlay


def hide_reference_debug_overlay(scene, overlay) -> None:
    if overlay is not None:
        scene.play(FadeOut(overlay, run_time=0.2))


# ============ GENERIC DEBUG OVERLAY API (for non-reference scenes) ============
# Use these helpers for pure Manim scenes that aren't pattern-based.
# They provide the same visual style as reference overlays for consistency.

def build_debug_overlay(
    section_name: str,
    subsection: str = "",
    audio_info: str = "",
) -> VGroup:
    """Build a debug overlay for tracking sections in educational videos.
    
    Args:
        section_name: Main section identifier (e.g., "1. INTRO", "2. MATH")
        subsection: Current subsection being animated (e.g., "Title", "Live Wave")
        audio_info: Audio currently playing (e.g., "220Hz sine", "pattern.wav")
    
    Returns:
        VGroup positioned in top-left corner with z_index=1000
    """
    lines = [f"Section: {section_name}"]
    if subsection:
        lines.append(f"Subsection: {subsection}")
    if audio_info:
        lines.append(f"Audio: {audio_info}")
    
    texts = [
        Text(line, font_size=_DEBUG_FONT_SIZE, color=_DEBUG_COLOR)
        for line in lines
    ]
    overlay = VGroup(*texts).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
    overlay.to_corner(UL, buff=0.3)
    overlay.set_opacity(0.85)
    overlay.set_z_index(1000)
    return overlay


def show_debug_overlay(
    scene,
    section_name: str,
    subsection: str = "",
    audio_info: str = "",
) -> VGroup:
    """Add debug overlay to scene and return it for later updates.
    
    Usage:
        debug = show_debug_overlay(self, "1. INTRO", "Title")
        # ... animations ...
        debug = update_debug_overlay(self, debug, "1. INTRO", "Subtitle")
        # ... more animations ...
        hide_debug_overlay(self, debug)
    """
    overlay = build_debug_overlay(section_name, subsection, audio_info)
    scene.add(overlay)
    return overlay


def update_debug_overlay(
    scene,
    old_overlay: VGroup,
    section_name: str,
    subsection: str = "",
    audio_info: str = "",
) -> VGroup:
    """Replace existing debug overlay with updated info."""
    new_overlay = build_debug_overlay(section_name, subsection, audio_info)
    scene.remove(old_overlay)
    scene.add(new_overlay)
    return new_overlay


def hide_debug_overlay(scene, overlay: Optional[VGroup]) -> None:
    """Remove debug overlay from scene."""
    if overlay is not None:
        scene.remove(overlay)

def initialize_reference_scene(scene, pattern_text: Optional[str] = None) -> ReferencePatternContext:
    """Configure voiceover support and return the baseline pattern context."""

    VoiceoverHelpers.setup_voiceover_service(scene)
    if pattern_text is None:
        pattern_text = ReferencePattern.MINI_NOTATION
    events = PatternParser.parse_mini_notation(pattern_text)
    metadata = extract_pattern_metadata(pattern_text)
    return ReferencePatternContext(pattern_text=pattern_text, events=events, metadata=metadata)


def group_dots_by_layer(dots, timeline_height, layer_count: int) -> List[VGroup]:
    """Split dots into timeline lanes regardless of the number of layers."""

    if layer_count <= 0:
        return []

    lane_spacing = timeline_height / (layer_count + 1)
    offset = (layer_count - 1) / 2
    tolerance = lane_spacing / 2

    lane_positions = [
        (offset - idx) * lane_spacing
        for idx in range(layer_count)
    ]

    grouped = []
    for position in lane_positions:
        grouped.append(VGroup(*[
            d for d in dots if abs(d.get_center()[1] - position) < tolerance
        ]))
    return grouped


def group_dots_by_radius(dots, radii: Sequence[float]) -> List[VGroup]:
    """Split dots into concentric rings that match the provided radii."""

    if not radii:
        return []

    thresholds = ReferencePattern.calculate_radius_thresholds(radii)
    threshold_squares = [threshold ** 2 for threshold in thresholds]

    def radius_squared(dot) -> float:
        x, y, _ = dot.get_center()
        return x ** 2 + y ** 2

    grouped: List[VGroup] = []

    def make_predicate(lower: float | None = None, upper: float | None = None):
        def pred(dot) -> bool:
            r = radius_squared(dot)
            if lower is None:
                assert upper is not None
                return r < upper
            if upper is None:
                return r >= lower
            return lower <= r < upper
        return pred

    for idx in range(len(radii)):
        if idx == 0:
            upper = threshold_squares[0] if threshold_squares else float('inf')
            predicate = make_predicate(None, upper)
        elif idx == len(radii) - 1:
            lower = threshold_squares[-1] if threshold_squares else 0
            predicate = make_predicate(lower, None)
        else:
            lower = threshold_squares[idx - 1]
            upper = threshold_squares[idx]
            predicate = make_predicate(lower, upper)

        grouped.append(VGroup(*[dot for dot in dots if predicate(dot)]))

    return grouped


class BaseReveal:
    """Shared reveal helpers for preparing and restoring groups of dots."""

    @staticmethod
    def prepare_group(group) -> None:
        """Prepare a group of dots for reveal by saving fill/stroke opacities and hiding them.

        Idempotent: marks the group with _reveal_prepared to avoid repeated work.
        """
        try:
            if group._reveal_prepared:
                return
        except AttributeError:
            pass
        for dot in group:
            try:
                prev_fill = dot._layer_reveal_fill
            except AttributeError:
                prev_fill = dot.get_fill_opacity()
            dot._layer_reveal_fill = prev_fill
            try:
                prev_stroke = dot._layer_reveal_stroke
            except AttributeError:
                prev_stroke = dot.get_stroke_opacity()
            dot._layer_reveal_stroke = prev_stroke
            dot.set_fill(opacity=0)
            dot.set_stroke(opacity=0)
        group._reveal_prepared = True

    @staticmethod
    def restore_group(group) -> None:
        """Restore saved fill/stroke opacities for a prepared group of dots."""
        for dot in group:
            try:
                fill_op = dot._layer_reveal_fill
            except AttributeError:
                fill_op = 1.0
            try:
                stroke_op = dot._layer_reveal_stroke
            except AttributeError:
                stroke_op = 1.0
            dot.set_fill(opacity=fill_op)
            dot.set_stroke(opacity=stroke_op)



@dataclass
class LayerAnimationParams:
    """Timing configuration for each layer group's entrance animation."""

    lag_ratio: float = 0.2
    run_time: float = 1.0
    wait_after: float = 0.5


def animate_dots_by_layer(
    scene,
    layer_groups: Sequence[VGroup],
    params: Optional[Sequence[LayerAnimationParams]] = None,
    on_layer_start=None,
):
    """Animate an arbitrary number of layer groups with sensible defaults.

    Optionally accepts a callback that fires before each layer begins animation.
    The callback receives ``(layer_index, LayerAnimationParams, elapsed, total_duration)``
    so integrations can schedule audio or other side effects in sync with the visuals.
    """

    if not layer_groups:
        return

    if params is None:
        params = [
            LayerAnimationParams(
                lag_ratio=0.2 + idx * 0.05,
                run_time=max(0.2, 1.0 - idx * 0.1),
                wait_after=0.5 if idx < len(layer_groups) - 1 else 0.0,
            )
            for idx in range(len(layer_groups))
        ]
    else:
        params = list(params)
        if len(params) != len(layer_groups):
            raise ValueError("params length must match layer_groups length")

    for dots in layer_groups:
        BaseReveal.prepare_group(dots)

    total_duration = sum(param.run_time + param.wait_after for param in params)
    elapsed = 0.0

    for idx, (dots, param) in enumerate(zip(layer_groups, params)):
        if on_layer_start is not None:
            on_layer_start(idx, param, elapsed, total_duration)
        scene.play(
            LaggedStart(
                *[FadeIn(dot, scale=1.05, run_time=max(0.1, param.run_time * 0.8)) for dot in dots],
                lag_ratio=param.lag_ratio,
            ),
            run_time=param.run_time,
        )
        BaseReveal.restore_group(dots)
        elapsed += param.run_time
        if param.wait_after > 0:
            scene.wait(param.wait_after)
            elapsed += param.wait_after


_AUDIO_DIRECTORY = Path(__file__).resolve().parent.parent / "public/anim/audio"


def get_pattern_audio_path(pattern_text: str, short: bool = False) -> Path:
    """Return an audio file path for the provided pattern with fallbacks."""

    sanitized = re.sub(r'[^a-z0-9]+', '_', pattern_text.lower()).strip('_') or 'reference'
    suffix = '_short' if short else ''
    candidate = _AUDIO_DIRECTORY / f"pattern_{sanitized}{suffix}.wav"
    fallback = _AUDIO_DIRECTORY / f"lesson01_reference_pattern{suffix}.wav"
    return candidate if candidate.exists() else fallback
