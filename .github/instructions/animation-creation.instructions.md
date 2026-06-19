---
applyTo: 'anim/lesson*.py'
---
# Animation Creation Instructions

These guidelines ensure high-quality, educational Manim animations that visualize music theory and Strudel coding concepts for beginners.

## Project Vision

Animations should be **3Blue1Brown-style** educational visualizations that make abstract music concepts concrete and intuitive. Every animation should help beginners **see** what code is doing, not just hear it.

## Target Audience

- **Visual learners** who benefit from seeing concepts animated
- Complete beginners with no music theory background
- Age range: teens to adults
- Learning context: Supplementing interactive lessons with visual explanations

## Animation Principles

### Educational Goals

1. **Clarify abstract concepts**: Make invisible processes visible (cycles, timing, layers)
2. **Build intuition**: Use visual metaphors that map to learner's existing knowledge
3. **Maintain focus**: One concept per animation scene
4. **Progressive complexity**: Start simple, layer in detail
5. **Complement code**: Show what code describes but is hard to visualize

### Visual Design Philosophy

- **Clean and minimal**: Remove unnecessary elements
- **High contrast**: Use distinct colors for different concepts
- **Consistent metaphors**: Reuse visual patterns (circles for cycles, timelines, layers)
- **Smooth timing**: Animations should feel natural, not rushed or sluggish
- **Readable text**: Large fonts (24pt minimum), high contrast, short labels

## File Naming & Organization

### File Naming Convention

```
lesson[XX]_[concept_name].py
```

Examples:
- `lesson01_cycle_clock.py`
- `lesson02_melody_scales.py`
- `lesson03_chord_progressions.py`

### File Structure

```python
"""
Lesson XX Animation N: Descriptive Title
Brief description of what this animation visualizes and why.
Key concepts covered: [list 2-3 concepts]
"""

from manim import *

# Configuration constants at the top
PRIMARY_COLOR = BLUE
ACCENT_COLOR = YELLOW
BG_COLOR = BLACK

class SceneNameOne(Scene):
    """
    Detailed docstring explaining:
    - What this scene demonstrates
    - Any prerequisites for understanding
    - Expected duration
    """
    def construct(self):
        # Implementation
        pass

class SceneNameTwo(Scene):
    """Another scene docstring"""
    def construct(self):
        # Implementation
        pass
```

### Multiple Scenes Per File

Group related scenes in one file when they share:
- The same core concept (e.g., mini-notation variations)
- Visual assets or helper functions
- Sequential progression (Scene 2 builds on Scene 1)

**Keep scenes independent enough to render separately.**

## Scene Design Patterns

### Pattern 1: Concept Introduction

**Purpose**: Introduce a new abstract concept with a visual metaphor

**Template:**
```python
class ConceptIntroduction(Scene):
    def construct(self):
        # 1. Title card (2-3 seconds)
        title = Text("Concept Name", font_size=48)
        self.play(Write(title))
        self.wait(1)
        self.play(FadeOut(title))

        # 2. Main visual metaphor (static setup)
        metaphor = self.create_metaphor()
        self.play(Create(metaphor))
        self.wait(1)

        # 3. Animated demonstration
        self.demonstrate_concept()

        # 4. Explanation text
        explanation = Text("Key takeaway", font_size=32).to_edge(DOWN)
        self.play(Write(explanation))
        self.wait(2)
```

### Pattern 2: Process Visualization

**Purpose**: Show step-by-step transformation or process

**Template:**
```python
class ProcessVisualization(Scene):
    def construct(self):
        # 1. Starting state
        start = self.create_start_state()
        self.play(FadeIn(start))

        # 2. Step-by-step transformation
        for step in self.get_steps():
            self.play(Transform(start, step))
            self.wait(0.5)

        # 3. Final state with annotation
        annotation = self.create_annotation()
        self.play(Write(annotation))
        self.wait(1)
```

### Pattern 3: Side-by-Side Comparison

**Purpose**: Compare two related concepts (e.g., straight vs. swing timing)

