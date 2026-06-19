---
description: Create Manim animations for music concepts
argument-hint: Specify animation concept and lesson number
tools: ['search', 'problems', 'todos']
---

Create educational Manim animations that visualize music theory and Strudel concepts by completing these tasks:

## Animation Planning

1. **Understand the concept:**
   - Review the [animation creation guidelines](../instructions/animation-creation.instructions.md)
   - Identify the specific music concept to visualize
   - Review the related lesson content for context
   - Determine learning objective: What should viewers understand after watching?

2. **Design the visual approach:**
   - Choose appropriate visual metaphor (clock, timeline, layers, waveform, etc.)
   - Plan the progression: What appears first, second, third?
   - Decide on scene duration (target: 30-90 seconds)
   - Sketch out key frames mentally

3. **Color and style choices:**
   - Use consistent color coding across lessons:
     - BLUE for cycles/time loops
     - YELLOW for beats/subdivisions
     - RED for sound events
     - GREEN for layering/combining
     - PURPLE for effects
   - Ensure high contrast for readability
   - Use shapes, labels, AND color (accessibility)

## File Structure

4. **Create Python file:**
   - Filename: `anim/lesson[XX]_[concept_name].py`
   - Include module docstring explaining all scenes
   - Import required libraries: `from manim import *`
   - Define color constants at top

5. **Scene class structure:**
   ```python
   class SceneName(Scene):
       """
       Docstring explaining:
       - What concept this visualizes
       - Expected duration
       - Key visual elements
       """
       def construct(self):
           # Implementation
           pass
   ```

## Animation Development

6. **Follow proven patterns:**
   - **Concept Introduction:** Title → Visual metaphor → Demonstration → Explanation
   - **Process Visualization:** Start state → Step-by-step transform → End state
   - **Comparison:** Split screen → Synchronized animations → Highlight differences
   - **Layer Building:** Individual layers → Combine → Show result

7. **Implement the scene:**
   - Start with title card (2-3 seconds display)
   - Build static elements first, then animate
   - Use appropriate timing (educational, not rushed)
   - Add clear labels and text
   - Include explanatory text at key moments

8. **Timing and pacing:**
   - Title card: 2-3 seconds
   - Static explanations: 2-3 seconds
   - Transformations: 1-2 seconds
   - Quick highlights: 0.3-0.5 seconds
   - Pause before transitions: 0.5-1 second
   - Total scene: 30-90 seconds

9. **Text and labels:**
   - Minimum font size: 24pt
   - Titles: 48pt, bold
   - Explanations: 32pt
   - Labels: 24pt
   - Use high contrast colors
   - Position text consistently (titles top, explanations bottom)

## Code Quality

10. **Write clean, reusable code:**
    - Create helper methods for repeated patterns
    - Use descriptive variable names
    - Add comments explaining complex animations
    - Follow Python style guidelines (PEP 8)

11. **Documentation:**
    - Complete docstrings for module and classes
    - Explain helper methods
    - Document any non-obvious design choices
    - Note which lesson this supports

## Testing

12. **Test render at multiple qualities:**
    ```bash
    # Quick test (480p, 15fps)
    manim -ql anim/lessonXX_concept.py SceneName

    # Medium quality (720p, 30fps)
    manim -qm anim/lessonXX_concept.py SceneName

    # High quality (1080p, 60fps)
    manim -qh anim/lessonXX_concept.py SceneName
    ```

13. **Review rendered output:**
    - Is text readable at 720p?
    - Are colors distinct and meaningful?
    - Does timing allow for comprehension?
    - Is the concept clear without audio?
    - Any distracting elements?

## Integration

14. **Export for lesson:**
    ```bash
    # Export with descriptive name
    manim -qm -o descriptive_name.mp4 anim/lessonXX_concept.py SceneName
    ```

15. **Move to public directory:**
    - Place rendered video in `/public/anim/videos/`
    - Use consistent naming: `lessonXX_concept_name.mp4`

16. **Update lesson MDX:**
    - Add `<VideoPlayer>` component at appropriate location
    - Write clear, descriptive caption
    - Test that path works in browser

## Quality Checklist

Before marking animation complete, verify:

- [ ] Animation renders without errors
- [ ] Duration is appropriate (30-90 seconds)
- [ ] Text is readable at 720p
- [ ] Colors are distinct and consistent with other lessons
- [ ] Timing allows for comprehension (not too fast)
- [ ] Concept is clear without audio explanation
- [ ] File properly named (`lessonXX_concept.py`)
- [ ] Docstrings are complete
- [ ] Helper methods are documented
- [ ] Output file saved to `/public/anim/videos/`
- [ ] Integrated into lesson MDX with caption
- [ ] Self-review: Would a 14-year-old understand this?

## Common Animation Types

### Rhythm/Pattern Visualization
- Timeline with event markers
- Circular clock with rotating hand
- Grid showing mini-notation structure

### Pitch/Melody
- Vertical scale (higher = higher pitch)
- Piano roll or notation
- Frequency spectrum

### Effects/Processing
- Waveform transformations
- Filter visualization (cutoff, resonance)
- Layering/stacking visuals

### Timing/Tempo
- Metronome animation
- BPM to CPS conversion
- Swing vs. straight timing comparison

## Deliverables

After completing the animation, provide:

1. **Animation summary:**
   - Scene name and file location
   - Concept visualized
   - Duration
   - Key visual elements used

2. **Integration details:**
   - Where in lesson this should appear
   - Caption text
   - Path to rendered video

3. **Technical notes:**
   - Any special rendering requirements
   - Helper functions created (for reuse)
   - Suggested improvements for future versions

## Style Reminders

- **Educational focus:** Clarity over flash
- **Pacing:** Give time to understand
- **Accessibility:** Color + shape + labels
- **Consistency:** Reuse visual metaphors across lessons
- **Simplicity:** One concept per scene

Remember: Animations should make abstract concepts concrete and intuitive for complete beginners!
