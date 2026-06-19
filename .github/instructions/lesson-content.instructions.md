---
applyTo: 'src/pages/lesson-*.mdx'
---
# Lesson Content Creation Instructions

These guidelines ensure consistent, beginner-friendly lessons that combine interactive code with visual animations for teaching music theory and creative live-coding with Strudel.

## Project Vision

We're teaching music theory and creative music live-coding to **complete beginners** - people who may have never written code or studied music theory. Every lesson should feel approachable, hands-on, and rewarding.

## Target Audience

- **Complete beginners** in both programming and music theory
- Age range: teens to adults
- Goal: Make electronic music through live-coding
- Learning style: Visual learners who benefit from animations and interactive examples

## Lesson Structure

### Required Frontmatter

```mdx
---
title: Lesson XX · Descriptive Title
layout: ../layouts/MainLayout.astro
---
```

### Required Imports

```mdx
import { MiniRepl } from '../components/MiniRepl';
import { Box } from '../components/Box';
import VideoPlayer from '../components/VideoPlayer.astro';
```

### Lesson Organization

1. **Title and Goal Statement** (H1)
   - Format: `# Lesson XX · Descriptive Title`
   - Immediately follow with: `**Goal:** [One-sentence learning objective]`

2. **What You'll Learn Section** (🎯)
   - Use a relatable analogy (LEGO blocks, building a sandwich, etc.)
   - Bullet list of 3-5 key concepts
   - End with encouraging statement: "No music theory required!"

3. **Conceptual Sections** (H2 headings)
   - Each introduces ONE core concept
   - Start with plain language explanation
   - Include a Manim animation when introducing abstract concepts
   - Follow with interactive code example
   - End with experimentation box

4. **Progressive Code Examples**
   - Each example builds on the previous
   - Include explanatory comments in code
   - Follow each `<MiniRepl>` with "What's happening?" explanation

5. **Experimentation Boxes**
   - Use `<Box>` component for hands-on challenges
   - Format: **Experiment:** or **Challenge:** or **Try this:**
   - 2-3 concrete variations to try

6. **Final Section** (H2: Wrap-Up & Next Steps)
   - Recap the 3-5 key learnings
   - Encourage experimentation
   - Tease next lesson's topic

## Writing Style

### Tone & Voice

- **Conversational but not condescending**: "Think of it like..." not "As you probably know..."
- **Encouraging**: Use phrases like "You've got this!" and "That's it!"
- **Active voice**: "You're building a pattern" not "A pattern is being built"
- **Present tense**: "The cycle repeats" not "The cycle will repeat"

### Analogies & Metaphors

- Use **everyday objects**: clocks, LEGO blocks, layers in a sandwich, painting
- Visual analogies work best: "like a clock face" "like stacking pancakes"
- Avoid technical music jargon unless you define it in simple terms

### Explanatory Language

**Good:**
- "A cycle is like one rotation around a clock"
- "The `*` symbol tells Strudel to repeat this sound"
- "Stack combines patterns like layers in a sandwich"

**Avoid:**
- "Utilize the multiplication operator to iterate"
- "Concatenate multiple patterns via the stack function"
- Technical terms without explanation

### Code Comments

- Explain WHY, not just WHAT
- Use friendly language
- Keep comments short (one line)

```javascript
// Good
s("bd*4").sound("bd") // 4 kick drums evenly spread across the cycle

// Avoid
s("bd*4").sound("bd") // Plays bd sample 4 times
```

## Animation Integration

### When to Use Animations

- **Abstract concepts**: cycles, timing, event distribution
- **Pattern transformations**: showing how mini-notation creates patterns
- **Visual processes**: layering, effects, tempo changes
- **Comparisons**: straight vs. swing timing, different effects

### Animation Placement

```mdx
<VideoPlayer
  src="/anim/videos/animation_name.mp4"
  caption="Clear description of what the animation shows"
/>
```

- Place animations BEFORE the code example they illustrate
- Caption should complete the sentence: "Visualizing..."
- Don't repeat animation within the same lesson
- Every video must have a matching changelog file under `/public/anim/changelogs/...` (mirroring the video path and filename under `/public/anim/videos/`, using `.md` or `.mdx`)
- Keep changelogs iterative: append a dated bullet whenever the referenced video asset changes

### Creating Caption Text

**Good captions:**
- "Visualizing the cycle as a clock - one rotation = one complete loop"
- "Understanding tempo: How CPS relates to BPM"
- "Comparing straight vs. swung timing"

**Avoid:**
- "Animation" or "Video"
- Vague descriptions: "The cycle concept"

## Interactive Code Examples

### MiniRepl Component Usage

```mdx
<MiniRepl
  client:visible
  tune={`s("bd*4").sound("bd")`}
/>
```

### Code Example Best Practices

1. **Runnable from the start**: No setup required beyond Lesson 01's initial setup
2. **Progressive complexity**: Each example adds ONE new concept
3. **Commented code**: Explain new syntax inline
4. **Copy-friendly**: User should be able to copy/paste and it works

