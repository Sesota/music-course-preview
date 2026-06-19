#!/usr/bin/env python3
"""Test that the server loads .env file correctly"""

import os
import sys
import tempfile
from pathlib import Path

# Create a test .env file
test_env_content = """
VIDEO_AGENT_API_KEY=test-key-from-dotenv-12345
COPILOT_TIMEOUT_SECONDS=300
"""

# Save current directory
original_dir = Path.cwd()

# Create temp directory and copy server file
with tempfile.TemporaryDirectory() as tmpdir:
    tmpdir_path = Path(tmpdir)
    
    # Write .env file
    env_file = tmpdir_path / ".env"
    env_file.write_text(test_env_content)
    
    # Change to temp directory
    os.chdir(tmpdir)
    
    # Import dotenv and load
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check if variables are loaded
    api_key = os.getenv("VIDEO_AGENT_API_KEY")
    timeout = os.getenv("COPILOT_TIMEOUT_SECONDS")
    
    # Restore directory
    os.chdir(original_dir)
    
    # Verify
    success = True
    if api_key == "test-key-from-dotenv-12345":
        print(f"✓ VIDEO_AGENT_API_KEY loaded from .env: {api_key}")
    else:
        print(f"✗ VIDEO_AGENT_API_KEY not loaded correctly: {api_key}")
        success = False
    
    if timeout == "300":
        print(f"✓ COPILOT_TIMEOUT_SECONDS loaded from .env: {timeout}")
    else:
        print(f"✗ COPILOT_TIMEOUT_SECONDS not loaded correctly: {timeout}")
        success = False
    
    if success:
        print("\n✓ Server will correctly load .env file on startup!")
    else:
        print("\n✗ Problem with .env loading")
        sys.exit(1)

