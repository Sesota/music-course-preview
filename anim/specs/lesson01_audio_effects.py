"""Declarative spec for Lesson 01's audio effects animation."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable, List

from animation_constants import AudioLevels, Typography
from audio_effects_helpers import (
    CUTOFF_VARIANTS,
    FX_AUDIO_DURATION,
    FX_AUDIO_GAP,
    FX_BASE_PATTERN,
    FX_CPS,
    FX_CYCLES,
    FX_TAIL,
    REVERB_VARIANTS,
    SHAPE_VARIANTS,
    get_effect_pattern,
)
from video_dsl import (
    Animate,
    Audio,
    Create,
    DeclarativeScene,
    FadeIn,
    FadeOut,
    Scene,
    Video,
    Write,
)
from video_dsl.components import (
    BeforeAfterAudioBanner,
    FrequencySpectrumSweep,
    RoomRippleComparison,
    RoomSpec,
    Subtitle,
    Title,
    WaveformClippingDemo,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def build_audio_playbacks(
    video: Video,
    keys: Iterable[str],
    *,
    loop: bool = False,
    target_duration: float | None = None,
) -> List:
    if loop and target_duration is None:
        raise ValueError("looping playback requires a target_duration")

    playbacks: List = []
    ordered_keys = list(keys)
    if not ordered_keys:
        return playbacks

    offset = 0.0
    idx = 0
    max_duration = target_duration if target_duration is not None else float("inf")
    while offset < max_duration:
        key = ordered_keys[idx % len(ordered_keys)]
        playbacks.append(
            video.audio.play(
                start_after=offset,
                duration=FX_AUDIO_DURATION,
                fade_out=0.2,
                pattern=get_effect_pattern(key),
                pattern_cps=FX_CPS,
                pattern_cycles=FX_CYCLES,
                pattern_tail=FX_TAIL,
                pattern_mode="js",
            )
        )
        offset += FX_AUDIO_DURATION + FX_AUDIO_GAP
        idx += 1
        if not loop and target_duration is None and idx >= len(ordered_keys):
            break
    return playbacks


video = Video(
    title="Lesson 01 · Audio Effects Playground",
    duration=58,
    pattern=FX_BASE_PATTERN,
    audio=Audio(
        pattern_file="lesson01_audio_effects_voiceover.wav",
        voiceover_service="silent",
        gain=AudioLevels.REFERENCE_GAIN,
    ),
)

cutoff_values = [8000, 4200, 1200]
cutoff_labels = [variant.label for variant in CUTOFF_VARIANTS]
cutoff_codes = [variant.description for variant in CUTOFF_VARIANTS]
shape_values = [0.0, 0.2, 0.5, 0.8]
shape_labels = [variant.label for variant in SHAPE_VARIANTS]
shape_codes = [variant.description for variant in SHAPE_VARIANTS]
reverb_rooms = [
    RoomSpec(label="room(0)", description="Dry"),
    RoomSpec(label="room(0.4).size(0.5)", description="Studio", ripple_count=4),
    RoomSpec(
        label="room(0.9).size(0.9)",
        description="Hall",
        width=4.5,
        height=3.2,
        ripple_count=5,
    ),
]

cutoff_audio_cycle = [
    "cutoff_bright",
    "cutoff_balanced",
    "cutoff_bright",
    "cutoff_dark",
]
shape_audio_cycle = ["shape_clean", "shape_grit", "shape_clean", "shape_fuzz"]
reverb_audio_cycle = ["reverb_dry", "reverb_room", "reverb_dry", "reverb_hall"]

video.scenes = [
    Scene(
        name="intro",
        duration=5,
        voiceover="Audio effects transform the same pattern by coloring its tone and space.",
        visuals=[
            Write(
                target=Title(
                    text="Audio Effects Explained",
                    font_size=Typography.SECTION,
                    ref_name="intro_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text='s("bd*4")',
                    font_size=28,
                    ref_name="intro_subtitle",
                ),
                duration=1.0,
            ),
            FadeOut(target="intro_title", duration=0.6),
            FadeOut(target="intro_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="cutoff_demo",
        duration=18,
        voiceover="A low-pass filter smooths the kick's click. Hear the dry hit, then a balanced cutoff, then a darker version.",
        audio=build_audio_playbacks(
            video,
            cutoff_audio_cycle,
            loop=True,
            target_duration=17.0,
        ),
        visuals=[
            Write(
                target=Title(
                    text="Low-pass filter",
                    font_size=Typography.SECTION,
                    color="ORANGE",
                    ref_name="cutoff_title",
                ),
                duration=0.8,
            ),
            Create(
                target=FrequencySpectrumSweep(
                    ref_name="cutoff_spectrum",
                    cutoff_values=cutoff_values,
                    label_texts=cutoff_labels,
                    code_texts=cutoff_codes,
                ),
                duration=2.0,
            ),
            FadeIn(
                target=BeforeAfterAudioBanner(
                    before_label="Before: dry kick",
                    after_label="After: cutoff(4200) → cutoff(1200)",
                    audio_patterns=[
                        get_effect_pattern("cutoff_bright"),
                        get_effect_pattern("cutoff_balanced"),
                    ],
                    audio_pattern_mode="js",
                ),
                duration=0.6,
            ),
            Animate(
                target=FrequencySpectrumSweep(
                    action="sweep",
                    spectrum_ref="cutoff_spectrum",
                    cutoff_values=cutoff_values,
                    label_texts=cutoff_labels,
                    code_texts=cutoff_codes,
                ),
                duration=10.0,
            ),
        ],
    ),
    Scene(
        name="shape_demo",
        duration=16,
        voiceover="Distortion reshapes the waveform. Hear the clean signal, a gritty mid-setting, and a fuzzy extreme.",
        audio=build_audio_playbacks(
            video,
            shape_audio_cycle,
            loop=True,
            target_duration=15.0,
        ),
        visuals=[
            Write(
                target=Title(
                    text="Distortion",
                    font_size=Typography.SECTION,
                    ref_name="shape_title",
                ),
                duration=0.8,
            ),
            Create(
                target=WaveformClippingDemo(
                    ref_name="shape_demo",
                    shape_values=shape_values,
                    label_texts=[f"shape({value})" for value in shape_values],
                    description_texts=shape_labels,
                ),
                duration=2.0,
            ),
            FadeIn(
                target=BeforeAfterAudioBanner(
                    before_label="Before: shape(0)",
                    after_label="After: shape(0.5) → shape(0.8)",
                    audio_patterns=[
                        get_effect_pattern("shape_clean"),
                        get_effect_pattern("shape_grit"),
                    ],
                    audio_pattern_mode="js",
                ),
                duration=0.6,
            ),
            Animate(
                target=WaveformClippingDemo(
                    action="morph",
                    demo_ref="shape_demo",
                    shape_values=shape_values,
                    label_texts=[f"shape({value})" for value in shape_values],
                    description_texts=shape_labels,
                ),
                duration=9.0,
            ),
        ],
    ),
    Scene(
        name="reverb_demo",
        duration=15,
        voiceover="Reverb places the kick in different rooms. Compare the dry hit, a studio tail, and a huge hall.",
        audio=build_audio_playbacks(
            video,
            reverb_audio_cycle,
            loop=True,
            target_duration=13.5,
        ),
        visuals=[
            Write(
                target=Title(
                    text="Reverb", font_size=Typography.SECTION, ref_name="reverb_title"
                ),
                duration=0.8,
            ),
            Create(
                target=RoomRippleComparison(
                    ref_name="reverb_rooms",
                    rooms=reverb_rooms,
                ),
                duration=2.2,
            ),
            FadeIn(
                target=BeforeAfterAudioBanner(
                    before_label="Before: room(0)",
                    after_label="After: room(0.4) → room(0.9)",
                    audio_patterns=[
                        get_effect_pattern("reverb_dry"),
                        get_effect_pattern("reverb_room"),
                    ],
                    audio_pattern_mode="js",
                ),
                duration=0.6,
            ),
            Animate(
                target=RoomRippleComparison(
                    action="animate",
                    comparison_ref="reverb_rooms",
                ),
                duration=8.5,
            ),
        ],
    ),
    Scene(
        name="wrap_up",
        duration=4,
        voiceover="Try chaining these effects in the REPL to sculpt your own groove.",
        visuals=[
            FadeOut(target="cutoff_title", duration=0.4),
            FadeOut(target="shape_title", duration=0.4),
            FadeOut(target="reverb_title", duration=0.4),
            Write(
                target=Title(
                    text="Now you hear the difference",
                    font_size=Typography.SECTION,
                    color="ORANGE",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="Experiment with cutoff, shape, and room",
                    font_size=Typography.INFO,
                ),
                duration=0.8,
            ),
        ],
        transitions={"out": True},
    ),
]


class Lesson01AudioEffectsScene(DeclarativeScene):
    """Runtime bridge for the declarative audio effects spec."""

    video = video
