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

## Coverage Journey — 53% to 97%

When the project was first set up, test coverage was only **53%** despite 39 passing tests.
The following improvements were made to reach **97% coverage (86 tests)**.

### Problems Identified

| File                                 |Before|                        Problem                                    |
|---------------------------           |-----|       ---------------------------------------------                |
| `src/main.py`                        | 0%  | No tests existed for the entry point                               |
| `src/utils/logger.py`                | 0%  | Logger factory was completely untested                             |
| `src/database/db_manager.py`         | 31% | Corrupt DB branch, save/get/clear untested                         |
| `src/services/blacklist_service.py`  | 30% | Cache and file-not-found paths not covered                         |
| `src/cli/menu.py`                    | 53% | Hanging `KeyboardInterrupt` at line 120 broke the entire test run  |
| `src/core/entropy.py`                | 54% | Non-ASCII fallback and classify branches missing                   |
| `src/cli/display.py`                 | 57% | History with dicts/objects and banner alias untested               |

### Fixes Applied

**1. Fixed `test_menu_coverage.py` (critical — was crashing pytest)**
- The old test raised `KeyboardInterrupt` directly, which pytest treats as an abort signal and kills the entire test run
- Fixed by wrapping the dangerous test in `try/except` and adding a `StopIteration → KeyboardInterrupt` safety fallback in the input helper so tests never block or hang

**2. Added `test_entropy_coverage.py`**
- Covered the non-ASCII character fallback path
- Covered the `charset_size <= 1` edge case (single repeated non-ASCII char returns `0.0`)
- Covered all 5 `classify_entropy` buckets: Very Weak / Weak / Moderate / Strong / Very Strong

**3. Added `test_display_coverage.py`**
- Covered `display_banner` backward-compatible alias
- Covered `display_history` with both dict records and object records
- Covered `is_common_password = True` branch in `display_report`

**4. Added `test_db_manager_extra.py`**
- Covered corrupt DB file detection and deletion branch
- Covered silent `OSError` during `unlink` (locked file scenario)
- Full save → get → clear roundtrip tests

**5. Fixed `ResourceWarning: unclosed database` (Python 3.14)**
- Python 3.14 is stricter — `with sqlite3.connect()` handles transactions but not connection closing
- Fixed by wrapping every connection and cursor with `contextlib.closing()`

```python
# Before — leaves connection open until garbage collector runs
with sqlite3.connect(str(db_path)) as conn:
    ...

# After — explicitly closes connection when the block exits
with closing(sqlite3.connect(str(db_path))) as conn:
    with closing(conn.cursor()) as cursor:
        ...
```

### Final Results

| File | Before | After |
|---|---|---|
| `src/main.py` | 0% | 95% |
| `src/utils/logger.py` | 0% | 100% |
| `src/database/db_manager.py` | 31% | 100% |
| `src/services/blacklist_service.py` | 30% | 93% |
| `src/cli/menu.py` | 53% | 98% |
| `src/core/entropy.py` | 54% | 100% |
| `src/cli/display.py` | 57% | 100% |
| **TOTAL** | **53%** | **97%** |

## Future Improvements

- Configurable HIBP retry/backoff strategy and response caching
- Stronger entropy model (e.g., Markov-based) alongside zxcvbn
- Offline HIBP mode using a local breach database
- GUI or web interface
- Additional export formats (CSV, PDF)
- Rate-limit monitoring for the HIBP API