### Example Template

```mdx
<MiniRepl
  client:visible
  tune={`s("bd*4 sd*2")  // 4 kicks, 2 snares per cycle
.gain(0.8)`}
/>

**Try it:**
1. Click the ▶️ play button
2. Listen for the kick-snare pattern
3. Try changing the numbers

> **What's happening?**
> - `s("bd*4 sd*2")` creates two patterns that play together
> - `bd*4` = 4 kick drums evenly spaced
> - `sd*2` = 2 snare drums at beat 1 and 3
```

## Experimentation & Challenges

### Box Component Usage

```mdx
<Box>

**Experiment:**
- Try `s("bd*8")` for faster kicks
- Mix sounds: `s("bd*4 sd*2 hh*8")`
- Add effects: `.gain(0.5).lpf(800)`

</Box>
```

### Crafting Good Challenges

- **Specific**: "Try X" not "Change the pattern"
- **Progressive difficulty**: Easy → Medium → Advanced
- **Open-ended**: Allow creative exploration
- **Safe to fail**: No wrong answers, just different sounds

## Technical Accuracy

### Strudel Code Syntax

- All code examples must be valid Strudel/JavaScript
- Test every code block before publishing
- Use current Strudel API (check `samples()` loading, function names)

### Music Theory Accuracy

- Define terms when first introduced
- Use standard music terminology (BPM, cycle, pattern)
- Provide accurate tempo/frequency conversions

### Animation References

- Confirm animation file exists before referencing
- Use correct path: `/anim/videos/filename.mp4`
- Animation name should match scene name in Python file

## Formatting Standards

### Headings

- H1: Lesson title only (once per lesson)
- H2: Major sections
- H3: Subsections (use sparingly)
- Never skip heading levels

### Lists

- Use `-` for unordered lists
- Use `1.` for ordered/step-by-step lists
- Keep list items parallel in structure

### Emphasis

- **Bold** for UI elements, key terms, emphasis
- `code style` for: code snippets, function names, mini-notation
- *Italic*: Avoid (use bold or quotes instead)

### Emojis

Use emojis sparingly for section markers:
- 🎯 What You'll Learn
- 💡 Tips/Insights
- ⚠️ Cautions
- 🎵 Music theory notes

### Blockquotes

Use `>` for explanatory notes:

```mdx
> 💡 **Pro tip**: CPS stands for Cycles Per Second - it's Strudel's way of measuring tempo.
```

## Lesson Progression

### Lesson Dependencies

- **Lesson 01**: Always reference initial setup (samples loading, tempo setting)
- **Later lessons**: Briefly recap dependencies ("Remember cycles from Lesson 01?")
- Link back to previous lessons when building on concepts

### Skill Building

Each lesson should:
1. Introduce 3-5 new concepts
2. Build on 2-3 previous concepts
3. End with complete, playable pattern
4. Tease next lesson's concepts

## YouTube Readiness

### Script-Friendly Writing

- Write in a way that can be read aloud naturally
- Break long paragraphs into smaller chunks
- Use transition phrases: "Now let's...", "Notice how...", "Here's the cool part..."

### Visual Thinking

- Describe what viewers will see/hear
- Use the phrase "You'll notice..." or "Listen for..."
- Paint mental pictures before showing code

### Engagement Hooks

- Start sections with questions: "What if we want to make it swing?"
- Use curiosity gaps: "But here's where it gets interesting..."
- Celebrate small wins: "And just like that, you've created your first groove!"

## Common Pitfalls to Avoid

### Don't:

- ❌ Assume prior music knowledge
- ❌ Use unexplained jargon or acronyms
- ❌ Include code that doesn't run
- ❌ Reference non-existent animations
- ❌ Skip the "What's happening?" explanations
- ❌ Make examples too complex too quickly
- ❌ Forget the experimentation boxes
- ❌ Use condescending language ("obviously", "simply", "just")

### Do:

- ✅ Define every term the first time it appears
- ✅ Test all code examples
- ✅ Build complexity gradually
- ✅ Include both visual and code explanations
- ✅ Encourage experimentation
- ✅ Use positive, encouraging language
- ✅ Link concepts to real-world music

## Checklist Before Publishing

- [ ] Frontmatter is complete and correct
- [ ] All imports are present
- [ ] Title follows `Lesson XX · Title` format
- [ ] Goal statement is clear and concise
- [ ] "What You'll Learn" section uses analogy
- [ ] Every abstract concept has an animation
- [ ] All `<VideoPlayer>` paths exist and work
- [ ] Every referenced video has an up-to-date changelog in `/public/anim/changelogs/`
- [ ] Every `<MiniRepl>` code example has been tested
- [ ] Each code example has "What's happening?" explanation
- [ ] Experimentation boxes follow each major concept
- [ ] All Strudel syntax is current and correct
- [ ] Music theory terms are defined
- [ ] Headings follow proper hierarchy
- [ ] Lesson ends with recap and next steps
- [ ] Language is beginner-friendly and encouraging
- [ ] No unexplained jargon or acronyms
