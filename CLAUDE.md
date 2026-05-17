# GoBranded Daily Claimer

Playwright bot that logs into GoBranded, claims the daily poll reward, and prints the current points balance.

## Stack

- Python 3 + Playwright (sync API)
- `python-dotenv` for credential loading
- `.venv/` virtual environment (already created)

## Project structure

```
Survey filler/
├── daily_claimer.py       # Entry point — all bot logic lives here
├── requirements.txt       # pip dependencies
├── .env                   # Real credentials (gitignored, never commit)
├── .env.example           # Template showing required keys
├── .vscode/
│   ├── launch.json        # F5 runs daily_claimer.py with .env loaded
│   └── settings.json      # Points VSCode at .venv/bin/python
└── CLAUDE.md
```

## Credentials

Loaded from `.env` via `python-dotenv`. Required keys:

```
GOBRANDED_EMAIL=your_email@example.com
GOBRANDED_PASSWORD=your_password
```

Copy `.env.example` → `.env` and fill in real values. The `.env` file is gitignored.

## Setup (one-time)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## Running

- **VSCode**: Press **F5** — uses `.vscode/launch.json`
- **Terminal**: `source .venv/bin/activate && python daily_claimer.py`

## What the bot does

1. Navigates to `https://surveys.gobranded.com/users/login/`
2. Logs in with credentials from `.env`
3. Dismisses any popups
4. Finds `#PollDashboardForm`, selects the first radio option (`input.check-input`), submits via `input.submit-poll`
5. Navigates to `/members` and scrapes the points balance
6. Waits for Enter key, then closes the browser

Browser runs **headed** (`headless=False`) with `slow_mo=80ms` so interactions are visible.

## Key selectors

| Element | Selector |
|---|---|
| Poll form | `#PollDashboardForm` |
| Poll options | `input.check-input` |
| Submit button | `input.submit-poll` |
| Already-claimed indicator | `.response-msg` |
| Points balance | `.my-points-value`, `.points-balance-value`, `a[href*='my-points'] .badge` |

## Origin

Originally written in Java (Playwright for Java / Maven). Ported to Python. The Java source no longer exists in this repo.
