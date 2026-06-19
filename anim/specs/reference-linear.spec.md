# Animation Spec: Reference Pattern - Linear DAW View

**File**: `anim/lesson01_reference_linear.py`
**Scene Class**: `ReferenceLinear`
**Duration**: 35-40 seconds
**Resolution**: 720p30
**Voiceover**: Yes (extensive)
**Audio**: Pattern `"bd*4, ~ sn ~ sn, hh*8"` plays during visualization

---

## Educational Goal

Learners will see how Strudel's mini-notation translates into precise timing on a linear timeline. They'll understand that patterns have three simultaneous layers (kick, snare, hi-hat) all playing within one cycle, like a DAW sequencer.

---

## Scene Breakdown

### [0-5s] Introduction
- Fade in title: "The Reference Pattern"
- Subtitle: `"bd*4, ~ sn ~ sn, hh*8"`
- Minimal text, center screen
- **Voiceover**: "Let's visualize our first complete drum pattern."

### [5-10s] Build Timeline
- Horizontal line appears (10 units wide)
- Divide into 4 beats with subtle grid lines
- Three lanes emerge vertically:
  - Top: Kick drum (blue)
  - Middle: Snare drum (yellow)
  - Bottom: Hi-hat (white/gray)
- **Voiceover**: "Here's a timeline divided into one cycle with three layers."

### [10-20s] Populate Events
- Parse pattern and place events:
  - `bd*4` → 4 blue dots at 0.0, 0.25, 0.5, 0.75
  - `~ sn ~ sn` → 2 yellow dots at 0.25, 0.75 (rests are gaps)
  - `hh*8` → 8 white dots evenly distributed
- Animate each layer appearing sequentially
- **Voiceover**: "bd*4 creates four evenly-spaced kicks. Tildes are rests, so snare only plays twice. Hi-hats fire eight times per cycle."
- **AUDIO SYNC**: Start playing pattern audio at 15s

### [20-30s] Playhead Sweep
- Vertical line (playhead) sweeps left to right
- Events light up as playhead passes
- Pattern audio continues playing
- One complete cycle pass
- **Voiceover**: "Watch as all three layers complete in the same amount of time."

### [30-35s] Tempo Demonstration
- Timeline compresses (faster BPM)
- Playhead sweeps faster
- Then expands (slower BPM)
- Playhead sweeps slower
- **Voiceover**: "Changing tempo affects how fast the cycle plays, but the pattern stays the same."

### [35-40s] Conclusion
- Freeze final frame with all elements visible
- Fade to black
- **Voiceover**: "This is how your code becomes rhythm."

---

## Visual Elements (3Blue1Brown Minimal)

### Colors
- **Kick**: `#58C4DD` (blue)
- **Snare**: `#FFFF00` (yellow)
- **Hi-hat**: `#AAAAAA` (light gray)
- **Timeline**: `#444444` (dark gray)
- **Playhead**: `#FFFFFF` (white, slightly transparent)
- **Background**: `#000000` (black)

### Typography
- Title: Sans-serif, size 42, center
- Subtitle (code): Monospace, size 32, center
- Labels: Sans-serif, size 24

### Layout
- Timeline spans 80% of screen width
- Centered vertically
- Lane height: 1 unit each, 0.3 spacing between
- Grid lines: subtle, 0.1 opacity

### Event Markers
- Dots: radius 0.15
- Glow when playhead hits (scale 1.3 briefly)

---

## Technical Implementation

### Required Helpers (Existing)
```python
from manim_utils import Colors, TimelineHelpers, AnimationHelpers
```

### New Functions Needed
```python
def parse_mini_notation(pattern_string):
    """
    Parse "bd*4, ~ sn ~ sn, hh*8" into event list
    Returns: [
        ("bd", 0.0, "kick"),
        ("bd", 0.25, "kick"),
        ...
    ]
    """
    pass

def create_daw_timeline(pattern, width=10, height=4):
    """
    Create linear timeline with 3 lanes and events
    """
    pass
```

### Code Skeleton

```python
from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService

class ReferenceLinear(VoiceoverScene):
    def construct(self):
        # Setup voiceover
        self.set_speech_service(GTTSService())

        # [0-5s] Title
        with self.voiceover(text="Let's visualize our first complete drum pattern.") as tracker:
            title = Text("The Reference Pattern", font_size=42)
            subtitle = Text('"bd*4, ~ sn ~ sn, hh*8"', font="Monospace", font_size=32)
            subtitle.next_to(title, DOWN)
            self.play(Write(title), Write(subtitle))
            self.wait(tracker.duration)

        self.play(FadeOut(title), FadeOut(subtitle))

        # [5-10s] Build timeline
        # ... (implementation continues)
```

---

## Audio Integration Strategy

### Voiceover Tracks
- Use gTTS for placeholder
- 5 separate voiceover segments
- Total voiceover: ~25 seconds

### Pattern Audio
- Export from Strudel REPL:
  ```javascript
  // In Strudel:
  s("bd*4, ~ sn ~ sn, hh*8")
    .cps(0.9)
    .record() // Need to document this workflow
  ```
- Save as `pattern_reference.mp3`
- Mix with voiceover (duck voiceover when pattern plays)

### Sync Points
- 15s: Start pattern audio
- 20-30s: Pattern audio continues during playhead sweep
- 30s: Fade out pattern audio

---

## Dependencies

- **Similar to**: `lesson01_event_distribution.py`
- **Reuses**: Timeline grid concept
- **Extends**: Adds multi-layer visualization

---

## Integration Notes

### Lesson Placement
- **Target**: Lesson 01, Section "Understanding Patterns"
- **After**: Basic cycle introduction
- **Before**: Mini-notation deep dive

### MDX Integration
```mdx
Before we dive into the notation, let's see what this pattern actually looks like:

<VideoPlayer
  src="/anim/videos/reference_linear.mp4"
  caption="Visualizing bd*4, ~ sn ~ sn, hh*8 on a linear timeline"
/>

Notice how all three layers fit within one cycle...
```

---

## Testing Checklist

- [ ] Pattern parser handles rests correctly
- [ ] Events are evenly distributed
- [ ] Playhead timing matches audio
- [ ] Tempo changes are smooth
- [ ] Audio and visual sync
- [ ] Renders without errors
- [ ] Duration is 35-40s
- [ ] All text readable at 720p

---

## Notes for Implementation

- Prioritize core visualization first (static timeline with events)
- Add playhead animation second
- Tempo changes are optional for PoC
- Audio sync can be manual timing for now
- Fast rendering > perfect timing initially