**Template:**
```python
class Comparison(Scene):
    def construct(self):
        # 1. Split screen setup
        left_group = VGroup().shift(LEFT * 3.5)
        right_group = VGroup().shift(RIGHT * 3.5)
        divider = Line(UP * 4, DOWN * 4, color=GRAY)

        # 2. Labels
        left_label = Text("Option A", font_size=36).move_to(UP * 3 + LEFT * 3.5)
        right_label = Text("Option B", font_size=36).move_to(UP * 3 + RIGHT * 3.5)

        self.play(
            Create(divider),
            Write(left_label),
            Write(right_label)
        )

        # 3. Synchronized comparison
        self.play(
            AnimationGroup(
                self.animate_left(),
                self.animate_right(),
                lag_ratio=0
            )
        )
```

### Pattern 4: Building Layers

**Purpose**: Show how elements stack/combine (e.g., `stack()` function)

**Template:**
```python
class LayerBuilding(Scene):
    def construct(self):
        # 1. Individual layers
        layers = [
            self.create_layer("bd*4", color=RED),
            self.create_layer("sd*2", color=YELLOW),
            self.create_layer("hh*8", color=GREEN)
        ]

        # 2. Introduce each layer separately
        for i, layer in enumerate(layers):
            layer.shift(DOWN * (i * 0.5))
            self.play(FadeIn(layer))
            self.wait(0.5)

        # 3. Combine into stack
        combined = VGroup(*layers)
        self.play(combined.animate.arrange(DOWN, buff=0.1))

        # 4. Show result
        result = Text("Combined Pattern!", color=GREEN).to_edge(DOWN)
        self.play(Write(result))
```

## Visual Elements Best Practices

### Colors

**Consistent Color Coding:**
```python
# Concept-based colors (use across all lessons)
CYCLE_COLOR = BLUE       # Cycles, time loops
BEAT_COLOR = YELLOW      # Beats, subdivisions
EVENT_COLOR = RED        # Sound events, triggers
LAYER_COLOR = GREEN      # Stacking, combining
EFFECT_COLOR = PURPLE    # Audio effects
HIGHLIGHT_COLOR = ORANGE # Emphasis, attention

# Semantic colors
SUCCESS_COLOR = GREEN
WARNING_COLOR = ORANGE
ERROR_COLOR = RED
NEUTRAL_COLOR = GRAY
```

**Use color to teach:**
- Same color = same concept across animations
- Color changes = transformation or state change
- Color intensity = parameter value (e.g., darker = lower frequency)

### Text

**Fonts:**
```python
# Title/Headers
title = Text("Title", font_size=48, weight=BOLD)

# Body text
body = Text("Explanation", font_size=32)

# Labels/captions
label = Text("Label", font_size=24)

# Code snippets
code = Code(
    code="s('bd*4')",
    language="javascript",
    font="Monospace",
    font_size=20
)
```

**Text positioning:**
- Titles: Top center or upper-left
- Explanations: Bottom center (stays visible)
- Labels: Near the object they describe
- Code: Left side or bottom-left (reading flow)

**Text timing:**
- Write/fade in over 0.5-1 second
- Display for at least 2 seconds
- Fade out over 0.3-0.5 seconds

### Shapes & Diagrams

**Common Music Visualizations:**

**Timeline (horizontal):**
```python
timeline = NumberLine(
    x_range=[0, 4, 1],
    length=10,
    include_numbers=True,
    label_direction=DOWN
)
```

**Cycle (circular):**
```python
cycle = Circle(radius=2.5, color=CYCLE_COLOR, stroke_width=4)
# Add rotation indicator
hand = Line(ORIGIN, UP * 2.3, color=HIGHLIGHT_COLOR, stroke_width=6)
hand.add_tip()
```

**Waveform visualization:**
```python
axes = Axes(
    x_range=[0, 2, 0.5],
    y_range=[-1, 1, 0.5],
    x_length=8,
    y_length=4
)
wave = axes.plot(lambda x: np.sin(2 * PI * x), color=BLUE)
```

**Stack/Layer visualization:**
```python
layers = VGroup(*[
    Rectangle(width=8, height=0.8, color=color)
    for color in [RED, YELLOW, GREEN]
]).arrange(DOWN, buff=0.2)
```

## Animation Timing

### Pacing Guidelines

**Educational pacing (not entertainment pacing):**

