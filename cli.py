"""Command-line interface for the budget tracker."""

import argparse
import sys
from pathlib import Path

from core import (
    add_expense,
    delete_expense,
    filter_by_category,
    filter_by_month,
    load_expenses,
    parse_date,
    parse_month,
    save_expenses,
    summarize,
)

DATA_FILE = Path(__file__).parent / "expenses.json"


def build_parser():
    """Create the parser for the add, list, summary and delete commands."""
    parser = argparse.ArgumentParser(
        prog="budget.py",
        description="Track your expenses from the command line.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="add a new expense")
    add_parser.add_argument("amount", help="amount spent, e.g. 12.50")
    add_parser.add_argument("category", help="category, e.g. food")
    add_parser.add_argument("description", nargs="?", default="",
                            help="optional note, e.g. \"lunch with team\"")
    add_parser.add_argument("--date",
                            help="date as YYYY-MM-DD (default: today)")

    list_parser = subparsers.add_parser("list", help="show expenses")
    list_parser.add_argument("--category", help="only show this category")

    summary_parser = subparsers.add_parser(
        "summary", help="show totals per category")
    summary_parser.add_argument("--month",
                                help="only include this month, as YYYY-MM")

    delete_parser = subparsers.add_parser(
        "delete", help="delete an expense by its ID")
    delete_parser.add_argument("id", type=int,
                               help="ID of the expense to delete")

    return parser


def print_expenses(expenses):
    """Print one line per expense, or a message if there are none."""
    if not expenses:
        print("No expenses found.")
        return
    for expense in expenses:
        print(f"#{expense['id']:<4} {expense['date']}  "
              f"{expense['category']:<12} {expense['amount']:>9.2f}  "
              f"{expense['description']}")


def print_summary(expenses):
    """Print the total per category and the grand total."""
    if not expenses:
        print("No expenses found.")
        return
    totals, grand_total = summarize(expenses)
    for category in sorted(totals):
        print(f"{category:<12} {totals[category]:>9.2f}")
    print(f"{'TOTAL':<12} {grand_total:>9.2f}")


def main(argv=None):
    """Run the budget tracker. Return 0 on success, 1 on error."""
    args = build_parser().parse_args(argv)
    try:
        expenses = load_expenses(DATA_FILE)
        if args.command == "add":
            date = None
            if args.date is not None:
                date = parse_date(args.date)
            expense = add_expense(expenses, args.amount, args.category,
                                  args.description, date)
            save_expenses(DATA_FILE, expenses)
            print(f"Added expense #{expense['id']}")
        elif args.command == "list":
            print_expenses(filter_by_category(expenses, args.category))
        elif args.command == "summary":
            if args.month is not None:
                month = parse_month(args.month)
                expenses = filter_by_month(expenses, month)
            print_summary(expenses)
        elif args.command == "delete":
            expense = delete_expense(expenses, args.id)
            save_expenses(DATA_FILE, expenses)
            print(f"Deleted expense #{expense['id']}")
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0
