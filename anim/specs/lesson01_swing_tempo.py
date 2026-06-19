"""Declarative runtime spec for Lesson 01's swing vs straight timing and tempo overview."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_constants import AudioLevels, ReferencePattern, Typography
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
    Title,
    Subtitle,
    PatternText,
    HitTimeline,
    HitPlayback,
    TimelineShiftArrows,
    CycleDivisionBar,
    Metronome,
    MetronomeSwing,
)

SWING_OFFSETS = [0.0 if idx % 2 == 0 else 0.25 for idx in range(8)]
DURATION_STRAIGHT = [0.28] * 8
DURATION_SWING = [0.24 if idx % 2 == 0 else 0.34 for idx in range(8)]


def bpm_from_cps(cps: float) -> int:
    return round(cps * 60)


video = Video(
    title="Lesson 01 · Swing & Tempo",
    duration=78,
    pattern=ReferencePattern.MINI_NOTATION,
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=AudioLevels.REFERENCE_GAIN,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=6,
        voiceover="Swing adds groove by nudging certain hits later. Let's compare straight timing, swing timing, and a triplet feel before we connect it back to tempo.",
        visuals=[
            Write(
                target=Title(
                    text="Swing & Triplet Feel",
                    font_size=Typography.SECTION,
                    color="WHITE",
                    ref_name="swing_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="Straight vs Swing vs Triplets",
                    color="#BBBBBB",
                    ref_name="swing_subtitle",
                ),
                duration=1.0,
            ),
            FadeOut(target="swing_title", duration=0.6),
            FadeOut(target="swing_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="straight_setup",
        duration=7,
        voiceover="First, here's straight timing where eight hits are perfectly even.",
        visuals=[
            FadeIn(
                target=Subtitle(
                    text="Straight timing (no swing)",
                    color="#7AD66C",
                    position="UP",
                    ref_name="straight_label",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=HitTimeline(
                    divisions=8,
                    dot_color="#7AD66C",
                    ref_name="straight_timeline",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=HitPlayback(
                    action="create",
                    timeline_ref="straight_timeline",
                    ref_name="straight_indicator",
                    color="#FF7E5F",
                ),
                duration=0.4,
            ),
        ],
    ),
    Scene(
        name="straight_playback",
        duration=6,
        voiceover="Every beat lands exactly on time, so the groove feels square and even.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=4.0,
            )
        ],
        visuals=[
            Animate(
                target=HitPlayback(
                    action="play",
                    timeline_ref="straight_timeline",
                    ref_name="straight_indicator",
                    durations=DURATION_STRAIGHT,
                ),
                duration=4.0,
            ),
        ],
    ),
    Scene(
        name="swing_setup",
        duration=9,
        voiceover="Now apply .swing at zero point one two. Off-beat hits slide later, giving that lopsided bounce.",
        visuals=[
            FadeOut(target="straight_indicator", duration=0.4),
            FadeOut(target="straight_timeline", duration=0.4),
            FadeOut(target="straight_label", duration=0.4),
            Write(
                target=Subtitle(
                    text="Swing timing",
                    color="#FFB347",
                    position="UP",
                    ref_name="swing_label",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=PatternText(
                    text=".swing(0.12)",
                    color="#FAD02C",
                    font_size=34,
                    ref_name="swing_code",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=HitTimeline(
                    divisions=8,
                    dot_color="#7AD66C",
                    vertical_shift=1.2,
                    ref_name="straight_reference",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=HitTimeline(
                    divisions=8,
                    dot_color="#FF7E5F",
                    offsets=SWING_OFFSETS,
                    vertical_shift=-0.4,
                    ref_name="swing_timeline",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=TimelineShiftArrows(
                    source_ref="straight_reference",
                    target_ref="swing_timeline",
                    indices=[1, 3, 5, 7],
                    color="#FAD02C",
                    ref_name="swing_arrows",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="swing_playback",
        duration=8,
        voiceover="On-beats stay quick, but off-beats linger. That's the secret sauce behind classic swing.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=5.0,
            )
        ],
        visuals=[
            FadeIn(
                target=HitPlayback(
                    action="create",
                    timeline_ref="swing_timeline",
                    ref_name="swing_indicator",
                    color="#FF7E5F",
                    highlight_color="#FAD02C",
                ),
                duration=0.4,
            ),
            Animate(
                target=HitPlayback(
                    action="play",
                    timeline_ref="swing_timeline",
                    ref_name="swing_indicator",
                    durations=DURATION_SWING,
                ),
                duration=5.0,
            ),
        ],
    ),
    Scene(
        name="triplet_intro",
        duration=8,
        voiceover="Triplet feel, or at-three, divides each beat into three equal slices—think 12/8 shuffle.",
        visuals=[
            FadeOut(target="swing_indicator", duration=0.5),
            FadeOut(target="swing_timeline", duration=0.5),
            FadeOut(target="swing_arrows", duration=0.5),
            FadeOut(target="straight_reference", duration=0.5),
            FadeOut(target="swing_label", duration=0.5),
            FadeOut(target="swing_code", duration=0.5),
            Write(
                target=Subtitle(
                    text="Triplet feel (@3)",
                    color="#B388EB",
                    position="UP",
                    ref_name="triplet_label",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=CycleDivisionBar(
                    segments=["1", "2", "3"],
                    top_label="One beat divided into three",
                    label_color="#B388EB",
                    divider_color="#FAD02C",
                    ref_name="triplet_division",
                ),
                duration=1.2,
            ),
            FadeIn(
                target=PatternText(
                    text='s("<hh ~>@3")',
                    color="#FAD02C",
                    font_size=34,
                    ref_name="triplet_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    Scene(
        name="triplet_wrap",
        duration=4,
        voiceover="You hear hh, rest, rest repeating: hh rest rest, hh rest rest, over and over.",
        visuals=[
            FadeOut(target="triplet_division", duration=0.5),
            FadeOut(target="triplet_label", duration=0.5),
            FadeOut(target="triplet_code", duration=0.5),
        ],
    ),
    Scene(
        name="tempo_intro",
        duration=6,
        voiceover="Swing lives inside a tempo. In Strudel we set CPS—cycles per second—and that maps to BPM.",
        visuals=[
            Write(
                target=Title(
                    text="Understanding Tempo",
                    font_size=Typography.SECTION,
                    color="WHITE",
                    ref_name="tempo_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="CPS = Cycles Per Second · BPM = Beats Per Minute",
                    color="#BBBBBB",
                    ref_name="tempo_subtitle",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="tempo_base",
        duration=7,
        voiceover="setcps zero point nine is roughly fifty four BPM. Listen to the metronome at that pace.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=4.0,
            )
        ],
        visuals=[
            FadeIn(
                target=PatternText(
                    text="setcps(0.90)",
                    color="#FFB347",
                    font_size=36,
                    ref_name="tempo_value",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=Subtitle(
                    text=f"≈ {bpm_from_cps(0.90)} BPM",
                    color="#7AD66C",
                    ref_name="tempo_bpm",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=Metronome(ref_name="metronome"),
                duration=0.8,
            ),
            Animate(
                target=MetronomeSwing(
                    arm_ref="metronome_arm",
                    cps=0.90,
                    swings=4,
                ),
                duration=4.0,
            ),
        ],
    ),
    Scene(
        name="tempo_slow",
        duration=8,
        voiceover="Slow it down to zero point five CPS—about thirty BPM—and the arm swings much slower.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=3.6,
            )
        ],
        visuals=[
            FadeOut(target="tempo_value", duration=0.4),
            FadeOut(target="tempo_bpm", duration=0.4),
            FadeIn(
                target=PatternText(
                    text="setcps(0.50)",
                    color="#FFB347",
                    font_size=36,
                    ref_name="tempo_value",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=Subtitle(
                    text=f"≈ {bpm_from_cps(0.50)} BPM",
                    color="#7AD66C",
                    ref_name="tempo_bpm",
                ),
                duration=0.8,
            ),
            Animate(
                target=MetronomeSwing(
                    arm_ref="metronome_arm",
                    cps=0.50,
                    swings=3,
                ),
                duration=3.6,
            ),
        ],
    ),
    Scene(
        name="tempo_fast",
        duration=8,
        voiceover="Crank it up to one point two CPS—around seventy two BPM—and the swing feels energetic again.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=3.0,
            )
        ],
        visuals=[
            FadeOut(target="tempo_value", duration=0.4),
            FadeOut(target="tempo_bpm", duration=0.4),
            FadeIn(
                target=PatternText(
                    text="setcps(1.20)",
                    color="#FFB347",
                    font_size=36,
                    ref_name="tempo_value",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=Subtitle(
                    text=f"≈ {bpm_from_cps(1.20)} BPM",
                    color="#7AD66C",
                    ref_name="tempo_bpm",
                ),
                duration=0.8,
            ),
            Animate(
                target=MetronomeSwing(
                    arm_ref="metronome_arm",
                    cps=1.20,
                    swings=5,
                ),
                duration=3.0,
            ),
            FadeOut(target="metronome", duration=0.6),
            FadeOut(target="tempo_value", duration=0.6),
            FadeOut(target="tempo_bpm", duration=0.6),
            FadeOut(target="tempo_title", duration=0.6),
            FadeOut(target="tempo_subtitle", duration=0.6),
        ],
    ),
]


class Lesson01SwingTempoScene(DeclarativeScene):
    """Runtime Manim scene that executes the declarative spec for swing vs tempo."""

    video = video
