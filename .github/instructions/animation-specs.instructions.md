---
description: Standard format for animation specifications
---

# Animation Specification Instructions

## Purpose

Animation specs serve as the bridge between feature ideas and implementation. They provide clear, actionable instructions for developers while maintaining creative vision.

## Core Principles

1. **3Blue1Brown Minimalism**: Clean, functional design with impactful visualizations
2. **Audio-First**: Patterns must play their actual audio - music is learning
3. **Fast Iteration**: Optimize for quick rendering and rapid review cycles
4. **PoC Over Perfection**: Ship working versions, refine based on feedback
5. **Aha Moments**: Focus on insights that stick in learners' minds

## Specification Template

```markdown
# Animation: [Descriptive Name]

**File**: `anim/lesson[XX]_[snake_case_name].py`
**Scene Class**: `[PascalCaseName]`
**Duration**: [XX] seconds
**Resolution**: 720p30
**Voiceover**: Yes/No

## Educational Goal

[One paragraph explaining what learners will understand after seeing this animation]

## Scene Breakdown

### [0-5s] Introduction
- Fade in title: "[Title Text]"
- Background: [Color]
- Position: [Location]

### [5-15s] Main Visualization
- Create timeline using `TimelineHelpers.create_timeline(beats=4)`
- Add events at positions [list positions]
- Animate playhead sweep
- Color scheme: EVENT=RED, TIMELINE=GRAY

### [15-25s] Code Connection
- Show code snippet: `s("bd*4")`
- Highlight correspondence between code and visual
- Use `AnimationHelpers.create_code_display()`

### [25-30s] Conclusion
- Recap key insight
- Fade to final frame

## Visual Elements

### Colors (3Blue1Brown Minimal Palette)
- Primary: BLUE (#58C4DD) - main elements
- Accent: YELLOW (#FFFF00) - highlights only
- Background: BLACK or DARK_GRAY
- **Use sparingly**: 2-3 colors maximum per scene
- **No decorative elements**: Every color serves a function

### Typography
- Title: Font size 42, Bold
- Body: Font size 32
- Code: Font "Monospace", size 28

### Layout
- Title: TOP edge, 0.3 buffer
- Main content: CENTER
- Code: BOTTOM-LEFT corner

## Technical Implementation

### Required Helpers
- `TimelineHelpers.create_timeline()`
- `ClockHelpers.create_clock()`
- `AnimationHelpers.create_code_display()`

### New Helpers Needed
- [ ] `PatternParser.parse_mini_notation()` (if not exists)
- [ ] Custom transition effect

### Voiceover Script

```
[0-5s] "In Strudel, patterns loop continuously in cycles."
[5-15s] "Here's how bd*4 distributes four kick drums evenly across one cycle."
       **AUDIO SYNC**: Play "bd*4" pattern (actual Strudel audio)
[15-25s] "The asterisk tells Strudel to repeat the sound four times."
[25-30s] "Now you can see the relationship between code and rhythm."
```

### Audio Integration Strategy

- **Voiceover**: Use gTTS for placeholder, can replace with professional later
- **Pattern Audio**:
  - Export from Strudel REPL (TODO: document workflow)
  - Sync with visual events
  - Mix with voiceover (ducking when pattern plays)
- **Timing**: Pattern audio plays during visualization, voiceover explains before/after

### Dependencies
- Similar to: `lesson01_cycle_clock.py` (CycleClock scene)
- Reuses: Clock visualization pattern
- Extends: Adds pattern parsing

## Integration Notes

### Lesson Placement
- Target: Lesson 01, after "Understanding Cycles" section
- Before: Mini-notation introduction
- After: Basic cycle explanation

### MDX Integration
```mdx
<VideoPlayer
  src="/anim/videos/pattern_distribution.mp4"
  caption="Visualizing how bd*4 creates four evenly-spaced events"
/>
```

### Surrounding Context
- **Lead-in text**: "Let's see how this pattern actually distributes events..."
- **Follow-up text**: "Notice how each event is perfectly spaced. Try changing the number!"

## Testing Checklist

### Pre-Integration Requirements (MANDATORY)

**⚠️ CRITICAL**: Always render and debug BEFORE marking animation as complete!

```bash
# Runtime DSL render command (uses memory-capped wrapper + auto-copy)
cd /path/to/music-course/anim
python -m video_dsl.cli specs/[spec_file].py \
  --render --media-dir ../public/anim --use-wrapper \
  -q l --disable-caching
```

- `specs/[spec_file].py` is the declarative DSL entry (e.g., `lesson01_reference_morph.py`).
- The CLI automatically invokes `run_manim_with_limit.sh`, falls back to `python -m manim`, and copies the generated `LessonXXScene.*` outputs to the legacy filenames referenced by MDX.

### Checklist

- [ ] **Animation renders without errors** (fix ALL bugs)
- [ ] Duration matches spec (±2 seconds acceptable)
- [ ] All text is readable at 480p (low quality test)
- [ ] Colors match design system
- [ ] Voiceover syncs with visuals
- [ ] File exports to correct location
- [ ] Audio track is present (if voiceover)
- [ ] No import errors or missing dependencies
- [ ] Tested with `--disable_caching` flag

## Notes

- Consider adding subtle motion to keep visual interest during longer explanations
- Test with color-blind simulation
- Ensure voiceover pacing allows for comprehension
```

## Specification Guidelines

### What Makes a Good Spec

✅ **Clear educational goal** - Anyone can understand what learners gain
✅ **Precise timing** - Second-by-second breakdown
✅ **Concrete visuals** - Specific colors, sizes, positions
✅ **Reusable code** - References existing helpers
✅ **Integration ready** - Clear lesson placement
✅ **Testable** - Checklist for validation

### What to Avoid

❌ Vague descriptions ("make it look nice")
❌ Missing technical details
❌ Unrealistic complexity for timeline
❌ No connection to lesson content
❌ Ignoring existing visual language

## Complexity Estimates

### Simple (1-2 days)
- Reuses existing helpers extensively
- Single concept visualization
- No new animation techniques
- Example: Pattern variation comparison

### Medium (3-5 days)
- Some new helpers needed
- Multiple coordinated elements
- Moderate animation complexity
- Example: DAW timeline with layers

### Complex (1-2 weeks)
- Significant new development
- Novel animation approaches
- Multiple interacting systems
- Example: Interactive 3D visualization

## Review Process

1. **Self-review**: Does it meet all template requirements?
2. **Peer review**: Can another developer implement from this spec?
3. **User validation**: Does the user approve the approach?
4. **Technical review**: Are helpers and complexity estimates accurate?

## Version Control

When specs change:
- Keep changelog at bottom
- Note rationale for changes
- Update integration notes
- Re-validate complexity estimate

Example changelog:
```
## Changelog

### 2025-11-22
- Changed color scheme to match new design system
- Reduced duration from 35s to 30s for pacing
- Added vinyl record metaphor as alternative
```

## Render Policy After Spec Updates

- Specs are not "approved" until their paired video has been re-rendered with the latest changes applied.
- Immediately run the standard video DSL command (replace the filename with the actual spec) whenever you tweak timings, visuals, audio metadata, or helper usage:
  ```bash
  cd /path/to/music-course/anim
  python -m video_dsl.cli specs/<spec_file>.py \
    --render --media-dir ../public/anim \
    --use-wrapper -q l --disable-caching
  ```
- Document the exact command, quality flag, render timestamp, and destination file in your changelog entry so reviewers know the media is current.
- When working via the video-agent API, explicitly confirm whether a rerender occurred. If you cannot render (missing assets, failing command), pause and request what you need instead of claiming success.
