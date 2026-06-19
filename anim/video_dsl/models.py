"""
Core Pydantic models for video specifications.
"""

from pathlib import Path
from typing import List, Optional, Union, Any
from pydantic import BaseModel, Field

from .audio_utils import PatternAudioRequest


class AudioPlayback(BaseModel):
    """Specification for playing audio during a scene."""

    file: str
    start_after: float = 0.0
    duration: Optional[float] = None
    sync_with: Optional[str] = None
    fade_out: Optional[float] = None
    gain: float = -6.0
    pattern: Optional[str] = None
    pattern_request: Optional[PatternAudioRequest] = None


class Audio(BaseModel):
    """Audio configuration for a video."""

    pattern_file: str
    voiceover_service: str = "gtts"
    gain: float = -6.0

    def play(
        self,
        start_after: float = 0.0,
        sync_with: Optional[str] = None,
        fade_out: Optional[float] = None,
        duration: Optional[float] = None,
        pattern: Optional[str] = None,
        pattern_cps: float = 0.9,
        pattern_cycles: int = 4,
        pattern_tail: float = 0.4,
        pattern_sample_pack: Optional[str] = None,
        pattern_mode: str = "mini",
    ) -> AudioPlayback:
        """Create an audio playback specification."""
        pattern_request: Optional[PatternAudioRequest] = None
        audio_file = self.pattern_file
        if pattern:
            pattern_request = PatternAudioRequest(
                pattern=pattern,
                cps=pattern_cps,
                cycles=pattern_cycles,
                tail=pattern_tail,
                sample_pack=pattern_sample_pack,
                mode=pattern_mode,
            )
            audio_file = str(Path("cache") / pattern_request.filename())

        return AudioPlayback(
            file=audio_file,
            start_after=start_after,
            duration=duration,
            sync_with=sync_with,
            fade_out=fade_out,
            gain=self.gain,
            pattern=pattern,
            pattern_request=pattern_request,
        )


class Visual(BaseModel):
    """Base class for all visual actions."""

    duration: Optional[float] = None

    class Config:
        arbitrary_types_allowed = True


class Scene(BaseModel):
    """A single scene in a video."""

    name: str = Field(..., description="Unique identifier for the scene")
    duration: float = Field(..., gt=0, description="Duration in seconds")
    voiceover: str = Field(..., description="Narration text for the scene")
    audio: List[AudioPlayback] = Field(default_factory=list)
    visuals: List[Visual] = Field(default_factory=list)
    transitions: dict = Field(default_factory=dict)

    class Config:
        arbitrary_types_allowed = True


class Video(BaseModel):
    """Complete video specification."""

    title: str = Field(..., description="Video title")
    duration: int = Field(..., gt=0, description="Approximate total duration in seconds")
    pattern: str = Field(..., description="Musical pattern for the video")
    audio: Audio
    scenes: List[Scene] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True

    def validate_scenes(self) -> bool:
        """Validate that scenes are properly structured."""
        if not self.scenes:
            return False

        # Check for unique scene names
        scene_names = [scene.name for scene in self.scenes]
        if len(scene_names) != len(set(scene_names)):
            raise ValueError("Scene names must be unique")

        return True
