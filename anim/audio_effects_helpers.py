"""Shared helpers for the Lesson 01 audio effects animation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable

FX_CPS = 0.9
FX_CYCLES = 4
FX_TAIL = 0.6
FX_AUDIO_GAIN = 0.9
FX_AUDIO_DURATION = 2.4
FX_AUDIO_GAP = 0.25


def build_kick_pattern(*, effect: str = "") -> str:
    """Return the simple kick pattern used for all audio demos."""

    base = 's("bd*4")'
    return f"{base}{effect}" if effect else base


FX_BASE_PATTERN = build_kick_pattern()


EFFECT_PATTERNS: Dict[str, str] = {
    "cutoff_bright": build_kick_pattern(),
    "cutoff_balanced": build_kick_pattern(effect=".cutoff(4200)"),
    "cutoff_dark": build_kick_pattern(effect=".cutoff(1200)"),
    "shape_clean": build_kick_pattern(),
    "shape_warm": build_kick_pattern(effect=".shape(0.2)"),
    "shape_grit": build_kick_pattern(effect=".shape(0.5)"),
    "shape_fuzz": build_kick_pattern(effect=".shape(0.8)"),
    "reverb_dry": build_kick_pattern(),
    "reverb_room": build_kick_pattern(effect=".room(0.4).size(0.5)"),
    "reverb_hall": build_kick_pattern(effect=".room(0.9).size(0.9)"),
}


@dataclass(frozen=True)
class EffectVariant:
    key: str
    label: str
    description: str


CUTOFF_VARIANTS = (
    EffectVariant("cutoff_bright", "Bright", "No filter"),
    EffectVariant("cutoff_balanced", "Balanced", "cutoff(4200)"),
    EffectVariant("cutoff_dark", "Dark", "cutoff(1200)"),
)

SHAPE_VARIANTS = (
    EffectVariant("shape_clean", "Clean", "shape(0)"),
    EffectVariant("shape_warm", "Warm", "shape(0.2)"),
    EffectVariant("shape_grit", "Grit", "shape(0.5)"),
    EffectVariant("shape_fuzz", "Fuzz", "shape(0.8)"),
)

REVERB_VARIANTS = (
    EffectVariant("reverb_dry", "Dry", "room(0)"),
    EffectVariant("reverb_room", "Studio", "room(0.4).size(0.5)"),
    EffectVariant("reverb_hall", "Hall", "room(0.9).size(0.9)"),
)


def get_effect_pattern(key: str) -> str:
    try:
        return EFFECT_PATTERNS[key]
    except KeyError as exc:  # pragma: no cover - defensive
        raise KeyError(f"Unknown audio effect key '{key}'") from exc


def iter_effect_patterns(keys: Iterable[str]):
    for key in keys:
        yield key, get_effect_pattern(key)
