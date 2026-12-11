# CV Tailor backend

The FastAPI server that does the work: job analysis, rule checks, and later CV generation.
See [../docs/DEVELOPMENT.md](../docs/DEVELOPMENT.md) to run it.

- `app/main.py` – starts the server and lists the routes
- `app/routers/` – the API endpoints (one file per area)
- `app/services/` – the real logic (job analysis, rule checks, LaTeX)
- `app/llm/openrouter.py` – the only place that talks to the AI
- `tests/` – automatic tests; they never call the real AI

When the server runs, open http://localhost:8000/docs to try every endpoint in the browser.