| Action | Duration | Rationale |
|--------|----------|-----------|
| Title card | 2-3s | Give learners time to read |
| Static explanation | 2-3s | Comprehension time |
| Transform/morph | 1-2s | Follow the change |
| Fast highlight/flash | 0.3-0.5s | Quick attention grab |
| Complete demo | 4-6s | Full understanding |
| Pause before transition | 0.5-1s | Mental processing |

**Total scene duration: 30-90 seconds recommended**

### Timing Functions

```python
# Smooth, natural movement (default)
self.play(animation, rate_func=smooth)

# Constant speed (for cycles, rotations)
self.play(animation, rate_func=linear)

# Ease in/out (for emphasis)
self.play(animation, rate_func=there_and_back)

# Bounce (playful emphasis)
self.play(animation, rate_func=there_and_back_with_pause)
```

## Code Visualization

### Showing Strudel Code

**Use `Code` or `Text` depending on complexity:**

```python
# Simple pattern - use Text with monospace
pattern = Text('s("bd*4")', font="Monospace", font_size=32, color=GREEN)

# Multi-line code - use Code
code = Code(
    code="""s("bd*4 sd*2")
  .gain(0.8)
  .lpf(800)""",
    language="javascript",
    font_size=24,
    background="window",
    insert_line_no=False
)
```

### Linking Code to Visual Output

**Show transformation from code → visual:**

```python
# 1. Show code
code = Text('s("bd*4")', font="Monospace", color=GREEN)
self.play(Write(code))
self.wait(1)

# 2. Transform to visual
visual = self.create_pattern_visualization()
self.play(
    code.animate.scale(0.5).to_corner(UL),
    FadeIn(visual)
)

# 3. Highlight correspondence
self.highlight_code_to_visual(code, visual)
```

## Music-Specific Visualizations

### Rhythm Patterns

**Event distribution on timeline:**
```python
def create_rhythm_pattern(self, pattern_string, color=RED):
    """
    Visualize pattern like "bd*4" as dots on a timeline
    """
    timeline = NumberLine(x_range=[0, 1, 0.25], length=10)
    events = VGroup()

    # Parse pattern and create event dots
    num_events = self.parse_pattern(pattern_string)
    for i in range(num_events):
        pos = timeline.n2p(i / num_events)
        dot = Dot(pos, color=color, radius=0.15)
        events.add(dot)

    return VGroup(timeline, events)
```

### Pitch/Frequency

**Use vertical position to represent pitch:**
```python
def create_pitch_scale(self, notes, color=BLUE):
    """
    Vertical arrangement of notes (higher = higher pitch)
    """
    scale = VGroup()
    for i, note in enumerate(notes):
        note_obj = Circle(radius=0.3, color=color)
        note_obj.shift(UP * i * 0.8)
        label = Text(note, font_size=24).move_to(note_obj)
        scale.add(VGroup(note_obj, label))
    return scale
```

### Audio Effects

**Visual metaphors for effects:**
- **Lowpass filter**: Shrinking/narrowing wave
- **Distortion**: Clipping/squaring waveform
- **Reverb**: Echo copies fading out
- **Delay**: Repeated copies with spacing

```python
def visualize_lowpass(self, wave, cutoff):
    """Show wave smoothing as cutoff decreases"""
    filtered_wave = wave.copy()
    self.play(
        filtered_wave.animate.apply_function(
            lambda p: np.array([p[0], p[1] * cutoff, p[2]])
        )
    )
```

## Technical Requirements

### Manim Setup

**Required imports:**
```python
from manim import *
import numpy as np
```

**Scene configuration:**
```python
# In class definition, can add config
class MyScene(Scene):
    def construct(self):
        # 16:9 aspect ratio (default)
        # 1920x1080 resolution for -qh flag
        pass
```

### Rendering Commands

**For development/testing:**
```bash
manim -ql animation_file.py SceneName  # 480p, 15fps
```

**For lesson integration:**
```bash
manim -qm animation_file.py SceneName  # 720p, 30fps
```

**For YouTube (final):**
```bash
manim -qh animation_file.py SceneName  # 1080p, 60fps
```

**Output naming:**
```bash
manim -qm -o descriptive_name.mp4 animation_file.py SceneName
```

