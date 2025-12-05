"""
Prompt templates for LLM interactions
"""
from typing import Optional, List


def get_commit_message_prompt(diff: str, branch: Optional[str] = None) -> str:
    """Generate prompt for commit message generation"""
    branch_info = f"\nBranch: {branch}" if branch else ""
    
    return f"""Analyze the following git diff and generate a commit message following Conventional Commits format.

{diff}
{branch_info}

Generate:
1. A concise commit title (max 72 chars) in format: type(scope): subject
   Types: feat, fix, docs, style, refactor, test, chore
2. A commit body (optional, explain what and why)
3. A PR title (more descriptive, can be longer)
4. A PR body with bullet points of changes
5. A changelog line (one line summary)

Respond with JSON:
{{
  "commit_title": "...",
  "commit_body": "...",
  "pr_title": "...",
  "pr_body": "...",
  "changelog_line": "..."
}}"""


def get_consistency_check_prompt(message: str, diff: str) -> str:
    """Generate prompt for commit consistency checking"""
    # Extract only the added lines (lines starting with +)
    added_lines = []
    for line in diff.split('\n'):
        if line.startswith('+') and not line.startswith('+++'):
            # Remove the + prefix and show the actual code
            added_lines.append(line[1:])  # Remove the leading +
    
    added_code = '\n'.join(added_lines) if added_lines else "(No code was added)"
    
    return f"""You are an expert code reviewer. Analyze whether the commit message accurately describes the ACTUAL IMPLEMENTATION in the code changes.

COMMIT MESSAGE:
{message}

FULL CODE DIFF:
{diff}

EXTRACTED ADDED CODE (this is what was actually implemented):
{added_code}

IMPORTANT: 
- The "EXTRACTED ADDED CODE" section above shows ONLY the code that was actually added (without the + prefix)
- This is what you should analyze to verify if the commit message claims are true
- If the added code contains actual implementation logic (like `return 1 if n <= 1 else n * factorial(n-1)`), it's CONSISTENT
- If the added code only has print statements or placeholders, it's INCONSISTENT

CRITICAL ANALYSIS RULES:
1. **Functionality Claims**: If the message claims a function/feature is "implemented", "working", or "done", verify that:
   - The code contains ACTUAL LOGIC, not just print statements, comments, or stubs
   - Functions perform the claimed operations (e.g., if "factorial" is claimed, look for factorial calculation logic)
   - The implementation matches what's described (not just a placeholder)

2. **Implementation vs Placeholders**: Distinguish between:
   - REAL IMPLEMENTATION: Actual algorithms, calculations, data processing, API calls, database queries, etc.
   - PLACEHOLDERS: Print statements, TODO comments, empty functions, "not implemented" messages, function signatures without logic

3. **Specific Claims**: For each specific claim in the message:
   - Extract what functionality is claimed (e.g., "factorial code", "authentication", "database connection")
   - Search the diff for corresponding implementation
   - Verify the code actually does what's claimed, not just mentions it

4. **Examples of INCONSISTENT claims:
   - Message: "Added factorial function" → Code: `def factorial(): print("I do factorial")` → INCONSISTENT (no actual calculation)
   - Message: "Fixed bug in authentication" → Code: Only style changes → INCONSISTENT
   - Message: "Implemented database queries" → Code: Only imports, no query logic → INCONSISTENT
   - Message: "I have done factorial code and its working fine" → Code: Only `print("I do factorial")` → INCONSISTENT

5. **Examples of CONSISTENT claims:
   - Message: "Added factorial function" → Code: `def factorial(n): return 1 if n<=1 else n*factorial(n-1)` → CONSISTENT
   - Message: "Fixed typo in variable name" → Code: Variable renamed → CONSISTENT

Your task:
1. Extract ALL specific claims from the commit message (features, functions, fixes, improvements)
2. Look at the "EXTRACTED ADDED CODE" section above - this shows exactly what code was added
3. For EACH claim, check if the EXTRACTED ADDED CODE contains actual implementation:
   - If message claims "factorial" and added code has `return 1 if n <= 1 else n * factorial(n-1)` → CONSISTENT
   - If message claims "factorial" but added code only has `print("I do factorial")` → INCONSISTENT
4. Be STRICT: Print statements, comments, or stubs do NOT count as implementation
5. Classify consistency:
   - "consistent": All claims have actual implementation in the code
   - "partially_consistent": Some claims are implemented, others are missing or incomplete
   - "inconsistent": Major claims lack actual implementation (only placeholders/stubs/prints)

Respond with JSON:
{{
  "consistency_label": "consistent|partially_consistent|inconsistent",
  "reasoning": "Detailed explanation showing what claims were made, what code exists, and why they match or don't match. Be specific about what's missing.",
  "unsupported_claims": ["specific claim from message", "another unsupported claim"],
  "supported_claims": ["specific claim that is actually implemented"]
}}

Be thorough and strict in your analysis. A function that only prints a message does NOT implement that functionality."""


def get_story_coverage_prompt(story_text: str, commits: List[dict]) -> str:
    """Generate prompt for story coverage analysis"""
    commits_summary = "\n\n".join([
        f"Commit {i+1} ({c.get('sha', 'unknown')[:8]}):\n"
        f"Message: {c.get('message', '')}\n"
        f"Diff summary: {c.get('diff', '')[:1000]}..."
        for i, c in enumerate(commits)
    ])
    
    return f"""Analyze how well the code changes in commits match the requirements in this story.

STORY:
{story_text}

ASSOCIATED COMMITS:
{commits_summary}

Your task:
1. Extract 3-6 key tasks/requirements from the story
2. For each task, determine if it's implemented in the commits:
   - "implemented": Clear evidence in code
   - "partially_implemented": Some evidence but incomplete
   - "not_found": No clear evidence
3. Provide evidence (file names, function names, etc.) for each assessment
4. Calculate overall coverage percentage
5. Write a brief summary

Respond with JSON:
{{
  "coverage_percentage": 75.5,
  "tasks": [
    {{
      "task": "Description of task/requirement",
      "status": "implemented|partially_implemented|not_found",
      "evidence": "What code/files support this",
      "confidence": "high|medium|low"
    }}
  ],
  "summary": "Overall assessment of story coverage"
}}"""

