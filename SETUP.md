# Setup Guide

## Prerequisites

1. **Python 3.10+** installed
2. **Node.js 18+** and npm installed
3. **Ollama** installed and running locally
   - Download from: https://ollama.ai
   - Install and start the service
   - Pull a model: `ollama pull llama3` (or another model like `qwen2.5-coder`)

## Installation Steps

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. CLI Setup

From the project root:

```bash
pip install -e .
```

This installs the CLI command `git-ai`.

### 3. Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

### Ollama Setup

**Option A: Local Ollama** (if running locally)

```bash
ollama serve
```

In another terminal, verify a model is available:

```bash
ollama list
```

**Option B: Remote Ollama Server** (if using a remote server)

No local setup needed! Just configure the URL in your config file or environment variables (see Configuration section below).

### Start the Backend

```bash
cd backend
source venv/bin/activate  # If not already activated
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Start the Frontend

```bash
cd frontend
npm run dev
```

The dashboard will be available at `http://localhost:5173`

## Configuration

### Optional: Create `.git-ai-guard.yml`

In your git repository root, create a `.git-ai-guard.yml` file:

**For local Ollama:**
```yaml
model: llama3
ollama_url: http://localhost:11434
message_style: conventional
ticket_regex: "[A-Z]+-[0-9]+"
temperature: 0.2
```

**For remote Ollama server:**
```yaml
model: llama2:latest
ollama_url: http://86.50.169.115:11434  # Your remote server
message_style: conventional
ticket_regex: "[A-Z]+-[0-9]+"
temperature: 0.2
```

### Environment Variables

You can also set these via environment variables (useful for remote servers):

```bash
export OLLAMA_MODEL=llama2:latest
export OLLAMA_URL=http://86.50.169.115:11434
export MESSAGE_STYLE=conventional
export TEMPERATURE=0.2
```

Available variables:
- `OLLAMA_MODEL`: Model name (default: `llama3`)
- `OLLAMA_URL`: Ollama server URL (default: `http://localhost:11434`)
- `MESSAGE_STYLE`: Commit message style (default: `conventional`)
- `TEMPERATURE`: LLM temperature (default: `0.2`)

## Usage Examples

### Generate Commit Message

```bash
# Stage your changes
git add .

# Generate and commit
git-ai commit
```

### Check Last Commit

```bash
git-ai check-commit
```

### Generate PR Description

```bash
git-ai pr
```

### Check Story Coverage

```bash
git-ai check-story STORY-123 --text "Add password reset feature with email confirmation"
```

## Troubleshooting

### Ollama Connection Error

**For local Ollama:**
- Ensure Ollama is running: `ollama list`
- Check the model is installed: `ollama pull llama3`
- Verify the URL in config matches your Ollama instance

**For remote Ollama:**
- Test connectivity: `curl http://your-server:11434/api/tags`
- Verify the server URL is correct and accessible
- Check firewall/network settings allow connections to port 11434
- Ensure the model exists on the remote server
- Check server logs if requests are failing

### Backend Not Starting

- Check Python version: `python --version` (should be 3.10+)
- Ensure all dependencies are installed: `pip install -r backend/requirements.txt`
- Check if port 8000 is available

### CLI Not Found

- Ensure you installed with `pip install -e .` from project root
- Check your PATH includes the Python scripts directory
- Try: `python -m cli.main` instead of `git-ai`

### Frontend Not Loading

- Ensure backend is running on port 8000
- Check browser console for CORS errors
- Verify Vite proxy configuration in `frontend/vite.config.js`

## Development

### Running Tests

(Add tests as needed)

### Project Structure

```
honest-git/
├── backend/          # FastAPI backend
│   ├── main.py      # API endpoints
│   ├── llm_client.py # Ollama integration
│   ├── prompts.py   # LLM prompts
│   ├── storage.py   # SQLite database
│   └── config.py    # Configuration
├── cli/             # CLI commands
│   └── main.py      # Typer CLI
├── frontend/        # React dashboard
│   └── src/
│       ├── App.jsx
│       └── pages/
└── README.md
```

