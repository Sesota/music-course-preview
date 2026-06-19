"""Helper utilities for reference pattern visualizations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple

import numpy as np
from manim import (
    FadeIn,
    FadeOut,
    ORIGIN,
    PI,
    TAU,
    ValueTracker,
    VGroup,
    VMobject,
    smooth,
)

from anim.animation_constants import ReferencePattern
from anim.pattern_utils import (
    PatternParser,
    ReferencePatternVisualizer,
    extract_pattern_metadata,
)


@dataclass(frozen=True)
class PatternVisualContext:
    """Precomputed metadata and events for a Strudel pattern."""

    pattern_text: str

    def metadata(self):
        return extract_pattern_metadata(self.pattern_text)

    def events(self):
        return PatternParser.parse_mini_notation(self.pattern_text)


def build_linear_timeline(pattern_text: str, width: float, height: float):
    """Create a linear timeline and its dots using the shared visualizer."""

    metadata = extract_pattern_metadata(pattern_text)
    timeline, dots = ReferencePatternVisualizer.create_linear_timeline(
        pattern_text,
        width=width,
        height=height,
        metadata=metadata,
    )
    return timeline, dots, metadata


def wrap_timeline_into_circle(
    scene,
    *,
    pattern_text: str,
    timeline_width: float,
    timeline_height: float,
    timeline,
    timeline_dots,
    radii: Sequence[float],
    mirror_lines: bool,
    events: Sequence[Tuple[str, float, int]],
    layer_count: int,
    run_time: float = 2.4,
):
    """Animate a linear timeline into circular form, returning guides + dots."""

    wrap_progress = ValueTracker(0)
    wrap_guides = _create_wrap_guides(
        width=timeline_width,
        height=timeline_height,
        radii=radii,
        progress=wrap_progress,
        layer_count=layer_count,
        mirror_lines=mirror_lines,
    )

    for dot, (_, time_pos, layer_idx) in zip(timeline_dots, events):
        guide = wrap_guides[layer_idx]
        dot.add_updater(
            lambda d, g=guide, t=time_pos: d.move_to(g.point_from_proportion(t))
        )

    scene.play(FadeIn(wrap_guides), FadeOut(timeline), run_time=0.3)
    scene.play(
        wrap_progress.animate.set_value(1),
        rate_func=smooth,
        run_time=run_time,
    )

    for guide in wrap_guides:
        guide.clear_updaters()
    for dot in timeline_dots:
        dot.clear_updaters()

    return wrap_guides, timeline_dots


def resolve_radii(template: Sequence[float], layer_count: int) -> List[float]:
    if layer_count <= 0:
        return []
    if not template:
        return ReferencePattern.generate_circular_radii(layer_count)
    if layer_count <= len(template):
        return list(template[:layer_count])

    radii = list(template)
    step = template[1] - template[0] if len(template) > 1 else ReferencePattern.CIRCULAR_RADIUS_STEP
    while len(radii) < layer_count:
        radii.append(radii[-1] + step)
    return radii


def _create_wrap_guides(
    width: float,
    height: float,
    radii: Sequence[float],
    progress: ValueTracker,
    layer_count: int,
    mirror_lines: bool = False,
) -> VGroup:
    spacing = height / (layer_count + 1)
    lane_positions = ReferencePattern.generate_timeline_positions(layer_count, spacing)
    colors = ReferencePattern.generate_timeline_colors(layer_count)

    guides = VGroup()
    for idx, (lane_y, radius) in enumerate(zip(lane_positions, radii)):
        line_points = _sample_line_points(width, lane_y)
        circle_points = _sample_circle_points(radius)
        if mirror_lines:
            line_points[:, 0] *= -1

        guide = VMobject(color=colors[idx % len(colors)])
        guide.set_points_smoothly(line_points)

        def updater(mobj, lp=line_points, cp=circle_points):
            alpha = progress.get_value()
            blended = lp * (1 - alpha) + cp * alpha
            mobj.set_points_smoothly(blended)

        guide.add_updater(updater)
        guides.add(guide)

    return guides


def _sample_line_points(width: float, lane_y: float, samples: int = 80):
    t = np.linspace(0, 1, samples)
    x = (t - 0.5) * width
    y = np.full_like(x, lane_y)
    z = np.zeros_like(x)
    return np.column_stack([x, y, z])


def _sample_circle_points(radius: float, samples: int = 80):
    t = np.linspace(0, 1, samples)
    angles = PI / 2 + t * TAU
    x = radius * np.cos(angles)
    y = radius * np.sin(angles)
    z = np.zeros_like(x)
    return np.column_stack([x, y, z])
