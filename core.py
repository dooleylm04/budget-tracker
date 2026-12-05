"""Core logic for the budget tracker. No printing and no command-line code."""

import datetime
import json
from pathlib import Path


def load_expenses(path):
    """Return the list of expenses stored in the JSON file at path.

    Returns an empty list if the file does not exist yet.
    Raises ValueError if the file is not valid JSON or is not a list.
    """
    path = Path(path)
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError(f"{path.name} is not valid JSON")
    if not isinstance(data, list):
        raise ValueError("expenses.json must contain a list")
    return data


def save_expenses(path, expenses):
    """Write the list of expenses to the JSON file at path.

    Overwrites the file if it already exists, creates it if it doesn't.
    """
    path = Path(path)
    text = json.dumps(expenses, indent=2, ensure_ascii=False)
    path.write_text(text, encoding="utf-8")


def add_expense(expenses, amount, category, description="", date=None):
    """Create a new expense, add it to the expenses list, and return it.

    Raises ValueError if amount is not a number greater than 0,
    or if category is empty.
    Assumes date, if given, has already been checked with parse_date.
    """
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise ValueError(f"'{amount}' is not a valid amount")
    if not amount > 0:
        raise ValueError("Amount must be greater than 0")
    if amount == float("inf"):
        raise ValueError("Amount must be a finite number")

    category = category.strip().lower()
    if not category:
        raise ValueError("Category cannot be empty")

    if date is None:
        date = datetime.date.today().isoformat()

    if expenses:
        new_id = max(expense["id"] for expense in expenses) + 1
    else:
        new_id = 1

    expense = {
        "id": new_id,
        "date": date,
        "amount": round(amount, 2),
        "category": category,
        "description": description,
    }
    expenses.append(expense)
    return expense


def filter_by_category(expenses, category=None):
    """Return the expenses, optionally only those in one category.

    If category is None, every expense is returned.
    """
    if category is None:
        return list(expenses)

    category = category.strip().lower()
    matches = []
    for expense in expenses:
        if expense["category"] == category:
            matches.append(expense)
    return matches


def parse_month(text):
    """Check that text is a real month in YYYY-MM format and return it.

    Raises ValueError if it is not.
    """
    try:
        parsed = datetime.datetime.strptime(text, "%Y-%m")
    except (TypeError, ValueError):
        raise ValueError(f"'{text}' is not a valid YYYY-MM month")
    return parsed.strftime("%Y-%m")


def parse_date(text):
    """Check that text is a real date in YYYY-MM-DD format and return it.

    Raises ValueError if it is not.
    """
    try:
        parsed = datetime.datetime.strptime(text, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValueError(f"'{text}' is not a valid YYYY-MM-DD date")
    return parsed.strftime("%Y-%m-%d")


def filter_by_month(expenses, month):
    """Return only the expenses whose date falls in month (YYYY-MM).

    Assumes month has already been checked with parse_month.
    """
    matches = []
    for expense in expenses:
        if expense["date"].startswith(month):
            matches.append(expense)
    return matches


def summarize(expenses):
    """Return the total spent per category and the grand total.

    Returns a tuple: (dict of category -> total, grand total).
    """
    totals = {}
    for expense in expenses:
        category = expense["category"]
        totals[category] = totals.get(category, 0) + expense["amount"]

    for category in totals:
        totals[category] = round(totals[category], 2)

    grand_total = round(sum(totals.values()), 2)
    return totals, grand_total


def delete_expense(expenses, expense_id):
    """Remove the expense with expense_id from the list and return it.

    Raises ValueError if no expense has that ID.
    """
    for expense in expenses:
        if expense["id"] == expense_id:
            expenses.remove(expense)
            return expense
    raise ValueError(f"No expense with ID {expense_id}")
