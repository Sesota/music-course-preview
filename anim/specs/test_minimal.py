"""
Minimal test video specification.

This is a simple test to validate that the video DSL works correctly.
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import video_dsl
sys.path.insert(0, str(Path(__file__).parent.parent))

from video_dsl import DeclarativeScene, Video, Scene, Audio
from video_dsl.actions import Write
from video_dsl.components import Title, Subtitle

# This 'video' variable is what gen-vid looks for
video = Video(
    title="Test Video",
    duration=10,
    pattern="bd*4",
    audio=Audio(
        pattern_file="test.wav",
        voiceover_service="gtts"
    )
)

video.scenes = [
    Scene(
        name="intro",
        duration=5,
        voiceover="Hello world. This is a test video.",
        visuals=[
            Write(target=Title(text="Test Video"), duration=1.0),
            Write(target=Subtitle(text="bd*4", font="Monospace"), duration=1.0),
        ]
    ),
    Scene(
        name="conclusion",
        duration=5,
        voiceover="That's all for this test. Thank you for watching.",
        visuals=[
            Write(target=Title(text="The End"), duration=1.0),
        ],
        transitions={"out": True}
    ),
]


class TestVideoScene(DeclarativeScene):
    """Minimal runtime scene for validation."""

    video = video
