# How CV Tailor is built

```
Browser ──> web (Next.js, port 3000) ──> api (FastAPI, port 8000) ──> OpenRouter (AI)
                                              │
                                              └──> later: Supabase (database, login, files)
                                                          LaTeX (PDFs)
```

- **web** shows the screens. It never holds secret keys.
- **api** does the work and is the only part that talks to the AI. All AI answers are structured JSON and are checked by code before use.
- **OpenRouter** gives access to many AI models with one key. The model for each step is a setting in `api/.env`.

## Build order

Follows section 6 of the Beginner's Build Guide.

| Step | What | Status |
| --- | --- | --- |
| 1 | Repository, folders, automatic checks | Done in this skeleton |
| 2 | Website and backend talking to each other | Done: job analysis + rule tester |
| 3 | Supabase: login, tables, file storage | Next |
| 4 | Upload reference documents, Master Profile | |
| 5 | Job analysis with tracks and job types | Started (analysis + language check) |
| 6 | Tailoring pipeline | |
| 7 | LaTeX, page fit, ATS check | Started (LaTeX escaping) |
| 8 | Diff and Review screen | |
| 9 | Settings, rule book, checklist | Started (rule checks) |
| 10 | Job Finder, Gap Coach, polish | |

## Design documents

- Technical specification: https://claude.ai/artifact/6RetAqsAAozHuos4aRXvWn
- Interface design: https://claude.ai/artifact/TUJXP8ciwmvJNJrzEHscRr
- Beginner's build guide: https://claude.ai/artifact/Q2JxAR3XqjBnmJekCgRpUE
- User manual: https://claude.ai/artifact/N53TZVMhsbVHeBQV6MSrDU
