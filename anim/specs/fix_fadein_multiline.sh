#!/bin/bash
# More aggressive fix for FadeIn with from_obj/to_obj

for file in lesson02_{melodic_rhythm,complete_piece,evolving,layering,probability}.py; do
    echo "Processing $file..."
    # Create backup
    cp "$file" "$file.bak"
    
    # Use perl for multi-line regex
    perl -i -0777 -pe 's/FadeIn\(\s*from_obj=.*?to_obj=/FadeIn(\n                target=/gs' "$file"
    
    echo "  ✓ Fixed $file"
done

echo "Done!"
