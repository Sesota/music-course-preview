# Video DSL - Declarative Video Content System

A type-safe, declarative system for creating Manim animations using Pydantic models.

## Quick Start

### 1. Create a video specification

Create a file in `specs/` directory (e.g., `specs/my_video.py`):

```python
from video_dsl import Video, Scene, Audio
from .actions import Write
from .components import Title, Subtitle

# Define your video
video = Video(
    title="My First Video",
    duration=10,
    pattern="bd*4",
    audio=Audio(pattern_file="pattern.wav")
)

# Add scenes
video.scenes = [
    Scene(
        name="intro",
        duration=5,
        voiceover="Welcome to my video.",
        visuals=[
            Write(target=Title(text="Hello World"), duration=1.0),
        ]
    ),
]
```

### 2. Generate Manim code

```bash
cd anim
python -m video_dsl.cli specs/my_video.py -o generated/my_video.py
```

### 3. Render the video

```bash
manim -ql generated/my_video.py MyFirstVideo
```

## Architecture

```
video_dsl/
├── models.py      # Core Pydantic models (Video, Scene, Audio)
├── actions.py     # Visual actions (Write, Create, FadeIn, etc.)
├── components.py  # Reusable components (Title, Timeline, etc.)
├── generator.py   # Code generator (specs → Manim code)
└── cli.py         # Command-line interface
```

## Benefits

- **Declarative**: Define what you want, not how to build it
- **Type-safe**: Pydantic validates your specs at creation time
- **Readable**: Open a spec file and immediately understand the content
- **Reusable**: Components can be shared across videos
- **Version-friendly**: Clean git diffs for content changes
- **IDE-friendly**: Full autocomplete and type hints

## Available Components

- `Title(text, font_size, color)` - Title text
- `Subtitle(text, font, font_size, color)` - Subtitle text
- `LinearTimeline(pattern, width, height)` - Linear timeline visualization
- `LayerDots(timeline, layers, style, lag)` - Animated timeline dots
- `PlayheadSweep(timeline, sync_with_audio)` - Playhead animation

## Available Actions

- `Write(target, duration)` - Write/animate text
- `Create(target, duration)` - Create/draw shapes
- `FadeIn(target, duration)` - Fade in element
- `FadeOut(target, duration)` - Fade out element
- `Animate(target)` - Generic animation

## Example: Complete Video Spec

See `specs/test_minimal.py` for a complete working example.

## Development

### Adding New Components

1. Create a new class in `components.py` extending `Component`
2. Implement `to_manim_code()` method
3. Export it from `video_dsl/__init__.py`

```python
class MyComponent(Component):
    text: str

    def to_manim_code(self) -> str:
        return f'Text("{self.text}")'
```

### Adding New Actions

1. Create a new class in `actions.py` extending `Visual`
2. Define required fields
3. Export it from `video_dsl/__init__.py`

```python
class Slide(Visual):
    target: Any
    direction: str = "LEFT"
```

## CLI Options

```bash
# Print to stdout
python -m video_dsl.cli specs/my_video.py

# Save to file
python -m video_dsl.cli specs/my_video.py -o generated/my_video.py

# Future: Direct rendering
python -m video_dsl.cli specs/my_video.py --render
```

## Next Steps

- [ ] Extract more components from existing animations
- [ ] Add direct rendering support (skip intermediate .py file)
- [ ] Create validation command (`validate-vid`)
- [ ] Add YAML import support
- [ ] Build visual timeline editor

## License

Part of the music-course project.
