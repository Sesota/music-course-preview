"""Structural Protocols used to narrow types inside the video DSL runtime.

These are lightweight Protocols (PEP 544) that express the small set of
attributes components expose at runtime. They are used to provide clearer
static types in implementations and to enable callers to assume attribute
presence rather than defensively using getattr everywhere.
"""

from __future__ import annotations

from typing import Protocol, List, Optional, Any
import numpy as np
from manim.mobject.mobject import Mobject


class HasPatternMetadata(Protocol):
    pattern_metadata: Any


class HasBeatCenters(Protocol):
    beat_centers: List[np.ndarray]


class HasSymbolGroups(Protocol):
    symbol_specs: List[Any]
    symbol_groups: List[Mobject]


class HasHitTimeline(Protocol):
    hit_centers: List[np.ndarray]
    hit_dots: List[Mobject]
    hit_active_flags: Optional[List[bool]]


class HasCounter(Protocol):
    counter_value_mobject: Optional[Mobject]
    counter_value: int
    counter_color: str


class HasSpectrumParts(Protocol):
    spectrum_axes: Any
    spectrum_curve: Any
    cutoff_line: Optional[Any]
    state_label: Optional[Any]
    code_label: Optional[Any]


class HasWaveParts(Protocol):
    wave_axes: Any
    wave_curve: Any
    wave_label: Optional[Any]
    wave_code: Optional[Any]


class HasRoomDetails(Protocol):
    room_details: Any
