"""
Reference Pattern Utilities
Helper functions for visualizing the reference pattern "bd*4, ~ sn ~ sn, hh*8"
"""

import json
import re
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import List, Tuple

import numpy as np
from anim.animation_constants import ReferencePattern
from manim import (
    VGroup,
    Line,
    LEFT,
    RIGHT,
    UP,
    DOWN,
    Dot,
    Circle,
    PI,
    TAU,
    WHITE,
    Animation,
    Succession,
    Wait,
    Indicate,
    ORIGIN,
)


@dataclass(frozen=True)
class PatternMetadata:
    """Structured data returned from the Strudel metadata CLI."""

    pattern_text: str
    layer_count: int
    layer_strings: List[str]
    instrument_names: List[str]
    raw_instrument_names: List[str]
    events_per_layer: List[int]
    total_events: int
    events: List[Tuple[str, str, str]]


@lru_cache(maxsize=32)
def extract_pattern_metadata(pattern_text: str) -> PatternMetadata:
    """Invoke the Strudel CLI wrapper to extract pattern metadata."""

    cli_path = Path(__file__).resolve().parent / 'strudel_metadata_cli.mjs'

    if not cli_path.exists():
        raise RuntimeError(
            f"Strudel CLI wrapper not found at {cli_path}. "
            "Ensure Step 0 of the decoupling plan has been completed."
        )

    try:
        result = subprocess.run(
            ['node', str(cli_path), pattern_text],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Strudel CLI timed out parsing pattern: {pattern_text}") from exc
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr or ''
        raise RuntimeError(
            "Strudel CLI failed with code "
            f"{exc.returncode}: {stderr.strip() or 'No stderr output'}"
        ) from exc

    stdout = result.stdout.strip()
    json_start = stdout.find('{')
    json_end = stdout.rfind('}')

    if json_start == -1 or json_end == -1:
        raise RuntimeError(
            "Strudel CLI did not return valid JSON. "
            f"Stdout was: {stdout or '<empty>'}"
        )

    payload = stdout[json_start:json_end + 1]

    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Invalid JSON received from Strudel CLI. "
            f"Payload: {payload}"
        ) from exc

    if 'error' in data:
        raise RuntimeError(f"Strudel parser reported error: {data['error']}")

    try:
        events = [
            (event['value'], event['start'], event['end'])
            for event in data.get('events', [])
        ]

        return PatternMetadata(
            pattern_text=data['pattern_text'],
            layer_count=data['layer_count'],
            layer_strings=data['layer_strings'],
            instrument_names=data['instrument_names'],
            raw_instrument_names=data['raw_instrument_names'],
            events_per_layer=data['events_per_layer'],
            total_events=data['total_events'],
            events=events,
        )
    except KeyError as exc:
        raise RuntimeError(
            "Strudel CLI output was missing expected fields. "
            f"Missing key: {exc.args[0]}"
        ) from exc


def get_layer_count(pattern_text: str) -> int:
    """Convenience wrapper to return the number of layers in a pattern."""

    return extract_pattern_metadata(pattern_text).layer_count


def get_instrument_names(pattern_text: str) -> List[str]:
    """Convenience wrapper to return readable instrument names."""

    return extract_pattern_metadata(pattern_text).instrument_names


