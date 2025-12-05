"""
CLI for git-ai-guard
"""
import subprocess
import sys
import typer
import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Confirm, Prompt
from typing import Optional

app = typer.Typer(help="git-ai-guard: LLM-powered git assistant")
console = Console()

API_BASE = "http://localhost:8000/api"


def get_staged_diff() -> str:
    """Get staged diff from git"""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError:
        console.print("[red]Error: Not a git repository or no staged changes[/red]")
        sys.exit(1)


def get_branch_name() -> Optional[str]:
    """Get current branch name"""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return None


def get_last_commit_message() -> str:
    """Get last commit message"""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--pretty=%B"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        console.print("[red]Error: Could not get commit message[/red]")
        sys.exit(1)


def get_last_commit_diff() -> str:
    """Get diff for last commit"""
    try:
        result = subprocess.run(
            ["git", "show", "--patch", "HEAD"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError:
        console.print("[red]Error: Could not get commit diff[/red]")
        sys.exit(1)


def get_last_commit_sha() -> Optional[str]:
    """Get last commit SHA"""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return None


@app.command()
def commit():
    """Generate commit message from staged changes"""
    console.print("[cyan]Analyzing staged changes...[/cyan]")
    
    diff = get_staged_diff()
    if not diff:
        console.print("[yellow]No staged changes found[/yellow]")
        return
    
    branch = get_branch_name()
    
    try:
        response = requests.post(
            f"{API_BASE}/commit/suggest",
            json={"diff": diff, "branch": branch},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error calling API: {e}[/red]")
        console.print("[yellow]Make sure the backend is running: cd backend && uvicorn main:app --reload[/yellow]")
        sys.exit(1)
    
    # Display suggestion
    console.print("\n[bold]Suggested Commit Message:[/bold]")
    console.print(Panel(f"[bold]{data['commit_title']}[/bold]\n\n{data.get('commit_body', '')}", 
                       title="Commit", border_style="green"))
    
    if data.get('pr_title'):
        console.print("\n[bold]Suggested PR:[/bold]")
        console.print(Panel(f"[bold]{data['pr_title']}[/bold]\n\n{data.get('pr_body', '')}", 
                           title="PR", border_style="blue"))
    
    # Ask for confirmation
    if Confirm.ask("\n[cyan]Commit with this message?[/cyan]"):
        # Allow editing
        edited_title = Prompt.ask("Commit title", default=data['commit_title'])
        edited_body = data.get('commit_body', '')
        if edited_body:
            edited_body = Prompt.ask("Commit body (optional)", default=edited_body)
        
        try:
            # Use multiple -m flags for title and body to handle multi-line messages correctly
            if edited_body and edited_body.strip():
                # Use two -m flags: one for title, one for body
                subprocess.run(
                    ["git", "commit", "-m", edited_title, "-m", edited_body],
                    check=True
                )
            else:
                # Single line message, use one -m flag
                subprocess.run(
                    ["git", "commit", "-m", edited_title],
                    check=True
                )
            console.print("[green]✓ Committed successfully[/green]")
        except subprocess.CalledProcessError as e:
            console.print(f"[red]Error: Commit failed - {e}[/red]")
            sys.exit(1)
    else:
        console.print("[yellow]Commit cancelled[/yellow]")


@app.command()
def pr():
    """Generate PR description from current branch"""
    console.print("[cyan]Generating PR description...[/cyan]")
    
    branch = get_branch_name()
    if not branch:
        console.print("[red]Error: Could not determine branch[/red]")
        sys.exit(1)
    
    try:
        # Get diff between current branch and main/master
        result = subprocess.run(
            ["git", "diff", "main...HEAD"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            # Try master instead of main
            result = subprocess.run(
                ["git", "diff", "master...HEAD"],
                capture_output=True,
                text=True
            )
        
        diff = result.stdout
        if not diff:
            console.print("[yellow]No differences found between branch and main/master[/yellow]")
            return
    except Exception as e:
        console.print(f"[red]Error getting diff: {e}[/red]")
        sys.exit(1)
    
    try:
        response = requests.post(
            f"{API_BASE}/commit/suggest",
            json={"diff": diff, "branch": branch},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error calling API: {e}[/red]")
        sys.exit(1)
    
    console.print("\n[bold]PR Title:[/bold]")
    console.print(Panel(data.get('pr_title', data['commit_title']), border_style="blue"))
    
    console.print("\n[bold]PR Description:[/bold]")
    console.print(Panel(data.get('pr_body', data.get('commit_body', '')), border_style="blue"))


@app.command()
def check_commit(
    sha: Optional[str] = typer.Argument(None, help="Commit SHA to check (default: last commit)"),
    debug: bool = typer.Option(False, "--debug", help="Show the diff being analyzed")
):
    """Check consistency between commit message and code changes"""
    console.print("[cyan]Analyzing commit consistency...[/cyan]")
    
    if sha:
        try:
            message = subprocess.check_output(
                ["git", "log", "-1", "--pretty=%B", sha],
                text=True
            ).strip()
            diff = subprocess.check_output(
                ["git", "show", "--patch", sha],
                text=True
            )
            commit_sha = sha
        except subprocess.CalledProcessError:
            console.print(f"[red]Error: Could not find commit {sha}[/red]")
            sys.exit(1)
    else:
        message = get_last_commit_message()
        diff = get_last_commit_diff()
        commit_sha = get_last_commit_sha()
    
    # Debug: show what's being analyzed
    if debug:
        console.print("\n[bold yellow]DEBUG: Commit Message:[/bold yellow]")
        console.print(Panel(message, border_style="yellow"))
        console.print("\n[bold yellow]DEBUG: Code Diff (first 2000 chars):[/bold yellow]")
        console.print(Panel(diff[:2000] + ("..." if len(diff) > 2000 else ""), border_style="yellow"))
        console.print("")
    
    try:
        response = requests.post(
            f"{API_BASE}/commit/check",
            json={"message": message, "diff": diff, "commit_sha": commit_sha},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error calling API: {e}[/red]")
        sys.exit(1)
    
    result = data['result']
    label = result['consistency_label']
    
    # Color code the label
    if label == "consistent":
        color = "green"
        icon = "✓"
    elif label == "partially_consistent":
        color = "yellow"
        icon = "⚠"
    else:
        color = "red"
        icon = "✗"
    
    console.print(f"\n[{color}]{icon} Consistency: {label.replace('_', ' ').title()}[/{color}]")
    console.print(f"\n[bold]Reasoning:[/bold]")
    console.print(Panel(result['reasoning'], border_style=color))
    
    if result.get('unsupported_claims'):
        console.print("\n[red]Unsupported Claims:[/red]")
        for claim in result['unsupported_claims']:
            console.print(f"  • {claim}")
    
    if result.get('supported_claims'):
        console.print("\n[green]Supported Claims:[/green]")
        for claim in result['supported_claims']:
            console.print(f"  • {claim}")


@app.command()
def check_story(
    story_id: str = typer.Argument(..., help="Story ID (e.g., STORY-123)"),
    story_text: Optional[str] = typer.Option(None, "--text", help="Story text (if not using Jira)"),
):
    """Check story coverage against commits"""
    console.print(f"[cyan]Analyzing story coverage for {story_id}...[/cyan]")
    
    # For now, require story text as input (Jira integration can be added later)
    if not story_text:
        console.print("[yellow]Please provide story text with --text option[/yellow]")
        console.print("[yellow]Example: git-ai check-story STORY-123 --text 'Add password reset feature...'[/yellow]")
        sys.exit(1)
    
    # Find commits related to this story
    try:
        # Search for story ID in commit messages
        result = subprocess.run(
            ["git", "log", "--all", "--grep", story_id, "--pretty=format:%H|%s"],
            capture_output=True,
            text=True
        )
        
        commits = []
        for line in result.stdout.strip().split('\n'):
            if not line:
                continue
            parts = line.split('|', 1)
            if len(parts) == 2:
                sha, message = parts
                # Get diff for this commit
                diff_result = subprocess.run(
                    ["git", "show", "--patch", sha],
                    capture_output=True,
                    text=True
                )
                commits.append({
                    "sha": sha,
                    "message": message,
                    "diff": diff_result.stdout[:5000]  # Limit diff size
                })
        
        if not commits:
            console.print(f"[yellow]No commits found mentioning {story_id}[/yellow]")
            console.print("[yellow]Searching all recent commits...[/yellow]")
            # Fallback: use last 5 commits
            result = subprocess.run(
                ["git", "log", "-5", "--pretty=format:%H|%s"],
                capture_output=True,
                text=True
            )
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                parts = line.split('|', 1)
                if len(parts) == 2:
                    sha, message = parts
                    diff_result = subprocess.run(
                        ["git", "show", "--patch", sha],
                        capture_output=True,
                        text=True
                    )
                    commits.append({
                        "sha": sha,
                        "message": message,
                        "diff": diff_result.stdout[:5000]
                    })
    except Exception as e:
        console.print(f"[red]Error finding commits: {e}[/red]")
        sys.exit(1)
    
    if not commits:
        console.print("[red]No commits found[/red]")
        sys.exit(1)
    
    console.print(f"[cyan]Found {len(commits)} related commit(s)[/cyan]")
    
    try:
        response = requests.post(
            f"{API_BASE}/story/check",
            json={
                "story_id": story_id,
                "story_text": story_text,
                "commits": commits
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error calling API: {e}[/red]")
        sys.exit(1)
    
    # Display results
    console.print(f"\n[bold]Story Coverage: {data['coverage_percentage']:.1f}%[/bold]")
    console.print(f"\n[bold]Summary:[/bold]")
    console.print(Panel(data['summary'], border_style="blue"))
    
    # Create table for tasks
    table = Table(title="Task Coverage")
    table.add_column("Task", style="cyan")
    table.add_column("Status", style="magenta")
    table.add_column("Evidence", style="green")
    
    for task in data['tasks']:
        status = task['status'].replace('_', ' ').title()
        table.add_row(
            task['task'],
            status,
            task.get('evidence', 'N/A')
        )
    
    console.print("\n")
    console.print(table)


if __name__ == "__main__":
    app()

