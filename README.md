# Notes and GitHub MCP Server

This project demonstrates the core idea of the **Model Context Protocol (MCP)**: build a tool server once, then use it from different AI clients without changing the server code.

In this project, the same `server.py` works in both MCP Inspector and Claude Desktop.

## What we built

We created a small local MCP server called `notes-and-github`. It exposes three tools:

| Tool | What it does |
| --- | --- |
| `search_notes(query)` | Searches the Markdown files in `notes/` and returns matching lines with their filenames. |
| `write_note(filename, content)` | Creates a new Markdown file in `notes/`, without overwriting an existing note. |
| `read_github_file(repo, path="README.md")` | Reads up to 6,000 characters from a public file in a GitHub repository. |

The `notes/` folder contains eight sample notes about RAG, MCP, SQL, Flask, PCA, recommendations, vector search, and evaluation.

## How it works

```text
MCP Inspector or Claude Desktop
              |
              | starts the same local server
              v
          server.py
          /       \
         v         v
   notes/*.md    Public GitHub files
```

`server.py` uses the stdio transport. It runs locally on the Mac and communicates with the AI application through standard input/output. It is not a public website or cloud deployment.

## Technology used

- Python 3
- `mcp` / FastMCP for the MCP server and client connection
- `httpx` to fetch public GitHub files
- MCP Inspector to test tools manually
- Claude Desktop to prove that another MCP client can use the same server
- Optional: OpenAI Python SDK for `agent.py`, the terminal AI agent

## Setup

From the project folder:

```sh
cd /Users/siddhantk16/mcp-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Testing with MCP Inspector

Start Inspector:

```sh
CLIENT_PORT=6280 MCP_SANDBOX_PORT=6281 MCP_APP_ORIGIN_PORT=6282 mcp dev server.py
```

Open `http://127.0.0.1:6280`, connect to the server, and open the **Tools** tab.

### Test 1: Search local notes

Choose `search_notes` and pass:

```json
{
  "query": "chunk"
}
```

Expected result: the RAG note says to begin with **500-token chunks** and **75-token overlap**.

### Test 2: Read a GitHub README

Choose `read_github_file` and pass:

```json
{
  "repo": "rasbt/LLMs-from-scratch",
  "path": "README.md"
}
```

Expected result: the beginning of the public README is returned.

The two read tools were successfully tested in MCP Inspector.

### Stretch goal: Create a note

Choose `write_note` and pass:

```json
{
  "filename": "mcp-summary",
  "content": "# MCP summary\n\nMCP lets one tool server work with multiple AI clients."
}
```

The server creates `notes/mcp-summary.md`. It accepts only simple filenames, writes only to `notes/`, rejects empty content, and never overwrites an existing note.

## Connecting Claude Desktop

Add this entry to the top-level `mcpServers` object in:

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

```json
{
  "notes-and-github": {
    "command": "/Users/siddhantk16/mcp-agent/.venv/bin/python",
    "args": [
      "/Users/siddhantk16/mcp-agent/server.py"
    ]
  }
}
```

Quit Claude Desktop completely and reopen it. Claude then starts `server.py` automatically whenever it needs one of the tools.

These prompts were successfully tested in Claude Desktop:

```text
What does my note on RAG say about chunk size?
```

```text
Summarise the README of rasbt/LLMs-from-scratch.
```

This proves portability: Inspector and Claude Desktop both used the same `server.py` without code changes.

## Optional: Run the terminal AI agent

`agent.py` is an optional OpenAI-powered client. It discovers the MCP tools, lets a model select a tool, sends the tool result back to the model, and prints the final answer.

Set credentials first:

```sh
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="gpt-4.1-mini"
```

Then run:

```sh
python agent.py "What does my note on RAG say about chunk size?"
```

This uses OpenAI API credits. It is not required for the MCP Inspector or Claude Desktop demonstration.

## Optional: Evaluate the agent

`tasks.jsonl` contains 15 questions with the expected tool for each one. After configuring OpenAI credentials, run:

```sh
python evaluate.py > evaluation.json
```

The report measures whether the agent selected the intended tool and whether expected answer terms appeared. This optional evaluation has not been run because no OpenAI API credentials were configured during development.

## Final result

The project is complete as a local MCP demonstration:

- Three working MCP tools
- Eight local Markdown notes
- Manual tests in MCP Inspector
- Successful use from Claude Desktop
- One shared `server.py` for multiple clients
