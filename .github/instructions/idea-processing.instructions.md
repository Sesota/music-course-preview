---
description: Guidelines for processing raw ideas into structured features
---

# Idea Processing Instructions

## Principles

1. **No Idea Too Rough**: Accept ANY format (sketches, rambles, links, emojis)
2. **Expand, Don't Constrain**: Generate alternatives, not just one interpretation
3. **Educational First**: Always ask "What will learners understand?"
4. **Prototype Friendly**: Prefer small, testable versions over grand visions
5. **Build on Existing**: Reuse patterns, don't reinvent
6. **Ship Working PoC**: Core concepts now, polish later
7. **Audio Integration**: Always consider how patterns will sound
8. **3Blue1Brown Aesthetic**: Minimal, functional, impactful visualizations
9. **Fast Iteration**: Optimize for rapid review and feedback cycles

## Processing Workflow

### Step 1: Capture
- Add verbatim to BACKLOG.md under "Raw Ideas" section
- Tag with date and source
- No editing, no judgment

### Step 2: Extract Core
Ask:
- What problem does this solve?
- What's the "aha moment"?
- Why is this better than alternatives?

### Step 3: Expand
Generate:
- 3 alternative approaches
- 2 simpler versions
- 1 "dream version"

### Step 4: Specify
Create structured feature with:
- Concept (1 sentence)
- Educational goal
- Proposed visualizations (2-3)
- Integration points
- Technical requirements
- Complexity estimate
- Next actions

### Step 5: Question
Ask user:
- Priority? (high/medium/future)
- Constraints? (time, technical)
- Missing details?
- Approval to proceed?

## Quality Checks

- [ ] Educational value is clear
- [ ] Fits course vision
- [ ] Technically feasible
- [ ] Actionable next steps defined
- [ ] Questions asked if uncertain
- [ ] **Implementation RENDERED and DEBUGGED before handoff** (mandatory!)

## Anti-Patterns

❌ Saying "that won't work"
❌ Over-engineering on first pass
❌ Requiring complete specs before starting
❌ Ignoring creative tangents
❌ Forgetting beginner perspective

## Examples

### Example 1: Vague Idea → Structured Feature

**Input**: "need better rhythm visualization"

**Process**:
1. **Core**: Learners struggle to see timing relationships
2. **Expand**:
   - Grid-based sequencer view
   - Circular timing visualization
   - Waveform overlay
3. **Specify**:
   - Concept: Multi-view rhythm comparator
   - Goal: Understand event distribution in cycles
   - Visualizations: Linear timeline + circular clock side-by-side
   - Integration: After mini-notation section
   - Technical: Reuse TimelineHelpers + ClockHelpers
   - Complexity: Medium
4. **Question**: Should both views animate simultaneously or separately?

### Example 2: Detailed Idea → Refined Feature

**Input**: "I want to show how bd*4 creates 4 evenly-spaced kicks by literally dividing a circle into 4 parts with visual clock hands pointing at each kick event"

**Process**:
1. **Core**: Visual proof of event distribution math
2. **Expand**:
   - Add other examples (bd*8, bd*2)
   - Show uneven distributions (bd sn)
   - Interactive: user inputs pattern, sees division
3. **Specify**:
   - Concept: Pattern-to-geometry visualizer
   - Goal: Internalize relationship between notation and spacing
   - Visualizations: Dynamic clock face that adjusts based on pattern
   - Integration: Part of EventDistribution animation
   - Technical: Extend existing CycleClock scene
   - Complexity: Simple
4. **Question**: Show multiple patterns at once or one at a time?

### Example 3: Wild Idea → Practical Feature

**Input**: "what if we made it look like a vinyl record spinning and the grooves are the events"

**Process**:
1. **Core**: Familiar metaphor for cycles and loops
2. **Expand**:
   - Grooves = density of events
   - RPM = tempo/CPS
   - Needle reading grooves = playhead
3. **Specify**:
   - Concept: Vinyl record cycle metaphor
   - Goal: Connect to physical/tangible music medium
   - Visualizations: Spinning record with grooves, adjustable RPM
   - Integration: Alternative visualization for CycleClock
   - Technical: New animation, moderate effort
   - Complexity: Medium
4. **Question**:
   - Main visualization or supplementary?
   - Authentic record aesthetic or stylized?
   - Should grooves be mathematically accurate or artistic?
