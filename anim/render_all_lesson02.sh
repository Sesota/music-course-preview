#!/bin/bash
# Render all Lesson 02 animations
# Usage: ./render_all_lesson02.sh [quality]
# Quality: l (low/fast), m (medium), h (high) - default is m

set -e

QUALITY="${1:-m}"  # Default to medium quality

echo "🎬 Rendering all Lesson 02 animations at quality: $QUALITY"
echo "=================================================="

cd /path/to/music-course
source .venv/bin/activate

SPECS=(
  "lesson02_pitch_intro"
  "lesson02_scales"
  "lesson02_melodic_rhythm"
  "lesson02_bass"
  "lesson02_automation"
  "lesson02_multiple_automation"
  "lesson02_layering"
  "lesson02_evolving"
  "lesson02_complete_piece"
  "lesson02_probability"
)

TOTAL=${#SPECS[@]}
CURRENT=0

for spec in "${SPECS[@]}"; do
  CURRENT=$((CURRENT + 1))
  echo ""
  echo "[$CURRENT/$TOTAL] Rendering $spec..."
  echo "----------------------------------------"
  
  python -m anim.video_dsl.cli \
    "anim/specs/${spec}.py" \
    --render \
    --media-dir public/anim \
    -q "$QUALITY" \
    --preload-audio skip \
    2>&1 | grep -E "(INFO|ERROR|File ready|Rendered)" || true
  
  # Check if video was created
  VIDEO_PATH="public/anim/videos/${spec}/"
  if [ -d "$VIDEO_PATH" ]; then
    VIDEO_FILE=$(find "$VIDEO_PATH" -name "*.mp4" -not -path "*/partial_movie_files/*" | head -1)
    if [ -f "$VIDEO_FILE" ]; then
      SIZE=$(du -h "$VIDEO_FILE" | cut -f1)
      echo "✓ Created: $VIDEO_FILE ($SIZE)"
    else
      echo "✗ Failed to create video for $spec"
    fi
  else
    echo "✗ Output directory not found for $spec"
  fi
done

echo ""
echo "=================================================="
echo "✅ Rendering complete!"
echo ""
echo "Videos location: public/anim/videos/lesson02_*/"
echo ""
echo "To view on website: http://localhost:9006/lesson-02-melody"
