# Installing git-ai Command Globally

The `git-ai` command can be made available globally on your system so you can use it from any directory.

## Automatic Installation

Run this command from the project root:

```bash
./install-cli.sh
```

Or manually:

```bash
# Create ~/bin directory if it doesn't exist
mkdir -p ~/bin

# Create symlink to the wrapper script
ln -sf "$(pwd)/git-ai-wrapper.sh" ~/bin/git-ai

# Add ~/bin to PATH (if not already there)
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

## Manual Installation

1. **Create the wrapper script** (already created as `git-ai-wrapper.sh`)

2. **Make it executable:**
   ```bash
   chmod +x git-ai-wrapper.sh
   ```

3. **Create symlink in a directory that's in your PATH:**
   ```bash
   # Option A: Use ~/bin (recommended)
   mkdir -p ~/bin
   ln -sf "$(pwd)/git-ai-wrapper.sh" ~/bin/git-ai
   
   # Option B: Use /usr/local/bin (requires sudo)
   sudo ln -sf "$(pwd)/git-ai-wrapper.sh" /usr/local/bin/git-ai
   ```

4. **Add ~/bin to PATH** (if using ~/bin):
   ```bash
   echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
   source ~/.zshrc
   ```

## Verify Installation

```bash
which git-ai
git-ai --help
```

## Troubleshooting

### Command not found

- Make sure `~/bin` is in your PATH: `echo $PATH | grep bin`
- Reload your shell: `source ~/.zshrc` or open a new terminal
- Check the symlink: `ls -l ~/bin/git-ai`

### Virtual environment not found

- Make sure the backend venv exists: `ls backend/venv/bin/python`
- If not, create it: `cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`

### Permission denied

- Make sure the wrapper is executable: `chmod +x git-ai-wrapper.sh`
- Check symlink permissions: `ls -l ~/bin/git-ai`

