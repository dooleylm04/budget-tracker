"""Tests for core.py. All data here is made up."""

import datetime

import pytest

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


def sample_expenses():
    """Return a fresh list of three made-up expenses."""
    return [
        {"id": 1, "date": "2026-01-15", "amount": 12.5,
         "category": "food", "description": "groceries"},
        {"id": 2, "date": "2026-10-03", "amount": 40.0,
         "category": "transport", "description": "bus pass"},
        {"id": 3, "date": "2026-01-20", "amount": 7.25,
         "category": "food", "description": ""},
    ]


# load_expenses and save_expenses

def test_load_missing_file_returns_empty_list(tmp_path):
    assert load_expenses(tmp_path / "missing.json") == []


def test_load_invalid_json_raises(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="not valid JSON"):
        load_expenses(path)


def test_load_non_list_json_raises(tmp_path):
    path = tmp_path / "expenses.json"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="must contain a list"):
        load_expenses(path)


def test_save_then_load_returns_same_list(tmp_path):
    path = tmp_path / "expenses.json"
    expenses = sample_expenses()
    expenses[0]["description"] = "café"
    save_expenses(path, expenses)
    assert load_expenses(path) == expenses


# add_expense

def test_add_expense_returns_and_appends_record():
    expenses = []
    record = add_expense(expenses, "12.50", "food", "lunch", "2026-12-01")
    assert record == {"id": 1, "date": "2026-12-01", "amount": 12.5,
                      "category": "food", "description": "lunch"}
    assert expenses == [record]


def test_add_expense_ids_count_up():
    expenses = []
    first = add_expense(expenses, 5, "food")
    second = add_expense(expenses, 5, "food")
    assert first["id"] == 1
    assert second["id"] == 2


def test_add_expense_date_defaults_to_today():
    record = add_expense([], 5, "food")
    assert record["date"] == datetime.date.today().isoformat()


def test_add_expense_cleans_category():
    record = add_expense([], 5, " Food ")
    assert record["category"] == "food"


def test_add_expense_rounds_amount():
    record = add_expense([], "12.345", "food")
    assert record["amount"] == 12.35


@pytest.mark.parametrize("amount, message", [
    ("-5", "greater than 0"),
    ("0", "greater than 0"),
    ("abc", "not a valid amount"),
    ("inf", "finite"),
])
def test_add_expense_bad_amount_raises(amount, message):
    expenses = []
    with pytest.raises(ValueError, match=message):
        add_expense(expenses, amount, "food")
    assert expenses == []


def test_add_expense_blank_category_raises():
    expenses = []
    with pytest.raises(ValueError, match="Category cannot be empty"):
        add_expense(expenses, 5, "   ")
    assert expenses == []


# filter_by_category

def test_filter_by_category_ignores_case_and_spaces():
    matches = filter_by_category(sample_expenses(), " FOOD ")
    assert [expense["id"] for expense in matches] == [1, 3]


def test_filter_by_category_none_returns_all_as_new_list():
    expenses = sample_expenses()
    result = filter_by_category(expenses)
    assert result == expenses
    assert result is not expenses


# parse_month and filter_by_month

def test_parse_month_pads_single_digit_month():
    assert parse_month("2026-1") == "2026-01"


@pytest.mark.parametrize("text", ["2026-13", "banana"])
def test_parse_month_invalid_raises(text):
    with pytest.raises(ValueError, match="not a valid"):
        parse_month(text)


def test_filter_by_month_january_does_not_match_october():
    matches = filter_by_month(sample_expenses(), parse_month("2026-1"))
    assert [expense["id"] for expense in matches] == [1, 3]


# parse_date

def test_parse_date_pads_month_and_day():
    assert parse_date("2026-2-5") == "2026-02-05"


def test_parse_date_impossible_day_raises():
    with pytest.raises(ValueError, match="not a valid"):
        parse_date("2026-02-30")


# summarize

def test_summarize_totals_per_category_and_grand_total():
    totals, grand_total = summarize(sample_expenses())
    assert totals == {"food": 19.75, "transport": 40.0}
    assert grand_total == 59.75


def test_summarize_rounds_float_totals():
    expenses = []
    add_expense(expenses, 0.1, "food")
    add_expense(expenses, 0.2, "food")
    totals, grand_total = summarize(expenses)
    assert totals == {"food": 0.3}
    assert grand_total == 0.3


def test_summarize_empty_list():
    assert summarize([]) == ({}, 0)


# delete_expense

def test_delete_expense_removes_and_returns_record():
    expenses = sample_expenses()
    removed = delete_expense(expenses, 2)
    assert removed["id"] == 2
    assert [expense["id"] for expense in expenses] == [1, 3]


def test_delete_expense_missing_id_raises_and_leaves_list():
    expenses = sample_expenses()
    with pytest.raises(ValueError, match="No expense with ID 99"):
        delete_expense(expenses, 99)
    assert expenses == sample_expenses()