class PatternParser:
    """Parse Strudel mini-notation patterns into event lists"""

    @staticmethod
    def parse_mini_notation(pattern_string: str) -> List[Tuple[str, float, int]]:
        """
        Parse mini-notation pattern into structured event list.

        Args:
            pattern_string: e.g., "bd*4, ~ sn ~ sn, hh*8"

        Returns:
            List of (sound_name, time_position, layer_index) tuples
            time_position is 0.0 to 1.0 (fraction of cycle)
        """
        # Split by comma to get layers
        layers = [layer.strip() for layer in pattern_string.split(',')]
        all_events = []

        for layer_idx, layer in enumerate(layers):
            events = PatternParser._parse_layer(layer, layer_idx)
            all_events.extend(events)

        return all_events

    @staticmethod
    def _parse_layer(layer: str, layer_idx: int) -> List[Tuple[str, float, int]]:
        """Parse a single layer like 'bd*4' or '~ sn ~ sn'"""
        events = []

        # Handle multiplication notation: "bd*4" → ["bd", "bd", "bd", "bd"]
        if '*' in layer:
            match = re.match(r'(\w+)\*(\d+)', layer.strip())
            if match:
                sound = match.group(1)
                count = int(match.group(2))
                # Evenly distribute events
                for i in range(count):
                    time_pos = i / count
                    events.append((sound, time_pos, layer_idx))
                return events

        # Handle space-separated sounds with rests: "~ sn ~ sn"
        parts = layer.split()
        num_parts = len(parts)

        for i, part in enumerate(parts):
            if part != '~':  # ~ is a rest
                time_pos = i / num_parts
                events.append((part, time_pos, layer_idx))

        return events

    @staticmethod
    def get_layer_sounds(pattern_string: str) -> List[str]:
        """Extract the main sound from each layer"""
        layers = [layer.strip() for layer in pattern_string.split(',')]
        sounds = []

        for layer in layers:
            # Get first non-rest sound
            for part in layer.split():
                if part != '~':
                    # Remove multiplication
                    sound = re.sub(r'\*\d+', '', part)
                    sounds.append(sound)
                    break

        return sounds


