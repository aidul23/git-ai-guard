#!/bin/bash
# Wrapper script for git-ai command
# This allows git-ai to be used globally while using the project's virtual environment

# Get the directory where this script is located (handles symlinks)
if [ -L "${BASH_SOURCE[0]}" ]; then
    # If this script is a symlink, resolve it
    SCRIPT_DIR="$(cd "$(dirname "$(readlink "${BASH_SOURCE[0]}")")" && pwd)"
else
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

# If we're in ~/bin, find the actual project directory
if [ ! -d "$SCRIPT_DIR/backend" ]; then
    # Try to find the project directory
    PROJECT_DIR="/Users/aidul/Documents/projects/honest-git"
    if [ -d "$PROJECT_DIR/backend" ]; then
        SCRIPT_DIR="$PROJECT_DIR"
    else
        echo "Error: Could not find project directory. Please set PROJECT_DIR in this script." >&2
        exit 1
    fi
fi

VENV_PYTHON="$SCRIPT_DIR/backend/venv/bin/python"
CLI_PATH="$SCRIPT_DIR"

# Check if venv exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Error: Virtual environment not found at $VENV_PYTHON" >&2
    echo "Please run: cd $SCRIPT_DIR/backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt" >&2
    exit 1
fi

# Set PYTHONPATH and run the CLI
export PYTHONPATH="$CLI_PATH"
exec "$VENV_PYTHON" -m cli.main "$@"

