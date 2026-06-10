# Password Strength Checker

A professional, security-focused password analysis tool built in Python. Combines
**zxcvbn** scoring, entropy estimation, breach detection, and a Rich-powered CLI
into a single cohesive application.

---

## Features

### Analysis
- **zxcvbn Scoring** — scores passwords 0–4 with estimated crack time and actionable feedback
- **Entropy Estimation** — calculates entropy in bits and classifies it as Very Weak / Weak / Moderate / Strong / Very Strong
- **Breach Detection** — checks against the [Have I Been Pwned](https://haveibeenpwned.com/) database using the k-anonymity API (only the first 5 characters of the SHA-1 hash are ever sent)
- **Common Password Blacklist** — efficient set-based lookup against `data/common_passwords.txt`

### Generation
- **Cryptographically Secure Generator** — uses Python's `secrets` module
- Configurable length and character classes: lowercase, uppercase, digits, symbols

### Persistence & Export
- **SQLite History** — stores report metadata automatically; raw passwords are never saved
- **JSON Export** — exports the last report to a timestamped file in `reports/`

### Developer Experience
- **Rich CLI** — interactive menu with colored tables and a clean banner
- **Rotating Logs** — logs actions and errors to `logs/app.log`; passwords are never logged
- **97% Test Coverage** — 86 unit tests across all modules using `pytest` and `pytest-cov`

---

## Project Structure

```
password-strength-checker/
├── data/
│   └── common_passwords.txt       # Blacklist (one password per line)
├── logs/
│   └── app.log                    # Rotating log file (auto-created)
├── reports/                       # Exported JSON reports (auto-created)
├── src/
│   ├── main.py                    # Application entry point
│   ├── cli/
│   │   ├── display.py             # Rich rendering helpers
│   │   └── menu.py                # Interactive CLI menu loop
│   ├── core/
│   │   ├── analyzer.py            # Password analysis orchestrator
│   │   ├── entropy.py             # Entropy calculation and classification
│   │   └── generator.py          # Cryptographically secure password generator
│   ├── database/
│   │   └── db_manager.py          # SQLite persistence (metadata only)
│   ├── services/
│   │   ├── blacklist_service.py   # Common password detection
│   │   ├── breach_checker.py      # HIBP k-anonymity API client
│   │   └── export_service.py      # JSON report exporter
│   └── utils/
│       ├── config.py              # Path constants
│       └── logger.py              # Rotating file logger factory
├── tests/                         # 86 unit tests — 97% coverage
└── requirements.txt
```

---

## Architecture

```
┌─────────────────────┐
│     CLI (Rich)      │  menu.py + display.py
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐     ┌──────────────────────┐
│   Core (Business)   │────▶│      Services         │
│  - analyzer         │     │  - breach_checker     │
│  - entropy          │     │  - blacklist_service  │
│  - generator        │     │  - export_service     │
└────────┬────────────┘     └──────────────────────┘
         │
         ▼
┌─────────────────────┐
│  Database (SQLite)  │  db_manager.py
└─────────────────────┘
```

---

## Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd password-strength-checker/password-strength-checker

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

```bash
python -m src.main
```

### Menu Options

```
1) Analyze Password      — full analysis: zxcvbn, entropy, breach check, blacklist
2) Generate Password     — cryptographically secure password with custom options
3) View History          — display past analysis results from SQLite
4) Export Last Report    — save the last analysis as a JSON file in reports/
5) Clear History         — delete all stored history records
6) Exit
```

### Example Analysis Output

```
┌─────────────────────────────────────────┐
│             Analysis Result             │
├───────────────────────┬─────────────────┤
│ Length                │ 14              │
│ Zxcvbn Score          │ 3 / 4           │
│ Entropy (bits)        │ 54.2            │
│ Entropy Class         │ Moderate        │
│ Common Password       │ No              │
│ HIBP Breach Count     │ 0               │
│ Estimated Crack Time  │ centuries       │
│ Feedback              │ Entropy: Moderate. Score: 3. │
└───────────────────────┴─────────────────┘
```

---

## Security Design

| Concern | How it is handled |
|---|---|
| Raw passwords | Never stored, logged, or persisted anywhere |
| Breach check | Only first 5 chars of SHA-1 hash sent to HIBP (k-anonymity) |
| SQLite storage | Metadata only (length, score, entropy, breach count) |
| Log files | `RotatingFileHandler` — passwords explicitly excluded |
| Password generation | Uses `secrets.choice()` — cryptographically secure |

---

## Testing

```bash
# Run all tests
pytest -q

# Run with coverage report
pytest --cov=src --cov-report=term-missing -q
```

**Current coverage: 97% (86 tests passing)**

```
src/cli/display.py             100%
src/cli/menu.py                 98%
src/core/analyzer.py            94%
src/core/entropy.py            100%
src/core/generator.py           95%
src/database/db_manager.py     100%
src/services/blacklist_service  93%
src/services/breach_checker     84%
src/services/export_service    100%
src/utils/logger.py            100%
TOTAL                           97%
```

---

## Dependencies
 -----------------------------------------------------------
| Package      |                 Purpose                    |
|   ---|---    |   ---------------|-------------------      |
| `zxcvbn`     |    Password strength scoring               |
| `rich`       |    Terminal formatting and CLI display     |
| `requests`   |    HIBP API HTTP client                    |
| `pytest`     |    Test runner                             |
| `pytest-cov` |    Coverage reporting                      |
 -----------------------------------------------------------


## Future Improvements

- Configurable HIBP retry/backoff strategy and response caching
- Stronger entropy model (e.g., Markov-based) alongside zxcvbn
- Offline HIBP mode using a local breach database
- GUI or web interface
- Additional export formats (CSV, PDF)
- Rate-limit monitoring for the HIBP API
