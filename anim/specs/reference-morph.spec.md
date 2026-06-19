# Animation Spec: Reference Pattern - Linear to Circular Morph

**File**: `anim/lesson01_reference_morph.py`
**Scene Class**: `LinearToCircularMorph`
**Duration**: 25-30 seconds
**Resolution**: 720p30
**Voiceover**: Yes
**Audio**: Pattern plays during transformation

---

## Educational Goal

The "Aha Moment": Learners will see that the timeline and cycle are THE SAME THING - just different representations. The visual transformation makes this abstract concept concrete and unforgettable.

---

## Scene Breakdown

### [0-5s] Start with Linear
- Show complete linear timeline from previous animation
- All three layers with events
- **Voiceover**: "These two views might look different, but they're showing the exact same thing."

### [5-15s] The Transformation
- Timeline begins to curve
- Left and right ends move toward each other
- Events maintain their relative positions
- Smooth morphing animation (Bézier curve interpolation)
- **AUDIO SYNC**: Pattern audio plays
- **Voiceover**: "Watch what happens when the timeline wraps around..."

### [15-22s] Complete the Circle
- Ends connect, forming concentric circles
- Brief flash/highlight at connection point
- Playhead appears and rotates once
- **Voiceover**: "...the end connects back to the beginning. That's a cycle!"

### [22-30s] Side-by-Side Comparison
- Split screen: Linear (left) and Circular (right)
- Both animate simultaneously with same pattern
- **Voiceover**: "Same pattern, same timing, just different ways of seeing the loop."

---

## Visual Elements (3Blue1Brown Minimal)

### Colors
- Same as previous animations (blue/yellow/gray)
- Connection point: Brief white flash

### Animation Technique
- Use `Transform` with custom rate function
- Interpolate positions from straight line to circle arc
- Maintain dot spacing proportionally

### Layout
- Start: Linear timeline (80% width)
- End: Circular view (centered)
- Side-by-side: 40% width each

---

## Technical Implementation

### Mathematical Approach

```python
def morph_linear_to_circular(timeline, target_radius, duration=3):
    """
    Transform straight line to circle

    Strategy:
    1. For each event, calculate position on line (x coordinate)
    2. Map x to angle: theta = (x / line_length) * TAU
    3. Calculate circular position: (r*cos(theta), r*sin(theta))
    4. Interpolate from linear to circular over duration
    """

    # Get all event positions from timeline
    events = timeline.get_events()

    # Create target circular positions
    circular_positions = []
    for event in events:
        linear_x = event.get_x()
        linear_y = event.get_y()  # layer height

        # Map x to angle
        theta = (linear_x / timeline.width) * TAU

        # Map y to radius (layer determines which circle)
        radius = layer_to_radius(linear_y)

        # Circular position
        circ_pos = np.array([
            radius * np.cos(theta),
            radius * np.sin(theta),
            0
        ])
        circular_positions.append(circ_pos)

    # Animate transformation
    return Transform(
        timeline,
        create_circular_view(circular_positions),
        run_time=duration
    )
```

### Code Skeleton

```python
from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService

class LinearToCircularMorph(VoiceoverScene):
    def construct(self):
        self.set_speech_service(GTTSService())

        # [0-5s] Show linear
        with self.voiceover(text="These two views might look different, but they're showing the exact same thing.") as tracker:
            # Create linear timeline (reuse from ReferenceLinear)
            timeline = create_daw_timeline("bd*4, ~ sn ~ sn, hh*8")
            self.play(FadeIn(timeline))
            self.wait(tracker.duration)

        # [5-15s] Morph
        with self.voiceover(text="Watch what happens when the timeline wraps around...") as tracker:
            # Create target circular view
            circular = create_cycle_view("bd*4, ~ sn ~ sn, hh*8")

            # Perform transformation
            self.play(
                Transform(timeline, circular),
                run_time=tracker.duration
            )

        # [15-22s] Connection + rotation
        # ... (implementation continues)
```

---

## Audio Integration Strategy

### Voiceover
- 3 segments, total ~20 seconds

### Pattern Audio
- Plays during morph (5-15s)
- Continuous through rotation
- Fade out at side-by-side

---

## Dependencies

- **Combines**: ReferenceLinear + ReferenceCircular
- **Reuses**: Both timeline and cycle creation functions
- **New**: Morphing transformation math

---

## Integration Notes

### Lesson Placement
- **After**: Both linear and circular views shown separately
- **Creates**: "Same concept, different views" revelation

### MDX Integration
```mdx
Now for the moment of truth - watch how these connect:

<VideoPlayer
  src="/anim/videos/reference_morph.mp4"
  caption="The timeline wraps into a circle - they're the same thing!"
/>

This is the core insight: in Strudel, time is circular. The end is the beginning.
```

---

## Testing Checklist

- [ ] Morph animation is smooth
- [ ] Events maintain relative positions
- [ ] Connection point is clear
- [ ] Side-by-side sync works
- [ ] Audio timing matches visual
- [ ] Duration is 25-30s
- [ ] "Aha moment" lands

---

## Notes for Implementation

- This is the MOST IMPORTANT animation
- Focus on smooth, mesmerizing transformation
- Test morph at different speeds
- Consider adding subtle particle effects at connection point
- PoC can be simpler (discrete steps vs. smooth curve)