class ReferencePatternVisualizer:
    """Create visualizations for reference patterns with dynamic layers."""

    @classmethod
    def create_linear_timeline(
        cls,
        pattern: str,
        width=ReferencePattern.TIMELINE_WIDTH,
        height=ReferencePattern.TIMELINE_HEIGHT,
        metadata: PatternMetadata | None = None,
    ):
        """
        Create DAW-style linear timeline with three lanes.

        Returns VGroup containing timeline, grid, and event dots.
        """
        metadata = metadata or extract_pattern_metadata(pattern)
        layer_count = max(1, metadata.layer_count)
        colors = ReferencePattern.generate_timeline_colors(layer_count)
        lane_positions = cls._lane_positions(layer_count, height)
        lane_spacing = height / (layer_count + 1)
        grid_extent = max(abs(pos) for pos in lane_positions) + lane_spacing * 0.5
        timeline_group = VGroup()

        # Parse pattern
        events = PatternParser.parse_mini_notation(pattern)

        # Create base timeline (horizontal line)
        base_line = Line(
            LEFT * width/2,
            RIGHT * width/2,
            color='#444444',
            stroke_width=2
        )
        timeline_group.add(base_line)

        # Draw lane separators
        for y_pos in lane_positions:
            if abs(y_pos) > 1e-6:
                lane_line = Line(
                    LEFT * width/2 + UP * y_pos,
                    RIGHT * width/2 + UP * y_pos,
                    color='#333333',
                    stroke_width=1
                )
                timeline_group.add(lane_line)

        # Draw grid (beat divisions)
        beats = 4
        for i in range(beats + 1):
            x_pos = (i / beats - 0.5) * width
            grid_line = Line(
                np.array([x_pos, -grid_extent, 0]),
                np.array([x_pos, grid_extent, 0]),
                color='#222222',
                stroke_width=1,
                stroke_opacity=0.3
            )
            timeline_group.add(grid_line)

        # Add events as dots
        dots = VGroup()
        for sound, time_pos, layer_idx in events:
            x_pos = (time_pos - 0.5) * width
            lane_index = min(layer_idx, len(lane_positions) - 1)
            y_pos = lane_positions[lane_index]
            color = colors[lane_index % len(colors)]

            dot = Dot(
                point=np.array([x_pos, y_pos, 0]),
                color=color,
                radius=0.15
            )
            dots.add(dot)

        timeline_group.add(dots)

        return timeline_group, dots

    @classmethod
    def create_playhead(
        cls,
        width=ReferencePattern.LINEAR_PLAYHEAD_WIDTH,
        height=ReferencePattern.LINEAR_PLAYHEAD_HEIGHT,
    ):
        """Create vertical playhead for timeline sweep"""
        lane_spacing = height / 4
        playhead = Line(
            DOWN * lane_spacing * 1.5,
            UP * lane_spacing * 1.5,
            color=WHITE,
            stroke_width=4,
            stroke_opacity=0.8
        )
        playhead.move_to(LEFT * width/2)
        return playhead

    @classmethod
    def create_circular_view(
        cls,
        pattern: str,
        radii=None,
        metadata: PatternMetadata | None = None,
    ):
        """
        Create circular cycle view with concentric circles.

        Returns VGroup containing circles and event dots.
        """
        metadata = metadata or extract_pattern_metadata(pattern)
        layer_count = max(1, metadata.layer_count)
        if radii is None:
            radii = ReferencePattern.generate_circular_radii(layer_count)
        else:
            radii = list(radii)
            if len(radii) < layer_count:
                if not radii:
                    radii.append(ReferencePattern.CIRCULAR_RADIUS_BASE)
                if len(radii) >= 2:
                    step = radii[-1] - radii[-2]
                    if step <= 0:
                        step = ReferencePattern.CIRCULAR_RADIUS_STEP
                else:
                    step = ReferencePattern.CIRCULAR_RADIUS_STEP
                while len(radii) < layer_count:
                    radii.append(radii[-1] + step)
        cycle_group = VGroup()

        # Parse pattern
        events = PatternParser.parse_mini_notation(pattern)
        colors = ReferencePattern.generate_timeline_colors(layer_count)

        # Create concentric circles
        for layer_idx, radius in enumerate(radii[:layer_count]):
            color = colors[layer_idx % len(colors)]

            circle = Circle(
                radius=radius,
                color=color,
                stroke_width=3,
                stroke_opacity=0.5
            )
            cycle_group.add(circle)

        # Add events as dots
        dots = VGroup()
        for sound, time_pos, layer_idx in events:
            # Convert time position to angle (0 = top, counter-clockwise)
            angle = PI / 2 + time_pos * TAU

            lane_index = min(layer_idx, len(radii) - 1)
            radius = radii[lane_index]
            color = colors[lane_index % len(colors)]

            # Calculate position on circle
            pos = np.array([
                radius * np.cos(angle),
                radius * np.sin(angle),
                0
            ])

            dot = Dot(
                point=pos,
                color=color,
                radius=0.15
            )
            dots.add(dot)

        cycle_group.add(dots)

        return cycle_group, dots

    @staticmethod
    def _lane_positions(layer_count: int, height: float) -> List[float]:
        spacing = height / (layer_count + 1)
        return ReferencePattern.generate_timeline_positions(layer_count, spacing)

    @classmethod
    def create_circular_playhead(
        cls,
        length=ReferencePattern.CIRCULAR_PLAYHEAD_LENGTH,
        start_angle=None,
    ):
        """Create rotating playhead (clock hand) for circular view"""
        if start_angle is None:
            start_angle = PI/2

        direction = np.array([
            np.cos(start_angle),
            np.sin(start_angle),
            0
        ])

        playhead = Line(
            ORIGIN,
            direction * length,
            color=WHITE,
            stroke_width=6,
            stroke_opacity=0.8
        )
        playhead.add_tip(tip_length=0.2)
        return playhead

    @staticmethod
    def build_dot_highlight_animations(
        dots: VGroup,
        events: List[Tuple[str, float, int]],
        total_duration: float,
        highlight_duration: float | None = None,
        scale_factor: float = 1.5,
        color=WHITE,
    ) -> List[Animation]:
        """Create Succession animations that highlight dots over the given duration."""
        if total_duration <= 0:
            raise ValueError("total_duration must be positive to schedule highlights")

        if highlight_duration is None:
            highlight_duration = min(0.25, max(0.1, total_duration / 8))
        else:
            highlight_duration = max(0.01, min(highlight_duration, total_duration))

        animations: List[Animation] = []
        for dot, (_, time_pos, _) in zip(dots, events):
            start_delay = max(0.0, time_pos) * total_duration
            end_delay = max(0.0, total_duration - start_delay - highlight_duration)
            animations.append(
                Succession(
                    Wait(start_delay),
                    Indicate(
                        dot,
                        scale_factor=scale_factor,
                        color=color,
                        run_time=highlight_duration
                    ),
                    Wait(end_delay)
                )
            )

        return animations
