---
description: Review a lesson for quality and adherence to guidelines
argument-hint: Specify lesson file to review
tools: ['search', 'problems']
---

Review a music course lesson for quality, accuracy, and adherence to our guidelines by completing these tasks:

## Pre-Review Setup

1. **Load guidelines:**
   - Review [lesson content guidelines](../instructions/lesson-content.instructions.md)
   - Understand target audience: Complete beginners
   - Familiarize with project vision and goals

2. **Gather context:**
   - Identify lesson number and topic
   - Check prerequisites from previous lessons
   - Review related animations (if referenced)
   - Test code examples in Strudel REPL

## Structure & Organization Review

3. **Verify frontmatter:**
   - Title follows format: `Lesson XX · Descriptive Title`
   - Layout is specified: `../layouts/MainLayout.astro`
   - All metadata is present and correct

4. **Check required imports:**
   - `MiniRepl` component imported
   - `Box` component imported
   - `VideoPlayer` imported (if animations used)
   - No unused imports

5. **Evaluate heading hierarchy:**
   - Only one H1 (lesson title)
   - H2 for major sections
   - H3 for subsections (if needed)
   - No skipped heading levels
   - Headings are descriptive and clear

6. **Assess lesson flow:**
   - Opening: Goal statement is clear and compelling
   - "What You'll Learn" section with analogy
   - Concepts introduced in logical order
   - Each section builds on previous
   - Wrap-up section with recap and next steps

## Content Quality Review

7. **Beginner-friendliness:**
   - Language is conversational and encouraging
   - No unexplained jargon or acronyms
   - Technical terms defined when first introduced
   - Analogies are relatable and clear
   - Tone is supportive, never condescending
   - Avoids phrases like "simply", "just", "obviously"

8. **Technical accuracy:**
   - All Strudel code is syntactically correct
   - Function names match current API
   - Music theory concepts are accurate
   - Tempo/frequency conversions are correct
   - Sample names are valid

9. **Code examples:**
   - Each example is runnable
   - Examples build progressively
   - Code includes helpful inline comments
   - Followed by "What's happening?" explanation
   - Try-it instructions are clear
   - Complexity increases gradually

10. **Experimentation opportunities:**
    - Each major concept has `<Box>` experimentation section
    - Challenges are specific and actionable
    - Difficulty progresses from easy to advanced
    - Open-ended for creative exploration
    - Safe to fail (no wrong answers)

## Animation Integration Review

11. **Animation placement:**
    - Animations appear BEFORE code examples they illustrate
    - Abstract concepts have visual support
    - `<VideoPlayer>` paths are correct
    - Captions are clear and descriptive
    - No duplicate animations within lesson

12. **Animation references:**
    - Verify animation files exist at specified paths
    - Check that captions match animation content
    - Ensure animations support learning objectives

## Writing Style Review

13. **Voice and tone:**
    - Consistent use of second person ("you")
    - Present tense throughout
    - Active voice predominates
    - Conversational but professional
    - Encouraging and enthusiastic

14. **Formatting consistency:**
    - Unordered lists use `-`
    - Ordered lists use numbers for steps
    - **Bold** for emphasis and key terms
    - `Code style` for code, function names, mini-notation
    - Emojis used sparingly for section markers
    - Blockquotes (>) for tips and insights

15. **Readability:**
    - Paragraphs are concise (3-5 sentences)
    - Sentences are clear and direct
    - No run-on sentences
    - Appropriate use of whitespace
    - Scannable structure

## Interactive Elements Review

16. **MiniRepl components:**
    - `client:visible` attribute present
    - `tune` prop contains valid Strudel code
    - Code is properly formatted
    - Each followed by explanation

17. **Box components:**
    - Proper opening and closing tags
    - Clear header (**Experiment:** or **Challenge:**)
    - 2-3 concrete suggestions
    - Progressive difficulty

## YouTube Readiness Review

18. **Script-friendly writing:**
    - Can be read aloud naturally
    - Includes transition phrases
    - Descriptive of what will be seen/heard
    - Engagement hooks present
    - Natural pause points

19. **Visual thinking:**
    - Instructions for what to watch/listen for
    - Describes expected outcomes
    - Paint mental pictures before showing code

## Accessibility Review

20. **Cognitive accessibility:**
    - One concept per section
    - Clear explanations before complexity
    - Frequent recaps and summaries
    - Logical progression

21. **Visual accessibility:**
    - Code examples are well-formatted
    - Text formatting enhances readability
    - Not relying solely on color in explanations

## Review Deliverables

After completing the review, provide a comprehensive report organized by these categories:

### 1. Structure & Organization
- Issues found with heading hierarchy, flow, or required sections
- Suggestions for improving organization

### 2. Content Quality
- Beginner-friendliness concerns
- Technical inaccuracies or unclear explanations
- Missing definitions or concepts

### 3. Code Examples
- Syntax errors or non-functional code
- Missing explanations
- Opportunities for better progression

### 4. Writing Style
- Tone inconsistencies
- Grammar or clarity issues
- Formatting problems

### 5. Interactive Elements
- Component usage errors
- Missing experimentation opportunities

### 6. Animation Integration
- Missing or misplaced animations
- Path or caption issues

### 7. Strengths
- What works well in this lesson
- Effective teaching moments
- Strong examples or explanations

### 8. Priority Fixes
- Critical issues (must fix before publishing)
- Important improvements (should fix)
- Nice-to-have enhancements (optional)

### 9. Overall Assessment
- Readiness for publication (Ready / Needs revision / Major rework needed)
- Target audience appropriateness
- Learning objectives achieved
- YouTube production readiness

## Review Guidelines

**Be constructive:**
- Point out what works well, not just problems
- Provide specific suggestions, not just criticism
- Explain WHY something should change
- Offer concrete examples of improvements

**Be thorough:**
- Don't skip sections
- Test all code examples
- Check all links and paths
- Verify technical accuracy

**Be consistent:**
- Apply guidelines equally
- Use same standards across lessons
- Reference specific guideline sections

**Be practical:**
- Prioritize issues by severity
- Consider effort vs. impact
- Suggest realistic timelines

## Common Issues to Watch For

### Red Flags:
- ❌ Code that doesn't run
- ❌ Unexplained jargon
- ❌ Missing "What's happening?" explanations
- ❌ No experimentation opportunities
- ❌ Condescending language
- ❌ Broken animation paths
- ❌ Too complex too quickly

### Green Flags:
- ✅ Clear, tested code examples
- ✅ Relatable analogies
- ✅ Progressive complexity
- ✅ Frequent encouragement
- ✅ Hands-on challenges
- ✅ Visual + code explanations
- ✅ Beginner-appropriate pacing

Remember: The goal is to help create the best possible learning experience for complete beginners!
