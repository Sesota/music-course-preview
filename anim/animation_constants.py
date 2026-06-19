"""Centralized constants for Strudel lesson animations.

Grouping the most common font sizes, layout dimensions, and timing values
keeps the scene files readable and makes it easier to maintain a consistent
visual language across lessons.
"""

import colorsys
from typing import List, Optional, Sequence, Tuple, TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - used only for type checking
    from anim.pattern_utils import PatternMetadata


class Typography:
    """Font sizes that show up across multiple scenes."""

    TITLE = 48
    SUBTITLE = 28
    SECTION = 42
    EXPLANATION = 32
    LABEL = 24
    SMALL_LABEL = 20
    COUNTER = 40
    INFO = 28
    DEBUG = 18


class AudioLevels:
    """Shared gain values for pre-rendered pattern audio."""

    REFERENCE_GAIN = 0.55
    REFERENCE_MORPH_GAIN = 0.60


class ReferencePattern:
    """Magic numbers behind the reference pattern visualizations."""

    MINI_NOTATION = "bd*4, ~ sn ~ sn, hh*8"

    # Timeline layout
    TIMELINE_WIDTH = 10.0
    TIMELINE_HEIGHT = 3.0
    TIMELINE_LABEL_X_OFFSET = 6.0
    DEFAULT_TIMELINE_LABELS: Tuple[str, ...] = ("Kick", "Snare", "Hi-hat")
    DEFAULT_TIMELINE_LABEL_COLORS: Tuple[str, ...] = (
        "#58C4DD",
        "#FFFF00",
        "#AAAAAA",
    )
    DEFAULT_TIMELINE_LABEL_Y_POSITIONS: Tuple[float, ...] = (1.0, 0.0, -1.0)
    TIMELINE_LABELS = DEFAULT_TIMELINE_LABELS
    TIMELINE_LABEL_COLORS = DEFAULT_TIMELINE_LABEL_COLORS
    TIMELINE_LABEL_Y_POSITIONS = DEFAULT_TIMELINE_LABEL_Y_POSITIONS

    # Circular layout
    DEFAULT_CIRCULAR_RADII: Tuple[float, ...] = (1.5, 2.0, 2.5)
    CIRCULAR_RADIUS_BASE = 1.5
    CIRCULAR_RADIUS_STEP = 0.5
    CIRCULAR_RADII = DEFAULT_CIRCULAR_RADII

    # Playheads and highlighting
    LINEAR_PLAYHEAD_WIDTH = TIMELINE_WIDTH
    LINEAR_PLAYHEAD_HEIGHT = TIMELINE_HEIGHT
    CIRCULAR_PLAYHEAD_LENGTH = 2.7
    PLAYHEAD_BUFFER = 0.8
    PLAYHEAD_STEP_SECONDS = 0.4
    PLAYHEAD_RETURN_SECONDS = 0.3
    LINEAR_DOT_HIGHLIGHT_SCALE = 1.45
    CIRCULAR_DOT_HIGHLIGHT_SCALE = 1.5

    # Audio timing
    AUDIO_START_DELAY = 0.8

    @classmethod
    def generate_timeline_labels(cls, metadata: 'Optional[PatternMetadata]' = None) -> List[str]:
        """Return display labels for each layer based on metadata."""

        if metadata and metadata.instrument_names:
            return [name.capitalize() for name in metadata.instrument_names]
        return list(cls.DEFAULT_TIMELINE_LABELS)

    @classmethod
    def generate_timeline_colors(cls, layer_count: int) -> List[str]:
        """Provide enough colors for the requested number of layers."""

        palette = list(cls.DEFAULT_TIMELINE_LABEL_COLORS)
        if layer_count <= len(palette):
            return palette[:layer_count]

        needed = layer_count - len(palette)
        palette.extend(cls._generate_additional_colors(needed, len(palette), layer_count))
        return palette[:layer_count]

    @classmethod
    def generate_timeline_positions(cls, layer_count: int, spacing: float = 1.0) -> List[float]:
        """Return evenly spaced Y positions centered around zero."""

        if layer_count <= 0:
            return []
        offset = (layer_count - 1) / 2
        return [(offset - idx) * spacing for idx in range(layer_count)]

    @classmethod
    def generate_circular_radii(
        cls,
        layer_count: int,
        base_radius: Optional[float] = None,
        step: Optional[float] = None,
    ) -> List[float]:
        """Return concentric radii sized for the layer count."""

        if layer_count <= 0:
            return []
        base = cls.CIRCULAR_RADIUS_BASE if base_radius is None else base_radius
        increment = cls.CIRCULAR_RADIUS_STEP if step is None else step
        return [base + idx * increment for idx in range(layer_count)]

    @staticmethod
    def calculate_radius_thresholds(radii: Sequence[float]) -> List[float]:
        """Return the midpoints between each pair of radii."""

        return [
            (radii[idx] + radii[idx + 1]) / 2
            for idx in range(len(radii) - 1)
        ]

    @staticmethod
    def _generate_additional_colors(count: int, start_index: int, total: int) -> List[str]:
        if count <= 0:
            return []
        return [
            ReferencePattern._hsl_to_hex((start_index + idx) / max(total, 1))
            for idx in range(count)
        ]

    @staticmethod
    def _hsl_to_hex(hue_fraction: float) -> str:
        r, g, b = colorsys.hls_to_rgb(hue_fraction % 1.0, 0.6, 0.65)
        return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


class MorphView:
    """Defaults used by the linear-to-circular morph scene."""

    TIMELINE_WIDTH = 8.0
    TIMELINE_HEIGHT = 2.5
    CIRCULAR_RADII: Tuple[float, float, float] = (1.3, 1.7, 2.1)
    SIDE_BY_SIDE_LINEAR_WIDTH = 5.0
    SIDE_BY_SIDE_LINEAR_HEIGHT = 2.0
    SIDE_BY_SIDE_CIRCULAR_RADII: Tuple[float, float, float] = (0.8, 1.1, 1.4)
    SIDE_BY_SIDE_HORIZONTAL_SHIFT = 3.0
    SIDE_BY_SIDE_LINEAR_SHIFT = 3.5
    SIDE_BY_SIDE_LINEAR_OFFSET = 0.5
    SIDE_BY_SIDE_CIRCULAR_LABEL_Y = 2.0
    SIDE_BY_SIDE_PLAYHEAD_LENGTH = 1.5
    SIDE_BY_SIDE_LOOP_COUNT = 2
    SIDE_BY_SIDE_CLEANUP_FADE = 1.0
    SIDE_BY_SIDE_INTRO_FADE = 1.2
    SIDE_BY_SIDE_PLAYHEAD_FADE = 1.0
    PLAYHEAD_LENGTH = 2.3
    ROTATION_SECONDS = 2.4
    SIDE_BY_SIDE_DURATION = 2.5
    HIGHLIGHT_DURATION = 0.2
    LINEAR_HIGHLIGHT_SCALE = 1.4
    CIRCULAR_HIGHLIGHT_SCALE = 1.3


class CycleClockLayout:
    """Dimensions shared by the cycle clock scenes."""

    RADIUS = 2.5
    HAND_LENGTH = 2.3
    LABEL_RADIUS = 2.6
    CPS_ROTATION_SECONDS = 4.0
    CPS_HAND_LENGTH = 2.3
    CPS_ROTATION_PER_CYCLE = 2 * 3.141592653589793
    EVENT_RADIUS = 2.0
    EVENT_HAND_LENGTH = 1.8
