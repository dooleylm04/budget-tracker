# budget-tracker

[![Tests](https://github.com/dooleylm04/budget-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/dooleylm04/budget-tracker/actions/workflows/tests.yml)

A small command-line budget tracker written in Python. You type in each
expense yourself (amount, category, an optional note and date) and the
program can list them, filter them by category, and total them up by
category and month.

There is no bank connection and nothing is sent anywhere. All data stays in
a local `expenses.json` file next to the program, which is listed in
`.gitignore` so your real spending is never committed to Git.

## Requirements and installation

- Python 3.10 or newer (tested on Python 3.13)
- No third-party packages are needed to run the program; it uses only the
  Python standard library.

```
git clone https://github.com/dooleylm04/budget-tracker.git
cd budget-tracker
```

To run the tests you also need pytest (optional):

```
python -m pip install -r requirements.txt
```

## Usage

```
python budget.py <command> [options]
```

| Command | What it does | Arguments and options |
|---|---|---|
| `add` | Add a new expense | `amount` (required, greater than 0), `category` (required), `description` (optional), `--date YYYY-MM-DD` (optional, defaults to today) |
| `list` | Show expenses | `--category NAME` (optional, only show this category) |
| `summary` | Show the total per category and a grand total | `--month YYYY-MM` (optional, only include this month) |
| `delete` | Delete an expense | `id` (required, the number shown by `list`) |

Notes:

- A description with spaces must be in quotes: `"weekly shop"`.
- Categories are not case-sensitive. `Coffee`, `coffee` and ` COFFEE ` are
  all stored as `coffee`.
- Run `python budget.py --help` or `python budget.py <command> --help` for
  built-in help.

## Examples

All data below is made up. The examples start with no `expenses.json`.

Add a few expenses:

```
$ python budget.py add 4.75 coffee "latte at campus cafe" --date 2026-11-18
Added expense #1
$ python budget.py add 62.40 groceries "weekly shop" --date 2026-11-20
Added expense #2
$ python budget.py add 18 Coffee beans --date 2026-12-02
Added expense #3
$ python budget.py add 35 transport "bus pass" --date 2026-12-03
Added expense #4
$ python budget.py add 12 movies --date 2026-12-04
Added expense #5
```

List everything, then only one category:

```
$ python budget.py list
#1    2026-11-18  coffee            4.75  latte at campus cafe
#2    2026-11-20  groceries        62.40  weekly shop
#3    2026-12-02  coffee           18.00  beans
#4    2026-12-03  transport        35.00  bus pass
#5    2026-12-04  movies           12.00

$ python budget.py list --category coffee
#1    2026-11-18  coffee            4.75  latte at campus cafe
#3    2026-12-02  coffee           18.00  beans
```

Totals for all time, then for one month:

```
$ python budget.py summary
coffee           22.75
groceries        62.40
movies           12.00
transport        35.00
TOTAL           132.15

$ python budget.py summary --month 2026-11
coffee            4.75
groceries        62.40
TOTAL            67.15
```

Delete an expense:

```
$ python budget.py delete 5
Deleted expense #5
```

Bad input prints a short error instead of crashing, and the program exits
with status 1:

```
$ python budget.py add -20 groceries
Error: Amount must be greater than 0

$ python budget.py delete 42
Error: No expense with ID 42

$ python budget.py summary --month 2026-13
Error: '2026-13' is not a valid YYYY-MM month
```

If nothing matches, `list` and `summary` print `No expenses found.`

## Running tests

```
pytest
```

The tests live in `tests/test_core.py` and cover the logic in `core.py`,
including edge cases such as negative, zero, non-numeric and infinite
amounts, impossible dates, a missing or corrupt data file, and deleting an
ID that doesn't exist. The tests use temporary folders, so they never touch
your real `expenses.json`. GitHub Actions runs them on every push to `main`
and on every pull request.

## Project structure

| File | Purpose |
|---|---|
| `budget.py` | Entry point: `python budget.py ...` |
| `cli.py` | Command-line parsing and printing |
| `core.py` | All the logic: loading, saving, validating, filtering, totals |
| `tests/test_core.py` | pytest tests for `core.py` |
| `.github/workflows/tests.yml` | GitHub Actions workflow that runs the tests |

## Known limitations

- **Empty JSON file.** An empty `expenses.json` is reported as "not valid
  JSON" instead of being treated as having no expenses. This only happens
  if the file is edited by hand.
- **Long category names break the columns.** Category names longer than 12
  characters (for example `entertainment`) push the rest of the line over,
  so the columns in `list` and `summary` no longer line up.
- **IDs can be reused.** A new expense gets one more than the highest
  existing ID. If you delete the highest one, its number is given to the
  next expense. IDs are never duplicated, but an old ID can come back.
- **`filter_by_month` trusts its input.** It assumes the month has already
  been checked and cleaned up by `parse_month` (which turns `2026-1` into
  `2026-01`). The command line always does this, but calling
  `filter_by_month` directly with `2026-1` would also match October to
  December.

## Future ideas

- Monthly budgets or spending limits per category, with a warning when one
  is exceeded
- Editing an existing expense instead of deleting and re-adding it
- Exporting expenses to a CSV file for use in a spreadsheet
