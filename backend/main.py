"""
FastAPI backend for git-ai-guard
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

from llm_client import LLMClient
from storage import Storage
from config import get_config

app = FastAPI(title="git-ai-guard API", version="0.1.0")

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients
llm_client = LLMClient()
storage = Storage()


# Request/Response models
class CommitSuggestRequest(BaseModel):
    diff: str
    branch: Optional[str] = None


class CommitSuggestResponse(BaseModel):
    commit_title: str
    commit_body: Optional[str] = None
    pr_title: Optional[str] = None
    pr_body: Optional[str] = None
    changelog_line: Optional[str] = None


class CommitCheckRequest(BaseModel):
    message: str
    diff: str
    commit_sha: Optional[str] = None


class ConsistencyResult(BaseModel):
    consistency_label: str  # consistent, partially_consistent, inconsistent
    reasoning: str
    unsupported_claims: List[str]
    supported_claims: List[str]


class CommitCheckResponse(BaseModel):
    result: ConsistencyResult
    commit_sha: Optional[str] = None
    timestamp: str


class StoryCheckRequest(BaseModel):
    story_id: str
    story_text: str
    commits: List[dict]  # List of {sha, message, diff}


class TaskCoverage(BaseModel):
    task: str
    status: str  # implemented, partially_implemented, not_found
    evidence: str
    confidence: str  # high, medium, low


class StoryCheckResponse(BaseModel):
    story_id: str
    coverage_percentage: float
    tasks: List[TaskCoverage]
    summary: str
    timestamp: str


@app.get("/")
def root():
    """Root endpoint with API info"""
    config = get_config()
    return {
        "message": "git-ai-guard API",
        "version": "0.1.0",
        "ollama_url": config.ollama_url,
        "model": config.model
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint that tests Ollama connection"""
    import requests
    config = get_config()
    
    try:
        # Test Ollama connection
        response = requests.get(f"{config.ollama_url}/api/tags", timeout=5)
        response.raise_for_status()
        models = response.json().get("models", [])
        model_names = [m.get("name", "") for m in models]
        
        return {
            "status": "healthy",
            "ollama_url": config.ollama_url,
            "ollama_accessible": True,
            "configured_model": config.model,
            "available_models": model_names,
            "model_available": config.model in model_names
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "ollama_url": config.ollama_url,
            "ollama_accessible": False,
            "error": str(e)
        }


@app.post("/api/commit/suggest", response_model=CommitSuggestResponse)
def suggest_commit(req: CommitSuggestRequest):
    """Generate commit message and PR description from diff"""
    try:
        result = llm_client.generate_commit_message(req.diff, req.branch)
        return CommitSuggestResponse(**result)
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_detail)


@app.post("/api/commit/check", response_model=CommitCheckResponse)
def check_commit(req: CommitCheckRequest):
    """Check consistency between commit message and code diff"""
    try:
        result = llm_client.analyze_commit_consistency(req.message, req.diff)
        
        # Store analysis
        analysis_id = storage.save_commit_analysis(
            commit_sha=req.commit_sha,
            message=req.message,
            diff=req.diff,
            result=result
        )
        
        return CommitCheckResponse(
            result=ConsistencyResult(**result),
            commit_sha=req.commit_sha,
            timestamp=storage.get_timestamp()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/story/check", response_model=StoryCheckResponse)
def check_story(req: StoryCheckRequest):
    """Check story coverage against commits"""
    try:
        result = llm_client.analyze_story_coverage(
            req.story_text,
            req.commits
        )
        
        # Store analysis
        storage.save_story_analysis(
            story_id=req.story_id,
            story_text=req.story_text,
            commits=req.commits,
            result=result
        )
        
        return StoryCheckResponse(
            story_id=req.story_id,
            coverage_percentage=result["coverage_percentage"],
            tasks=[TaskCoverage(**task) for task in result["tasks"]],
            summary=result["summary"],
            timestamp=storage.get_timestamp()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/commits")
def list_commit_analyses(limit: int = 50):
    """List recent commit analyses"""
    analyses = storage.get_recent_commit_analyses(limit)
    return {"analyses": analyses}


@app.get("/api/analysis/stories")
def list_story_analyses(limit: int = 50):
    """List recent story analyses"""
    analyses = storage.get_recent_story_analyses(limit)
    return {"analyses": analyses}


@app.get("/api/analysis/commits/{commit_sha}")
def get_commit_analysis(commit_sha: str):
    """Get specific commit analysis"""
    analysis = storage.get_commit_analysis(commit_sha)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