### Code Quality

**Docstrings required:**
```python
"""
Module docstring at top of file explaining all scenes.
"""

class SceneName(Scene):
    """
    Scene docstring explaining:
    - What concept this visualizes
    - Expected duration
    - Any special rendering notes
    """

    def helper_method(self, param):
        """
        Helper method docstring with parameter explanation.
        """
        pass
```

**Helper functions encouraged:**
```python
def create_beat_marker(self, position, label, color=YELLOW):
    """Create a reusable beat marker with label"""
    marker = VGroup(
        Dot(position, color=color, radius=0.15),
        Text(label, font_size=20).next_to(position, DOWN)
    )
    return marker
```

### Reference Scene Debug Overlay (Required)

Reference-pattern animations (linear, circular, morph, or new variants) must show the debug overlay so reviewers instantly know which assets are in play.

- Import `show_reference_debug_overlay` / `hide_reference_debug_overlay` from `reference_scene_utils.py` and call them at the start/end of every reference scene.
- Pass a descriptive `scene_name`, the exact `pattern_text`, and the resolved `audio_path` to `show_reference_debug_overlay()` so the on-screen label includes **Scene**, **Audio File**, and **Pattern** lines.
- Keep the overlay visible throughout the scene and fade it out with `hide_reference_debug_overlay()` right before the final outro wait.
- Never hand-roll custom overlays—new reference-style scenes must reuse these helpers so future agents automatically stay consistent.

### Generic Debug Overlay (For Non-Pattern Scenes)

For educational videos that aren't pattern-based (e.g., ADSR explanations, waveform visualizations), use the generic debug overlay API from `reference_scene_utils.py`:

```python
from reference_scene_utils import (
    show_debug_overlay,
    update_debug_overlay,
    hide_debug_overlay,
)

class MyEducationalScene(Scene):
    def construct(self):
        # Show debug info at section start
        debug = show_debug_overlay(self, "1. INTRO", "Title")
        
        # ... animate title ...
        
        # Update when moving to next subsection
        debug = update_debug_overlay(self, debug, "1. INTRO", "Explanation", "440Hz sine")
        
        # ... more animations ...
        
        # Hide before transitioning to next section
        hide_debug_overlay(self, debug)
```

**Parameters:**
- `section_name`: Main section identifier (e.g., "1. INTRO", "2. MATH", "3. OSCILLOSCOPE")
- `subsection`: Current subsection being animated (e.g., "Title", "Live Wave", "Playhead Animation")
- `audio_info`: Audio currently playing (e.g., "220Hz sine", "pattern.wav", "voiceover")

**Why use these helpers:**
1. **Consistent styling** across all animations (font size, color, positioning)
2. **Feedback-friendly**: Reviewers can reference exact sections when giving notes
3. **Future-proof**: Changes to overlay style apply everywhere

## Accessibility Considerations

### Visual Accessibility

- **Color blind safe**: Don't rely solely on color (use shapes, labels, motion)
- **High contrast**: Text should be easily readable against background
- **Clear labels**: Every visual element should have a text label
- **Distinct shapes**: Different concepts use different shapes, not just colors

### Cognitive Load

- **One concept at a time**: Don't animate multiple unrelated things simultaneously
- **Clear focus**: Use highlighting to direct attention
- **Predictable motion**: Avoid random or chaotic movement
- **Adequate pauses**: Give time to process before next change

## Testing & Iteration

### Pre-Integration Checklist

Before referencing an animation in a lesson:

- [ ] Animation renders without errors
- [ ] Duration is appropriate (30-90 seconds)
- [ ] Text is readable at 720p
- [ ] Colors are distinct and meaningful
- [ ] Timing allows for comprehension
- [ ] Concept is clear without audio explanation
- [ ] File is properly named
- [ ] Docstrings are complete
- [ ] Output file is saved to `/public/anim/videos/`

### Self-Review Questions

1. **Would a 14-year-old understand this without any prior knowledge?**
2. **Can you follow the concept with the sound off?**
3. **Is there anything unnecessary or distracting?**
4. **Does the visual metaphor make sense?**
5. **Are colors used consistently with other lessons?**

## Example Scenes Breakdown

### Good Example: Cycle Clock

