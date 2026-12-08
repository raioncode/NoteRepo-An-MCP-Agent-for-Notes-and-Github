# NoteRepo - An Agent for Notes and Github

<p align="center">
  <strong>One local MCP server. Three useful tools. Multiple AI clients.</strong>
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/Protocol-MCP-6E56CF" alt="Model Context Protocol"></a>
  <img src="https://img.shields.io/badge/Transport-stdio-2EA44F" alt="stdio transport">
  <img src="https://img.shields.io/badge/Status-Demo%20complete-00A67E" alt="Demo complete">
</p>

This beginner-friendly project shows how to build a local **Model Context Protocol (MCP)** server once and use it from different AI clients - MCP Inspector, Claude Desktop, and an optional Python agent.

## Why this project exists

An AI chat application does not automatically know about your files or have the ability to fetch a GitHub README. MCP gives the AI a safe, structured way to ask a separate local program for those abilities.

This project gives an AI three focused tools:

| Tool | Purpose | Example question |
| --- | --- | --- |
| `search_notes(query)` | Search local Markdown notes. | “What does my RAG note say about chunk size?” |
| `read_github_file(repo, path)` | Read a public file from GitHub. | “Summarise `rasbt/LLMs-from-scratch`.” |
| `write_note(filename, content)` | Create a new Markdown note safely. | “Create a note explaining MCP.” |

## Architecture

```mermaid
flowchart TD
    U[You ask a question] --> C{AI client}
    C -->|MCP tool call| S[server.py<br/>notes-and-github]
    S --> N[notes/*.md]
    S --> G[Public GitHub files]
    S --> W[New Markdown notes]
    N --> S
    G --> S
    W --> S
    S -->|Tool result| C
    C --> A[Helpful final answer]
```

`server.py` uses MCP's **stdio transport**. It runs privately on your Mac; Claude Desktop starts it when required. Nothing is deployed to the public internet.

## What you will learn

- What an MCP server, client, and tool are
- How Python functions become AI-callable tools
- How to test MCP tools before involving an AI model
- How one server can work in both MCP Inspector and Claude Desktop
- How to limit a writing tool so it cannot overwrite notes or write outside its folder

## Project structure

```text
.
├── server.py                         # MCP server and three tools
├── agent.py                          # Optional OpenAI-powered MCP client
├── notes/                            # Local Markdown knowledge base
├── tasks.jsonl                       # Optional evaluation questions
├── evaluate.py                       # Optional agent evaluation script
├── README.md                         # This guide
├── output/pdf/                       # Detailed beginner PDF guide
└── requirements.txt                  # Python dependencies
```

## Quick start

### 1. Set up Python

```sh
git clone https://github.com/raioncode/NoteRepo-An-MCP-Agent-for-Notes-and-Github.git
cd NoteRepo-An-MCP-Agent-for-Notes-and-Github

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Open MCP Inspector

```sh
CLIENT_PORT=6280 MCP_SANDBOX_PORT=6281 MCP_APP_ORIGIN_PORT=6282 mcp dev server.py
```

Then open [http://127.0.0.1:6280](http://127.0.0.1:6280), connect to the server, and open the **Tools** tab.

> Inspector is the testing workbench. You only need it to verify tools manually; Claude Desktop launches the server itself later.

## Try the tools in Inspector

### Search your notes

Choose `search_notes` and enter:

```json
{
  "query": "chunk"
}
```

Expected result: the RAG note recommends starting with **500-token chunks** and **75-token overlap**.

### Read a GitHub README

Choose `read_github_file` and enter:

```json
{
  "repo": "rasbt/LLMs-from-scratch",
  "path": "README.md"
}
```

Expected result: the tool returns the beginning of that public README.

### Create a safe local note

Choose `write_note` and enter:

```json
{
  "filename": "mcp-summary",
  "content": "# MCP summary\n\nMCP lets one tool server work with multiple AI clients."
}
```

This creates `notes/mcp-summary.md`.

<details>
<summary><strong>Why is writing safe?</strong></summary>

`write_note` accepts only simple filenames, writes only inside `notes/`, rejects empty content, limits content to 20,000 characters, and refuses to overwrite an existing note.

</details>

## Connect Claude Desktop

Add the following entry inside the top-level `mcpServers` object in Claude Desktop's configuration file:

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

```json
{
  "notes-and-github": {
    "command": "/absolute/path/to/your/project/.venv/bin/python",
    "args": [
      "/absolute/path/to/your/project/server.py"
    ]
  }
}
```

Replace both paths with your actual project path. Fully quit and reopen Claude Desktop after saving the file.

Then try these prompts:

```text
What does my note on RAG say about chunk size?
```

```text
Summarise the README of rasbt/LLMs-from-scratch.
```

```text
Create a note named mcp-summary explaining MCP in two sentences.
```

The same `server.py` handles every request. That is the main MCP proof: **one server, multiple clients, zero tool-code changes.**

## Optional: Python agent

`agent.py` is another MCP client. It starts the same server, discovers its tools, lets an OpenAI model choose a tool, and prints the final answer.

```sh
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="gpt-4.1-mini"

python agent.py "What does my note on RAG say about chunk size?"
```

This optional path uses OpenAI API credits. It is not needed to use MCP Inspector or Claude Desktop.

## Optional: evaluation

The project includes 15 tool-selection tasks. After configuring OpenAI credentials, run:

```sh
python evaluate.py > evaluation.json
```

The report checks whether the agent selected the intended tool and whether expected answer terms appeared.

## Documentation

- [Beginner-friendly MCP project PDF](output/pdf/mcp_project_beginner_guide.pdf)
- [Example Claude Desktop configuration](claude_desktop_config.example.json)

## Project status

| Milestone | Status |
| --- | --- |
| Build MCP server | Complete |
| Add local notes | Complete |
| Test read tools in MCP Inspector | Complete |
| Test the same server in Claude Desktop | Complete |
| Add safe `write_note` stretch goal | Complete |
| Run optional OpenAI evaluation | Requires API credentials |

---

Built as a hands-on introduction to MCP: a small, local, reusable tool server for AI applications.
