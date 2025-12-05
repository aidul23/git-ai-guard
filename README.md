# git-ai-guard

An LLM-powered assistant to keep git history honest and meaningful, and to help leads see how much of a story is actually implemented.

## Features

- **Commit & PR Assistant**: Generates Conventional Commit style messages from code diffs
- **Commit-Code Consistency Check**: Flags inconsistencies between commit messages and actual code changes
- **Story Coverage Analysis**: Compares sprint stories with associated commits to assess implementation completeness
- **Web Dashboard**: Visual interface to review analyses and track consistency over time

## Architecture

- **Backend**: FastAPI with Ollama integration (local LLM)
- **CLI**: Python CLI using typer that calls the FastAPI backend
- **Frontend**: React + Vite dashboard
- **Storage**: SQLite for analysis history

## Installation

### Prerequisites

1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama3` (or another model of your choice)
3. Python 3.10+

### Setup

```bash
# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Install CLI globally (optional, but recommended)
cd ..
./install-cli.sh
# Or manually: ln -sf "$(pwd)/git-ai-wrapper.sh" ~/bin/git-ai

# Install frontend dependencies
cd frontend
npm install
```

**Note:** After running `./install-cli.sh`, you may need to run `source ~/.zshrc` or open a new terminal to use `git-ai` command.

## Quick Start

### Option 1: Use the start script (recommended)

```bash
./start.sh
```

This will start both backend and frontend automatically.

### Option 2: Manual start

#### Start the Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

#### Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at `http://localhost:5173`

See [SETUP.md](SETUP.md) for detailed installation instructions.

### CLI Commands

```bash
# Generate commit message from staged changes
git-ai commit

# Check consistency of last commit
git-ai check-commit

# Generate PR description
git-ai pr

# Check story coverage (requires story text)
git-ai check-story STORY-123 --text "Add password reset feature with email confirmation"
```

## Configuration

Create a `.git-ai-guard.yml` file in your repository root:

```yaml
model: llama2:latest
ollama_url: http://localhost:11434  # Or use remote: http://your-server:11434
message_style: conventional
ticket_regex: "[A-Z]+-[0-9]+"
temperature: 0.2
```

### Using a Remote Ollama Server

You can use a remote Ollama server instead of running it locally:

**Option 1: Config file** (`.git-ai-guard.yml`)
```yaml
model: llama2:latest
ollama_url: http://86.50.169.115:11434
```

**Option 2: Environment variable**
```bash
export OLLAMA_URL=http://86.50.169.115:11434
export OLLAMA_MODEL=llama2:latest
```

The client uses the Ollama REST API (`/api/chat` endpoint) and works with any Ollama server accessible over HTTP.

## Ethics & Philosophy

This tool is designed to:
- **Assist engineers** in writing better commit messages
- **Help leads** understand implementation completeness
- **Keep git history accurate** and meaningful

**Important**: This tool is meant for coaching and review, not for punitive monitoring. Results are AI-assisted assessments and must be interpreted with human judgment. Git analytics can be misused if turned into rigid KPIs.

## License

MIT

