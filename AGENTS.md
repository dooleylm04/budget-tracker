# AGENTS.md

Guide for AI coding agents and new contributors. Read this before changing
anything.

## What this project is

A small command-line budget tracker (IS 4010 final project). The user types
in expenses by hand; the program lists, filters, totals and deletes them.
There is no bank connection and no network access. Data lives in a local
`expenses.json` file. Scope is deliberately small: polish and tests matter
more than new features.

## Setup and running

Requires Python 3.10+ (CI uses 3.13). The program itself needs no
third-party packages.

```
python -m pip install -r requirements.txt   # pytest, only needed for tests
python budget.py --help
python budget.py add 12.50 food "lunch" --date 2026-12-01
python budget.py list --category food
python budget.py summary --month 2026-12
python budget.py delete 3
```

Exit codes: 0 on success, 1 for a handled error (`Error: ...` on stderr),
2 for argparse usage errors.

## Running tests

```
pytest
```

Run from the project root. `pytest.ini` sets `pythonpath = .` so tests can
import `core`, and `testpaths = tests`. GitHub Actions
(`.github/workflows/tests.yml`) runs the same command on every push to
`main` and on pull requests. All tests must pass before committing.

## Where things live

| Path | Contents |
|---|---|
| `core.py` | Pure logic. No printing, no argparse. The only file I/O is in `load_expenses` and `save_expenses`, which take the path as an argument. |
| `cli.py` | `build_parser()` (argparse), print helpers, and `main()`, which loads, calls `core`, saves after `add`/`delete`, and prints. `DATA_FILE` is `expenses.json` next to `cli.py`. |
| `budget.py` | Entry point only: calls `cli.main()` and exits with its return code. |
| `tests/test_core.py` | pytest tests for every function in `core.py`. |

An expense record looks like:

```json
{"id": 1, "date": "2026-12-01", "amount": 12.5,
 "category": "food", "description": "lunch"}
```

The file holds a JSON list of these. `date` is `YYYY-MM-DD` text, `amount`
is rounded to 2 decimals, `category` is lowercase and stripped,
`description` is always present (may be `""`).

## Conventions

- **Standard library only** (plus pytest for tests). Ask the maintainer
  before adding any dependency.
- **Bad input raises `ValueError`** with a short, clear message. `main()`
  catches `ValueError` and `OSError` and prints `Error: <message>`. Error
  messages quote the bad value, e.g. `'2026-13' is not a valid YYYY-MM
  month`.
- **Validate at the edge.** `parse_month` and `parse_date` check and
  normalise user input (`2026-1` -> `2026-01`). `cli.py` must call them
  before passing values to `filter_by_month` or `add_expense`, which assume
  clean input. `add_expense` validates the amount and category itself.
- **Functions that change data** (`add_expense`, `delete_expense`) modify
  the list passed in and return the affected record. Filters return a new
  list and never modify their input.
- **Style:** PEP 8, lines under 79 characters, two blank lines between
  top-level functions, a docstring on every function, and a final newline
  at the end of every file.
- **Prefer simple, readable code** over clever code. The maintainer is a
  student who must be able to explain every line.
- **Tests:** in pytest's `pytest.raises(ValueError, match=...)`, match a
  short part of the message, not the whole sentence. Use only made-up data.
- **Commits:** small, one change each, with short imperative messages
  (`Add parse_date`, `Fix summary rounding`).

## Do not change

- `expenses.json` stays in `.gitignore`. Never commit real expense data.
- Tests use pytest's `tmp_path` for any file and never read or write the
  real `expenses.json`.
- `core.py` never prints and never imports argparse. Output belongs in
  `cli.py`.

## Known limitations

See the "Known limitations" section of `README.md` before working on
edge cases (empty JSON file, ID reuse, `filter_by_month` input, long
category names).
