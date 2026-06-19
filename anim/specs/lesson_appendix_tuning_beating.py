"""Declarative runtime spec for Appendix: Tuning Beating Demo."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.tuning_helpers import PURE_COLOR, ET_COLOR, BEATING_COLOR
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, Create, FadeIn, FadeOut
from anim.video_dsl.components import LabelText, Subtitle, Title, WaveformPanel

VIS_BASE = 4.0
VIS_PURE = 6.0
VIS_ET = 5.9

video = Video(
    title="Appendix · Tuning · Beating Demo",
    duration=50,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=5,
        voiceover="When a piano is perfectly in tune, it's still slightly out of tune.",
        visuals=[
            Write(
                target=Title(
                    text="When a Piano's In Tune...\nIt's Actually Out of Tune",
                    font_size=40,
                    color="#4A90E2",
                    ref_name="intro_title",
                ),
                duration=1.6,
            ),
            Write(
                target=Subtitle(
                    text="Pure intervals vs. equal temperament",
                    font_size=26,
                    color="#AAAAAA",
                    ref_name="intro_subtitle",
                ),
                duration=0.8,
            ),
            FadeOut(target="intro_title", duration=0.6),
            FadeOut(target="intro_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="pure_step_1",
        duration=6,
        voiceover="Start with a single note.",
        visuals=[
            Write(
                target=LabelText(
                    text="Step 1: One note",
                    font_size=34,
                    color="WHITE",
                    position="UP",
                    ref_name="pure_step1_label",
                ),
                duration=0.6,
            ),
            Create(
                target=WaveformPanel(
                    mode="sine",
                    freq=VIS_BASE,
                    amplitude=0.9,
                    color="WHITE",
                    label_text="440 Hz (A₄)",
                    label_color="WHITE",
                    ref_name="pure_single",
                ),
                duration=1.2,
            ),
        ],
    ),
    Scene(
        name="pure_step_2",
        duration=7,
        voiceover="Add a pure fifth above it.",
        visuals=[
            FadeOut(target="pure_step1_label", duration=0.4),
            FadeOut(target="pure_single", duration=0.4),
            Write(
                target=LabelText(
                    text="Step 2: Add a pure fifth above",
                    font_size=34,
                    color=str(PURE_COLOR),
                    position="UP",
                    ref_name="pure_step2_label",
                ),
                duration=0.6,
            ),
            Create(
                target=WaveformPanel(
                    mode="sine",
                    freq=VIS_BASE,
                    amplitude=0.8,
                    color="WHITE",
                    y_length=1.4,
                    label_text="440 Hz",
                    label_color="WHITE",
                    shift=(0.0, 1.5, 0.0),
                    ref_name="pure_note1",
                ),
                duration=0.8,
            ),
            Create(
                target=WaveformPanel(
                    mode="sine",
                    freq=VIS_PURE,
                    amplitude=0.8,
                    color=str(PURE_COLOR),
                    y_length=1.4,
                    label_text="660 Hz",
                    label_color=str(PURE_COLOR),
                    shift=(0.0, -0.3, 0.0),
                    ref_name="pure_note2",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=LabelText(
                    text="660 ÷ 440 = 3/2",
                    font_size=28,
                    color=str(PURE_COLOR),
                    shift=(4.6, -0.3, 0.0),
                    ref_name="pure_ratio",
                ),
                duration=0.6,
            ),
        ],
    ),
    Scene(
        name="pure_step_3",
        duration=8,
        voiceover="Together, the pure fifth stays perfectly stable.",
        audio=[
            video.audio.play(
                pattern='stack(note("0").s("sine").gain(0.45), note("7").s("sine").gain(0.45))',
                pattern_mode="js",
                pattern_cps=0.5,
                start_after=0.4,
                duration=6.0,
                fade_out=0.4,
            ),
        ],
        visuals=[
            FadeOut(target="pure_step2_label", duration=0.3),
            Write(
                target=LabelText(
                    text="Step 3: Play them together",
                    font_size=34,
                    color=str(PURE_COLOR),
                    position="UP",
                    ref_name="pure_step3_label",
                ),
                duration=0.6,
            ),
            Create(
                target=WaveformPanel(
                    mode="interference",
                    freq=VIS_BASE,
                    freq2=VIS_PURE,
                    amplitude=0.8,
                    color=str(PURE_COLOR),
                    x_range=(0, 4, 1),
                    y_range=(-2.2, 2.2, 1),
                    y_length=1.8,
                    label_text="Combined",
                    label_color=str(PURE_COLOR),
                    shift=(0.0, -2.3, 0.0),
                    ref_name="pure_combined",
                ),
                duration=1.2,
            ),
            FadeIn(
                target=LabelText(
                    text="✓ Perfectly stable — no wobble",
                    font_size=26,
                    color=str(PURE_COLOR),
                    shift=(0.0, -3.6, 0.0),
                    ref_name="pure_stable",
                ),
                duration=0.6,
            ),
        ],
    ),
    Scene(
        name="et_step_2",
        duration=7,
        voiceover="Equal temperament nudges the fifth slightly flat.",
        visuals=[
            FadeOut(target="pure_note1", duration=0.4),
            FadeOut(target="pure_note2", duration=0.4),
            FadeOut(target="pure_ratio", duration=0.4),
            FadeOut(target="pure_combined", duration=0.4),
            FadeOut(target="pure_step3_label", duration=0.4),
            FadeOut(target="pure_stable", duration=0.4),
            Write(
                target=LabelText(
                    text="Now with Equal Temperament...",
                    font_size=34,
                    color=str(ET_COLOR),
                    position="UP",
                    ref_name="et_step2_label",
                ),
                duration=0.6,
            ),
            Create(
                target=WaveformPanel(
                    mode="sine",
                    freq=VIS_BASE,
                    amplitude=0.8,
                    color="WHITE",
                    y_length=1.4,
                    label_text="440 Hz",
                    label_color="WHITE",
                    shift=(0.0, 1.5, 0.0),
                    ref_name="et_note1",
                ),
                duration=0.8,
            ),
            Create(
                target=WaveformPanel(
                    mode="sine",
                    freq=VIS_ET,
                    amplitude=0.8,
                    color=str(ET_COLOR),
                    y_length=1.4,
                    label_text="659.3 Hz",
                    label_color=str(ET_COLOR),
                    shift=(0.0, -0.3, 0.0),
                    ref_name="et_note2",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=LabelText(
                    text="659.3 ÷ 440 ≈ 1.498",
                    font_size=28,
                    color=str(ET_COLOR),
                    shift=(4.6, -0.3, 0.0),
                    ref_name="et_ratio",
                ),
                duration=0.6,
            ),
        ],
    ),
    Scene(
        name="et_step_3",
        duration=8,
        voiceover="Now the combined wave slowly wobbles. That's beating.",
        audio=[
            video.audio.play(
                pattern='stack(note("0").s("sine").gain(0.45), note("7.02").s("sine").gain(0.45))',
                pattern_mode="js",
                pattern_cps=0.5,
                start_after=0.4,
                duration=6.0,
                fade_out=0.4,
            ),
        ],
        visuals=[
            FadeOut(target="et_step2_label", duration=0.3),
            Write(
                target=LabelText(
                    text="Play them together",
                    font_size=34,
                    color=str(ET_COLOR),
                    position="UP",
                    ref_name="et_step3_label",
                ),
                duration=0.6,
            ),
            Create(
                target=WaveformPanel(
                    mode="interference",
                    freq=VIS_BASE,
                    freq2=VIS_ET,
                    amplitude=0.8,
                    color=str(ET_COLOR),
                    x_range=(0, 4, 1),
                    y_range=(-2.2, 2.2, 1),
                    y_length=1.8,
                    label_text="Combined",
                    label_color=str(ET_COLOR),
                    shift=(0.0, -2.3, 0.0),
                    ref_name="et_combined",
                ),
                duration=1.2,
            ),
            FadeIn(
                target=LabelText(
                    text="Wobble = beating",
                    font_size=26,
                    color=str(BEATING_COLOR),
                    shift=(0.0, -3.6, 0.0),
                    ref_name="et_beating",
                ),
                duration=0.6,
            ),
        ],
    ),
    Scene(
        name="comparison",
        duration=8,
        voiceover="Pure stays steady. Equal temperament trades purity for flexibility.",
        visuals=[
            FadeOut(target="et_note1", duration=0.4),
            FadeOut(target="et_note2", duration=0.4),
            FadeOut(target="et_ratio", duration=0.4),
            FadeOut(target="et_step3_label", duration=0.4),
            FadeOut(target="et_combined", duration=0.4),
            FadeOut(target="et_beating", duration=0.4),
            Write(
                target=LabelText(
                    text="Pure Fifth",
                    font_size=26,
                    color=str(PURE_COLOR),
                    shift=(-3.0, 2.4, 0.0),
                    ref_name="comp_label_pure",
                ),
                duration=0.5,
            ),
            Write(
                target=LabelText(
                    text="Equal Temperament",
                    font_size=26,
                    color=str(ET_COLOR),
                    shift=(3.0, 2.4, 0.0),
                    ref_name="comp_label_et",
                ),
                duration=0.5,
            ),
            Create(
                target=WaveformPanel(
                    mode="interference",
                    freq=VIS_BASE,
                    freq2=VIS_PURE,
                    amplitude=0.8,
                    color=str(PURE_COLOR),
                    x_length=5.4,
                    y_length=1.6,
                    y_range=(-2.0, 2.0, 1),
                    label_text="Stable",
                    label_color=str(PURE_COLOR),
                    shift=(-3.0, 0.0, 0.0),
                    ref_name="comp_pure",
                ),
                duration=1.0,
            ),
            Create(
                target=WaveformPanel(
                    mode="interference",
                    freq=VIS_BASE,
                    freq2=VIS_ET,
                    amplitude=0.8,
                    color=str(ET_COLOR),
                    x_length=5.4,
                    y_length=1.6,
                    y_range=(-2.0, 2.0, 1),
                    label_text="Beating",
                    label_color=str(ET_COLOR),
                    shift=(3.0, 0.0, 0.0),
                    ref_name="comp_et",
                ),
                duration=1.0,
            ),
        ],
    ),
]


class LessonAppendixTuningBeating(DeclarativeScene):
    video = video
