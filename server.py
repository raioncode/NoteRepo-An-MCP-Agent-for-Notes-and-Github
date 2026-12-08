import re
from pathlib import Path
from urllib.parse import quote

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("notes-and-github")
NOTES = Path(__file__).resolve().parent / "notes"


@mcp.tool()
def search_notes(query: str) -> str:
    """Search local Markdown notes for a case-insensitive keyword or phrase."""
    query = query.strip().casefold()
    if not query:
        return "Enter a nonempty keyword."
    hits = []
    for file in sorted(NOTES.glob("*.md")):
        if file.is_symlink() or not file.is_file():
            continue
        for line in file.read_text(encoding="utf-8").splitlines():
            if query in line.casefold():
                hits.append(f"{file.name}: {line.strip()}")
                if len(hits) == 15:
                    return "\n".join(hits)
    return "\n".join(hits) or "No matches."


@mcp.tool()
def write_note(filename: str, content: str) -> str:
    """Create a new Markdown note in the local notes folder without overwriting existing notes."""
    stem = filename.strip()
    if stem.endswith(".md"):
        stem = stem[:-3]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", stem):
        return "Use a filename with letters, numbers, hyphens, or underscores only."
    if not content.strip():
        return "Note content cannot be empty."
    if len(content) > 20_000:
        return "Note content is limited to 20,000 characters."

    target = NOTES / f"{stem}.md"
    if target.exists():
        return f"{target.name} already exists; choose a new filename."
    target.write_text(content.rstrip() + "\n", encoding="utf-8")
    return f"Created {target.name}."


@mcp.tool()
def read_github_file(repo: str, path: str = "README.md") -> str:
    """Read up to 6000 characters of a public GitHub text file on the default branch."""
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo):
        return "Expected a repository in owner/name format."
    if any(part in {"", ".", ".."} for part in path.split("/")) or repo.split("/")[1] in {".", ".."}:
        return "Expected a relative file path and valid repository name."
    url = f"https://raw.githubusercontent.com/{repo}/HEAD/{quote(path, safe='/')}"
    try:
        with httpx.stream("GET", url, timeout=15) as response:
            if response.status_code != 200:
                return f"GitHub returned HTTP {response.status_code}."
            chunks = []
            remaining = 6000
            for chunk in response.iter_text():
                chunks.append(chunk[:remaining])
                remaining -= len(chunks[-1])
                if remaining == 0:
                    break
            return "".join(chunks)
    except httpx.RequestError:
        return "Could not reach GitHub."


if __name__ == "__main__":
    mcp.run(transport="stdio")
