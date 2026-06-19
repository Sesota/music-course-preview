#!/bin/bash
# Fix imports in all lesson02 specs to use anim.* prefix

cd /path/to/music-course/anim/specs

for file in lesson02_*.py; do
  echo "Fixing $file..."
  sed -i 's/^from animation_constants/from anim.animation_constants/g' "$file"
  sed -i 's/^from video_dsl import/from anim.video_dsl import/g' "$file"
  sed -i 's/^from video_dsl\.components/from anim.video_dsl.components/g' "$file"
  
  # Fix PROJECT_ROOT to point to project root (parent.parent.parent instead of parent.parent)
  sed -i 's/Path(__file__).resolve().parent.parent$/Path(__file__).resolve().parent.parent.parent/g' "$file"
done

echo "✓ Fixed all lesson02 spec imports"
