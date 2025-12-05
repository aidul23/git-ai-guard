"""
LLM client for interacting with Ollama via REST API
"""
import requests
import json
import re
from typing import Dict, List, Any, Optional
from config import get_config
from prompts import (
    get_commit_message_prompt,
    get_consistency_check_prompt,
    get_story_coverage_prompt,
)


class LLMClient:
    def __init__(self):
        self.config = get_config()
        self.model = self.config.model
        self.ollama_url = self.config.ollama_url.rstrip('/')  # Remove trailing slash
        self.temperature = self.config.temperature
    
    def _chat(self, prompt: str, system: str = "", json_output: bool = False) -> str:
        """Call Ollama REST API directly"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        try:
            # Use /api/chat endpoint for chat-style interactions
            payload = {
                "model": self.model,
                "messages": messages,
                "options": {"temperature": self.temperature},
                "stream": False
            }
            
            # Add format parameter if JSON output is requested
            if json_output:
                payload["format"] = "json"
            
            response = requests.post(
                f"{self.ollama_url}/api/chat",
                json=payload,
                timeout=300  # 5 minute timeout for long responses
            )
            response.raise_for_status()
            
            result = response.json()
            if "message" in result and "content" in result["message"]:
                return result["message"]["content"]
            else:
                raise Exception(f"Unexpected response format: {result}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ollama API request error: {str(e)}")
        except Exception as e:
            raise Exception(f"Ollama API error: {str(e)}")
    
    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """Parse JSON from LLM response, handling markdown code blocks"""
        # Remove markdown code blocks if present
        text = re.sub(r"```json\n?", "", text)
        text = re.sub(r"```\n?", "", text)
        text = text.strip()
        
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to extract JSON from text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            raise ValueError(f"Could not parse JSON from response: {text[:200]}")
    
    def generate_commit_message(self, diff: str, branch: Optional[str] = None) -> Dict[str, Any]:
        """Generate commit message from diff"""
        prompt = get_commit_message_prompt(diff, branch)
        
        system = """You are an expert at writing clear, concise git commit messages following Conventional Commits format.
Always respond with valid JSON containing: commit_title, commit_body, pr_title, pr_body, and changelog_line.
All fields must be strings (not arrays). If pr_body contains multiple items, join them with newlines."""
        
        response = self._chat(prompt, system=system, json_output=True)
        result = self._parse_json_response(response)
        
        # Normalize fields to strings (handle lists/arrays)
        def to_string(value):
            if value is None:
                return ""
            if isinstance(value, list):
                return "\n".join(str(item) for item in value)
            return str(value)
        
        # Ensure all fields are present and are strings
        return {
            "commit_title": to_string(result.get("commit_title", "")),
            "commit_body": to_string(result.get("commit_body", "")),
            "pr_title": to_string(result.get("pr_title", "")),
            "pr_body": to_string(result.get("pr_body", "")),
            "changelog_line": to_string(result.get("changelog_line", "")),
        }
    
    def analyze_commit_consistency(self, message: str, diff: str) -> Dict[str, Any]:
        """Analyze consistency between commit message and code diff"""
        prompt = get_consistency_check_prompt(message, diff)
        
        system = """You are a strict code reviewer specializing in detecting Message-Code Inconsistency (MCI).

Your expertise:
- Distinguishing actual implementation from placeholders, stubs, or print statements
- Identifying when commit messages over-claim functionality
- Being strict: if a message claims "factorial is implemented", you must see actual factorial calculation logic, not just a print statement
- Verifying that claimed features have real code, not just function signatures or comments

CRITICAL INSTRUCTIONS:
1. The prompt will show you "EXTRACTED ADDED CODE" - this is the actual code that was added
2. Look at this extracted code carefully - it shows what was actually implemented
3. If the extracted code shows `def factorial(n): return 1 if n <= 1 else n * factorial(n-1)`, this IS actual implementation
4. If the extracted code shows `def factorial(): print("I do factorial")`, this is NOT implementation
5. A function that only prints a message does NOT implement that functionality

Example: If message says "factorial code" and extracted code shows `return 1 if n <= 1 else n * factorial(n-1)`, 
this is CONSISTENT because there IS actual factorial calculation logic.

Always respond with valid JSON containing: consistency_label, reasoning, unsupported_claims, and supported_claims."""
        
        response = self._chat(prompt, system=system, json_output=True)
        result = self._parse_json_response(response)
        
        # Normalize consistency label
        label = result.get("consistency_label", "unknown").lower()
        if "consistent" in label and "partial" not in label and "inconsistent" not in label:
            label = "consistent"
        elif "inconsistent" in label:
            label = "inconsistent"
        elif "partial" in label:
            label = "partially_consistent"
        else:
            label = "partially_consistent"  # Default to partial if unclear
        
        return {
            "consistency_label": label,
            "reasoning": result.get("reasoning", ""),
            "unsupported_claims": result.get("unsupported_claims", []),
            "supported_claims": result.get("supported_claims", []),
        }
    
    def analyze_story_coverage(self, story_text: str, commits: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze story coverage against commits"""
        prompt = get_story_coverage_prompt(story_text, commits)
        
        system = """You are an expert at analyzing software requirements and code implementation.
You must assess how well the code changes in commits match the requirements described in the story.
Always respond with valid JSON containing: coverage_percentage, tasks (array of task objects), and summary."""
        
        response = self._chat(prompt, system=system, json_output=True)
        result = self._parse_json_response(response)
        
        # Ensure tasks have required fields
        tasks = result.get("tasks", [])
        for task in tasks:
            if "status" not in task:
                task["status"] = "not_found"
            if "confidence" not in task:
                task["confidence"] = "medium"
        
        return {
            "coverage_percentage": float(result.get("coverage_percentage", 0.0)),
            "tasks": tasks,
            "summary": result.get("summary", ""),
        }