```python
class CycleClock(Scene):
    """
    Visualizes a cycle as a clock with rotating hand.
    Duration: ~45 seconds
    Key concepts: Cycles, time loops, rotation
    """
    def construct(self):
        # Clear progression:
        # 1. Title (3s)
        # 2. Static clock setup (3s)
        # 3. One rotation demo (4s)
        # 4. Multiple cycles with counter (8s)
        # 5. Tempo connection (4s)
        pass
```

**Why it works:**
- Single metaphor (clock = cycle)
- Progressive complexity
- Clear visual feedback (counter)
- Appropriate pacing

### Anti-Pattern: Information Overload

```python
# BAD - Too much at once
class OverloadedScene(Scene):
    def construct(self):
        # Shows cycles, mini-notation, effects, and stacking
        # all in one 2-minute scene
        pass
```

**Why it fails:**
- Multiple concepts
- No clear focus
- Too long
- Overwhelming

**Fix:** Split into 4 separate scenes, one per concept

## Collaboration & Reusability

### Shared Helper Functions

Create a shared utilities file for common patterns:

```python
# anim/music_utils.py
from manim import *

def create_timeline(beats=4, length=10):
    """Standard timeline used across multiple animations"""
    return NumberLine(
        x_range=[0, beats, 1],
        length=length,
        include_numbers=True
    )

def create_event_marker(position, sound_name, color=RED):
    """Standard event marker (dot + label)"""
    dot = Dot(position, color=color, radius=0.15)
    label = Text(sound_name, font_size=18).next_to(dot, DOWN)
    return VGroup(dot, label)
```

### Animation Libraries

For each lesson, consider creating a base class:

```python
class Lesson01Base(Scene):
    """Shared configuration for all Lesson 01 animations"""
    CYCLE_COLOR = BLUE
    BEAT_COLOR = YELLOW
    EVENT_COLOR = RED

    def create_standard_clock(self):
        """Clock visual used in multiple scenes"""
        pass
```

## Common Pitfalls to Avoid

### Don't:

- ❌ Animate too fast (viewers can't follow)
- ❌ Use tiny text (unreadable at 720p)
- ❌ Mix too many concepts in one scene
- ❌ Rely on color alone to convey information
- ❌ Create 5-minute scenes (too long)
- ❌ Use random or chaotic motion
- ❌ Forget to test render before integrating
- ❌ Assume viewers know music theory terms
- ❌ Skimp on wait times between actions

### Do:

- ✅ Pace for education, not entertainment
- ✅ Use large, high-contrast text
- ✅ Focus on one concept per scene
- ✅ Combine color, shape, and labels
- ✅ Keep scenes 30-90 seconds
- ✅ Use purposeful, smooth motion
- ✅ Test at multiple quality levels
- ✅ Label everything clearly
- ✅ Pause between major transitions

## Update Process

When lessons evolve:

1. **Check existing animations** - Can they be reused?
2. **Update docstrings** - Keep documentation current
3. **Version control** - Comment why changes were made
4. **Re-render if needed** - New exports to `/public/anim/videos/`
5. **Update lesson references** - Ensure paths still work
6. **Update per-video changelog** - Append a dated entry in matching `/public/anim/changelogs/...(.md|.mdx)` file for every video asset change

## Render Discipline for Spec Changes

- Any edit that changes a declarative spec, Manim scene, helper, or parameter (timing, colors, CPS, pattern data, etc.) **requires an immediate re-render** before the work is considered done.
- Use the canonical CLI workflow (swap in the correct spec file) so command history stays predictable:
  ```bash
  cd /path/to/music-course/anim
  python -m video_dsl.cli specs/<spec_file>.py \
    --render --media-dir ../public/anim \
    --use-wrapper -q l --disable-caching
  # Run this after building the frontend if the client bundle changed:
  # docker compose build web --no-cache
  ```
- Summaries must mention the exact command, quality flag, and resulting media path so reviewers can verify the fresh asset.
- When collaborating through the video-agent API, explicitly confirm whether a render occurred. The agent will enforce this policy—never claim a refreshed video unless you just ran the command or validated a newly generated file.
- After each render or video replacement, update the corresponding changelog entry before handoff.
