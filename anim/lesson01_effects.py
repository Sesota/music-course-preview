"""DSL-backed runtime wrapper for the Lesson 01 audio effects animation."""

from anim.specs.lesson01_audio_effects import Lesson01AudioEffectsScene


class AudioEffects(Lesson01AudioEffectsScene):
    """Retain the legacy scene name expected by render scripts."""

    pass
