# CV Tailor

Paste a job ad, get a CV and cover letter tailored to it: in your own style, ATS-safe, with every change shown next to your original, and nothing invented.

> **Status:** early development (build steps 1 and 2). Working now: job ad analysis (requirements, job type, language check) and the rule tester.

## What's inside

| Folder | What it is |
| --- | --- |
| `api/` | Backend in Python (FastAPI). Talks to the AI through OpenRouter. |
| `web/` | Website in TypeScript (Next.js). |
| `docs/` | How to run it on Windows, how it is built, how patches are applied. |
| `.github/workflows/` | Automatic checks that run on GitHub for every push. |

## Quick start (Windows, PowerShell)

Full step-by-step guide: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

```powershell
# Backend (first window)
cd api
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env      # then add your OpenRouter key to .env
uvicorn app.main:app --reload --port 8000

# Website (second window)
cd web
npm install
Copy-Item .env.local.example .env.local
npm run dev                      # open http://localhost:3000
```

## Tests

```powershell
cd api; ruff check .; pytest -q
cd web; npm run lint; npm run build
```

## Security

API keys live only in `api/.env`, which git ignores. Never commit keys, and never put them in the `web` folder.

More: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
