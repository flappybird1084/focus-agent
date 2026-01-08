# Focus Agent

Focus Agent is a Flask-based personal study assistant that wraps a LangChain agent around a set of productivity tools. It provides a polished web UI for chatting with the agent, editing a plaintext to-do list, and surfacing data from Schoology and Google Calendar so upcoming work stays in view. A small CLI helper (`main.py`) demonstrates how to script the same Schoology tooling to pull assignments due in the next two weeks.

## Key Features

- Chat experience powered by OpenAI or Groq models via LangChain, with curated Schoology, Google Calendar, and utility tools.
- Responsive web UI (`/` for chat, `/todo-list` for a simple markdown-style planner) served by Flask + Jinja templates.
- Schoology helper layer (`tool/schoolopy_helper.py` and `tool/curated_tools.py`) exposing user info, sections, assignments, grades, and more.
- Google Calendar read-only integrations (next 24 h, today, next week, and custom search) powered by OAuth credentials + `google-api-python-client`.
- Plaintext task list stored in `data/todolist.txt`, editable either from the UI or directly on disk.
- CLI workflow (`main.py`) that prints assignments due in the next 14 days so you can audit them from the terminal.

## Project Layout

```
├── app.py                  # Flask app + LangChain agent wiring
├── main.py                 # CLI helper to list upcoming assignments
├── templates/              # Chat and todo-list HTML templates
├── tool/                   # LangChain tool factories (Schoology, Calendar, helpers)
├── data/todolist.txt       # Plaintext to-do list used by the app and tools
├── test/                   # Utility scripts/tests for the Schoology tooling
├── pyproject.toml          # Project metadata & dependencies
└── uv.lock                 # Locked dependency graph (useful when syncing with uv)
```

## Requirements

- Python 3.10+
- `pip` or [`uv`](https://github.com/astral-sh/uv) for dependency management
- Access to either an OpenAI API key or a Groq API key
- Schoology API key + secret (via [schoolopy](https://github.com/ErikBoesen/schoolopy))
- Google Cloud project with the Calendar API enabled and OAuth client credentials to create a `token.pickle`

## Setup

```bash
git clone <repo-url>
cd focus-agent
python -m venv .venv && source .venv/bin/activate
pip install -e .
# or, with uv
uv sync
```

## Configuration

The app loads settings from `.env`. Create one in the project root (for example with `touch .env`) and add at least:

```bash
# Choose one of the following provider keys:
OPENAI_API_KEY=sk-...
# or
GROQ_API_KEY=gsk-...
SCHOOLOGY_KEY=your_schoology_key
SCHOOLOGY_SECRET=your_schoology_secret
GOOGLE_CALENDAR_TOKEN_FILE=token.pickle  # defaults to token.pickle in repo root
```

Additional notes:

1. **LLM choice** – `app.py` currently hardcodes `LLM_PROVIDER = "openai"` (`model="gpt-5.1"`). Switch that constant to `"groq"` if you prefer Groq (`model="openai/gpt-oss-120b"`) and ensure the corresponding API key is present.
2. **Schoology access** – Create an app in Schoology, capture the key + secret, and ensure the associated account can access the sections you want to expose.
3. **Google Calendar** – Download the OAuth `credentials.json` for a Desktop application from the Google Cloud Console. Run any script that imports `tool.google_calendar_tools.authenticate_google_calendar()` (e.g., start the Flask app and trigger a calendar tool) to go through the OAuth consent flow once. The resulting `token.pickle` must live where `GOOGLE_CALENDAR_TOKEN_FILE` points so subsequent tool calls can read it.
4. **Todo list seed** – `data/todolist.txt` is committed for convenience. Feel free to overwrite it with your own content; the edit/view tools will keep it in sync.

## Running the Web App

```bash
python app.py
# App listens on http://0.0.0.0:8080 by default
```

- Visit `http://localhost:8080/` for the chat UI.
- Visit `http://localhost:8080/todo-list` to read/write the plaintext to-do list.
- The `/chat` endpoint expects JSON payloads shaped like `{ "message": "...", "history": [...] }` if you want to integrate with other clients.

## CLI Helper

The `main.py` script runs a focused workflow that fetches assignments due over the next 14 days via the Schoology tools:

```bash
python main.py
```

It prints a summary grouped by section, including due dates, max points, and assignment IDs. Make sure the Schoology credentials in `.env` are valid before running it.

## Testing / Diagnostics

This repository includes lightweight diagnostic scripts under `test/` to exercise the Schoology tool wrappers. They are intentionally verbose (they print PASS/FAIL and any returned payloads).

```bash
python test/test.py                 # Runs the bulk getter-tool sweep
python test/test_error_handling.py  # Verifies graceful error messages
python test/test_schoolopy.py       # Imports helper tools individually
```

Because these scripts talk to live Schoology/Calendar APIs, they require valid credentials and typically will fail fast (by design) when secrets are missing.

## Development Tips

- Most modules assume environment variables are loaded at import time; restart the Flask app or your REPL after editing `.env`.
- The Google Calendar tools short-circuit when no token is available, so keep an eye on console logs if events are missing.
- If you add new LangChain tools, register them in `tool/curated_tools.py` (or a new helper) and stitch them into the `tools` list in `app.py`.

Happy building!
