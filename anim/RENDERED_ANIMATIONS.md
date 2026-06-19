# Rendered Animations Overview

All animations have been successfully rendered at 720p30 (medium quality) using Manim Community v0.19.0 in Docker.

## Animation Files

### From `lesson01_cycle_clock.py`

1. **cycle_clock.mp4** (916K, 31 animations)
   - Shows the cycle concept as a rotating clock hand
   - Visualizes one complete rotation = one cycle
   - Introduces the fundamental timing metaphor

2. **event_distribution.mp4** (851K, 33 animations)
   - Demonstrates how events are distributed across a cycle
   - Shows different pattern densities (bd*1, bd*2, bd*4)
   - Visualizes even spacing of sound events

### From `lesson01_mini_notation.py`

3. **mini_notation_multiply.mp4** (1017K, 42 animations)
   - Explains the `*` operator in mini-notation
   - Shows `bd*4` = 4 evenly spaced kicks
   - Compares different multiplication values

4. **mini_notation_rests.mp4** (560K, 23 animations)
   - Introduces the `~` symbol for silences
   - Shows how rests create space in patterns
   - Demonstrates `bd ~ bd ~` pattern

5. **mini_notation_brackets.mp4** (738K, 21 animations)
   - Explains `[]` for grouping sounds
   - Shows how brackets subdivide time
   - Demonstrates `[bd sd]` pattern

### From `lesson01_stack_layers.py`

6. **stack_layers.mp4** (1.2M, 47 animations)
   - Visualizes the `stack()` function
   - Shows kick (red), snare (green), hihat (yellow) layers
   - Demonstrates how patterns combine vertically

### From `lesson01_effects.py`

7. **audio_effects.mp4** (1.6M, 40 animations)
   - Three effect visualizations:
     - Lowpass cutoff filter (frequency spectrum narrowing)
     - Distortion (waveform clipping)
     - Reverb (room size and echo decay)

### From `lesson01_swing_tempo.py`

8. **swing_timing.mp4** (1.4M, 63 animations)
   - Compares straight timing vs. swing timing
   - Shows how swing delays alternating notes
   - Side-by-side visual comparison

9. **tempo_visualization.mp4** (1.1M, 39 animations)
   - Explains CPS (Cycles Per Second) vs. BPM (Beats Per Minute)
   - Shows conversion: CPS = BPM ÷ 60 ÷ 4
   - Animated metronome demonstrating tempo

## Total Stats

- **9 animations** covering all Lesson 01 concepts
- **308 total animation steps** across all scenes
- **9.4 MB total** of video content
- **720p30 quality** (suitable for web and YouTube)

## Usage in Lessons

All animations are referenced in `/src/pages/lesson-01-groove.mdx` using the `<VideoPlayer>` component:

```mdx
<VideoPlayer
  src="/anim/videos/cycle_clock.mp4"
  caption="Visualizing the cycle as a clock - one rotation = one loop"
/>
```

## Viewing Locally

1. Start the dev server: `npm run dev`
2. Navigate to: http://localhost:9006/lesson-01-groove
3. Scroll through the lesson to see animations embedded at key learning moments

## Technical Details

- **Rendering Engine**: Manim Community v0.19.0
- **Container**: manimcommunity/manim Docker image
- **Resolution**: 1280x720 (720p)
- **Frame Rate**: 30 fps
- **Quality Flag**: `-qm` (medium quality)
- **Render Time**: ~2-3 seconds per animation (with caching)
