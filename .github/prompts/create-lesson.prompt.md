---
description: Create a new lesson for the music course
argument-hint: Specify lesson number and topic
tools: ['search', 'problems', 'todos']
---

Create a new music theory and Strudel live-coding lesson by completing these tasks:

## Lesson Planning

1. **Understand the context:**
   - Review the [lesson content guidelines](../instructions/lesson-content.instructions.md)
   - Check existing lessons to maintain consistency and progression
   - Identify prerequisite concepts from previous lessons

2. **Define lesson scope:**
   - Lesson number and title (e.g., "Lesson 04 · Rhythm Patterns")
   - Main learning objective (one sentence goal statement)
   - 3-5 key concepts to teach
   - Prerequisite knowledge required

3. **Plan the structure:**
   - Opening analogy or metaphor
   - 4-6 major sections, each introducing one concept
   - Progressive code examples that build on each other
   - Experimentation challenges for hands-on learning
   - Wrap-up section with recap and next lesson tease

## Content Creation

4. **Write the MDX file:**
   - Create `src/pages/lesson-[XX]-[topic-slug].mdx`
   - Include proper frontmatter (title, layout)
   - Import required components (MiniRepl, Box, VideoPlayer)
   - Follow beginner-friendly writing style
   - Use present tense, active voice, second person ("you")

5. **Develop code examples:**
   - Start with simple, working examples
   - Build complexity gradually
   - Add inline comments explaining new syntax
   - Test every code example in Strudel REPL
   - Include "What's happening?" explanations after each example

6. **Add experimentation boxes:**
   - Use `<Box>` component for hands-on challenges
   - Provide 2-3 specific variations to try
   - Encourage creative exploration
   - Make challenges progressively more complex

7. **Identify animation needs:**
   - Note which concepts need visual explanations
   - Plan animation placements (before code examples)
   - Write descriptive captions for each animation
   - Create placeholders: `<VideoPlayer src="/anim/videos/lessonXX_concept.mp4" caption="..." />`

## Technical Validation

8. **Verify technical accuracy:**
   - All Strudel code examples are syntactically correct
   - Function names match current Strudel API
   - Code examples run without errors
   - Music theory terms are used correctly
   - Tempo/frequency conversions are accurate

9. **Check structure:**
   - Heading hierarchy is correct (H1 → H2 → H3)
   - Lists are formatted consistently
   - Code blocks use proper syntax highlighting
   - Frontmatter is complete

## Quality Review

10. **Ensure beginner-friendliness:**
    - No unexplained jargon or acronyms
    - Every technical term is defined when first used
    - Analogies are relatable and clear
    - Language is encouraging, not condescending
    - Complexity builds gradually

11. **Verify lesson flow:**
    - Each section builds logically on previous
    - Concepts connect to real-world music
    - Examples progress from simple to complex
    - Final example demonstrates all concepts together

12. **Check integration:**
    - All component imports are present
    - Animation paths use correct format
    - Links to previous lessons work
    - Code is copy-paste ready

## Deliverables

After completing the above tasks, provide:

1. **Lesson summary:**
   - Lesson number and title
   - Learning objectives achieved
   - Key concepts covered
   - Prerequisites required

2. **Animation requirements:**
   - List of animations needed (scene names and descriptions)
   - Where each animation should be placed in the lesson
   - Concepts each animation should visualize

3. **Next steps:**
   - Create animations using the [animation creation guidelines](../instructions/animation-creation.instructions.md)
   - Test lesson interactively in browser
   - Prepare for YouTube production using [YouTube guidelines](../instructions/youtube-content.instructions.md)

## Style Reminders

- **Tone:** Conversational, encouraging, beginner-friendly
- **Structure:** One concept per section, progressive complexity
- **Code:** Tested, commented, building on previous examples
- **Engagement:** Frequent "Try it" and experimentation opportunities
- **Accessibility:** Clear explanations, no assumed knowledge

Remember: The goal is to make music creation accessible and fun for complete beginners!
