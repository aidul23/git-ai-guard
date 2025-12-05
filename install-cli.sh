#!/bin/bash
# Installation script for git-ai command

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WRAPPER_SCRIPT="$SCRIPT_DIR/git-ai-wrapper.sh"
BIN_DIR="$HOME/bin"
SYMLINK="$BIN_DIR/git-ai"

echo "Installing git-ai command globally..."
echo ""

# Check if wrapper script exists
if [ ! -f "$WRAPPER_SCRIPT" ]; then
    echo "Error: Wrapper script not found at $WRAPPER_SCRIPT" >&2
    exit 1
fi

# Make wrapper executable
chmod +x "$WRAPPER_SCRIPT"
echo "✓ Made wrapper script executable"

# Create ~/bin directory if it doesn't exist
mkdir -p "$BIN_DIR"
echo "✓ Created/verified ~/bin directory"

# Create symlink
if [ -L "$SYMLINK" ] || [ -f "$SYMLINK" ]; then
    echo "⚠ Symlink already exists, overwriting..."
    rm -f "$SYMLINK"
fi
ln -sf "$WRAPPER_SCRIPT" "$SYMLINK"
echo "✓ Created symlink: $SYMLINK -> $WRAPPER_SCRIPT"

# Add ~/bin to PATH if not already there
if echo "$PATH" | grep -q "$HOME/bin"; then
    echo "✓ ~/bin is already in PATH"
else
    if [ -f "$HOME/.zshrc" ]; then
        if grep -q 'export PATH="$HOME/bin:$PATH"' "$HOME/.zshrc"; then
            echo "✓ PATH already configured in ~/.zshrc"
        else
            echo 'export PATH="$HOME/bin:$PATH"' >> "$HOME/.zshrc"
            echo "✓ Added ~/bin to PATH in ~/.zshrc"
            echo ""
            echo "⚠ Please run: source ~/.zshrc"
            echo "   Or open a new terminal window"
        fi
    else
        echo "⚠ ~/.zshrc not found, please manually add ~/bin to your PATH"
    fi
fi

echo ""
echo "Installation complete!"
echo ""
echo "To use git-ai:"
echo "  1. Run: source ~/.zshrc  (or open a new terminal)"
echo "  2. Test: git-ai --help"
echo ""

