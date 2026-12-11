# Running CV Tailor on Windows

This guide takes you from an empty computer to the app running locally, tested, and pushed to GitHub.
All commands are for **PowerShell** (press Start, type `PowerShell`, open it).

> Lines starting with `#` inside code blocks are comments: you don't type them.

---

## 1. Install the tools (once)

You need Git, Python 3.12, Node.js 22 (LTS) and a code editor. The quickest way is `winget`, which is built into Windows 10 and 11:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Microsoft.VisualStudioCode -e
```

If `winget` is not available, download the installers from git-scm.com, python.org (tick **"Add python.exe to PATH"**), nodejs.org (LTS) and code.visualstudio.com.

**Close PowerShell and open a new one**, then check everything is found:

```powershell
git --version
py --version        # should say Python 3.12.x
node --version      # should say v22.x
npm --version
```

Tell git who you are (once):

```powershell
git config --global user.name "Hamzah Farooq"
git config --global user.email "you@example.com"   # the email on your GitHub account
```

Allow PowerShell to run the Python environment script (once, only for your user):

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

---

## 2. Get the code

### First time only: upload the starter project

1. Clone your (empty) repository:

   ```powershell
   cd $HOME\Documents
   git clone https://github.com/hamzahfarooque1995/CV_Tailor.git
   cd CV_Tailor
   ```

2. Unzip `CV_Tailor_initial.zip` and copy **everything inside its `CV_Tailor` folder** into this folder, including the hidden items `.gitignore`, `.gitattributes`, `.editorconfig`, `.github` and `.vscode`. (In File Explorer: View › Show › Hidden items.) If GitHub created a README already, let the new one replace it.

3. Check what will be saved. There must be **no** `.env` file in the list:

   ```powershell
   git status
   ```

4. Save and upload:

   ```powershell
   git add -A
   git commit -m "chore: initial project skeleton"
   git branch -M main
   git push -u origin main
   ```

5. On GitHub, open the **Actions** tab. After a few minutes both checks ("Backend tests" and "Website build") should show a green tick.

### Recommended: protect `main`

On GitHub: **Settings › Branches › Add branch protection rule** (or **Rules › Rulesets**) for `main`:
require a pull request before merging, and require the status checks "Backend tests" and "Website build" to pass.
Then nothing reaches `main` without passing the tests.

---

## 3. Set up and run the backend (api)

```powershell
cd $HOME\Documents\CV_Tailor\api

# Create a private Python environment for this project (once)
py -3.12 -m venv .venv

# Turn it on (every time you open a new PowerShell for the backend)
.\.venv\Scripts\Activate.ps1
# Your prompt now starts with (.venv)

# Install the packages (once, and again whenever requirements change)
pip install -r requirements-dev.txt

# Create your private settings file (once)
Copy-Item .env.example .env
notepad .env
```

In Notepad, paste your OpenRouter key after `OPENROUTER_API_KEY=` and save.
Get a key at **openrouter.ai › Keys**, and set a monthly credit limit there so costs can never surprise you.

> **Your key stays on your computer.** `api/.env` is listed in `.gitignore`, so git never uploads it.
> Never put the key in the `web` folder or in any file that is committed.

Start the backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

Leave this window open. Check it in your browser:

- http://localhost:8000/health shows `"status": "ok"` and `"llm_configured": true` once the key is set.
- http://localhost:8000/docs lets you try every endpoint.

`--reload` restarts the server automatically when you change a file. Stop it with **Ctrl + C**.

---

## 4. Set up and run the website (web)

Open a **second** PowerShell window:

```powershell
cd $HOME\Documents\CV_Tailor\web

# Install the packages (once, and again whenever package.json changes)
npm install

# Create your local settings file (once)
Copy-Item .env.local.example .env.local

# Start the website
npm run dev
```

Open http://localhost:3000. The badge at the top right should say **AI key set**.
Paste a job ad on **New application** and click **Analyse job**, or try **Rule tester**.

---

## 5. Test before you push

Run these every time before committing. All must pass, exactly like the checks on GitHub.

**Backend** (in the backend window, with `(.venv)` active, inside `api`):

```powershell
ruff format .          # tidies the code style automatically
ruff check .           # finds mistakes; must say "All checks passed!"
pytest -q              # runs the tests; must end with "passed" and no "failed"
```

**Website** (inside `web`):

```powershell
npm run lint           # finds mistakes; must finish with no errors
npm run build          # makes a production build; must finish with "Compiled successfully"
```

Then click through the changed screens in the browser yourself.

---

## 6. Applying a patch from Claude and pushing it

Claude sends changes as `.patch` files. For each one:

```powershell
cd $HOME\Documents\CV_Tailor

# 1. Start from the latest main
git checkout main
git pull

# 2. Make a branch for this change (use the name Claude suggests)
git checkout -b feat/upload-cv

# 3. Check the patch fits, then apply it (adjust the path to where you saved it)
git apply --check $HOME\Downloads\0002-upload-cv.patch
git apply $HOME\Downloads\0002-upload-cv.patch

# 4. See what changed
git status
git diff

# 5. Install anything new (only if requirements or package.json changed), then test (section 5)
#    backend:  pip install -r requirements-dev.txt   then ruff + pytest
#    website:  npm install                           then lint + build

# 6. Commit with the message Claude suggests, and push the branch
git add -A
git commit -m "feat: upload reference CV"
git push -u origin feat/upload-cv
```

Then on GitHub: **Compare & pull request › Create pull request**, wait for the green checks, **Merge**, and delete the branch.
Back on your computer:

```powershell
git checkout main
git pull
```

**If `git apply --check` complains**, don't force it. Tell Claude the exact error and which patches you have applied so far; you'll get a corrected patch.

**If you changed something yourself** after a patch, commit it too and tell Claude, so the next patch is based on your version.

---

## 7. Common problems

| Problem | Fix |
| --- | --- |
| `py` or `python` is not recognised | Reinstall Python with "Add to PATH" ticked, then open a new PowerShell |
| `npm` is not recognised | Open a new PowerShell after installing Node.js |
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once |
| Badge says **Backend offline** | The backend window is not running; start it (section 3) |
| Badge says **AI key missing** | Add the key to `api/.env`, save, then stop (Ctrl + C) and restart the backend |
| `Port 8000 is already in use` | Another backend is still running; close that window, or use `--port 8001` and change `web/.env.local` to match |
| Analyse job shows `OpenRouter error 401` | The key is wrong or expired; create a new one at openrouter.ai |
| Analyse job shows `OpenRouter error 402` | Your OpenRouter account has no credit left |
| `git status` lists `.env` | Stop. Do not commit. Tell Claude; the ignore rules need fixing |
