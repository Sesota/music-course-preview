#!/bin/bash
# Render script for Manim animations
# This script renders all lesson 01 animations to MP4 files
#
# Prerequisites:
# 1. Install Manim system-wide or in Docker:
#    Option A (system): pip install manim
#    Option B (Docker): docker pull manimcommunity/manim
#
# Usage:
#   ./render_animations.sh

set -e

ANIM_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="$ANIM_DIR/videos"

mkdir -p "$OUTPUT_DIR"

echo "🎬 Rendering Lesson 01 Animations..."

# Check if manim command exists
if command -v manim &> /dev/null; then
    MANIM_CMD="manim"
elif command -v docker &> /dev/null; then
    echo "Using Docker for Manim rendering..."
    MANIM_CMD="docker run --rm -v \"$ANIM_DIR:/manim\" manimcommunity/manim"
else
    echo "❌ Error: Neither manim command nor Docker found."
    echo "Please install Manim or Docker first."
    exit 1
fi

# Render animations at medium quality (720p30)
echo "📹 Rendering Cycle Clock..."
$MANIM_CMD -qm -o cycle_clock.mp4 lesson01_cycle_clock.py CycleClock

echo "📹 Rendering Event Distribution..."
$MANIM_CMD -qm -o event_distribution.mp4 lesson01_cycle_clock.py EventDistribution

echo "📹 Rendering Mini-Notation (Multiply)..."
$MANIM_CMD -qm -o mini_notation_multiply.mp4 lesson01_mini_notation.py MiniNotationMultiply

echo "📹 Rendering Mini-Notation (Rests)..."
$MANIM_CMD -qm -o mini_notation_rests.mp4 lesson01_mini_notation.py MiniNotationRests

echo "📹 Rendering Mini-Notation (Brackets)..."
$MANIM_CMD -qm -o mini_notation_brackets.mp4 lesson01_mini_notation.py MiniNotationBrackets

echo "📹 Rendering Stack Layers..."
$MANIM_CMD -qm -o stack_layers.mp4 lesson01_stack_layers.py StackLayers

echo "📹 Rendering Audio Effects..."
$MANIM_CMD -qm -o audio_effects.mp4 lesson01_effects.py AudioEffects

echo "📹 Rendering Swing Timing..."
$MANIM_CMD -qm -o swing_timing.mp4 lesson01_swing_tempo.py SwingTiming

echo "📹 Rendering Tempo Visualization..."
$MANIM_CMD -qm -o tempo_visualization.mp4 lesson01_swing_tempo.py TempoVisualization

echo "✅ All animations rendered successfully!"
echo "📁 Output directory: $OUTPUT_DIR"
