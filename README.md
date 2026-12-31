# BudgetWise — Personal Expense Tracker

Semester project for **Programming Fundamentals (SWE-102L)** — Software Engineering Department, SSUET.
Section **C** — Lab Instructor: **Mahnoor Khan**

A modern desktop expense tracker built with **Python 3.12 + Tkinter/ttk** (standard library only — no pip installs, no internet).

## Features

- **Modern dashboard UI** — top bar, summary cards, cards layout, clean tables, accent buttons
- **Summary cards** — Total Balance, Income, Expenses, Savings Rate (calculated live)
- **Categories (money boxes)** — create categories like Wallet, Food, Transport, Education, Clothes, Entertainment
- **Income & Expense** — add money or record expenses with a note and validation
- **Move Money** — transfer funds between categories (not counted as expenses)
- **Spending Breakdown** — Canvas bar chart showing each category's share of total expenses
- **Transaction History** — colour-coded ledger for the selected category
- **Save / Load** — JSON persistence (`budget_data.json` in the project folder)
- **Help dialog** — built-in quick guide

## Simple words

- **Category (money box):** a labeled box for one type of money (e.g., `Food`, `Transport`). Each box has its own balance and history.
- **Add Income:** money going **into** the selected box (allowance, freelance work).
- **Add Expense:** money going **out of** the selected box (groceries, bus pass).
- **Move Money:** moving your own money from one box to another — not an expense, not counted in the chart.
- **Balance:** how much money is currently in that box.

## How to Run

Open **`budgetwise.py`** in VS Code and click **Run**. No terminal needed.
(Or: `python3 budgetwise.py`)

Multi-file version: `python3 main.py`

## Included Demo Data (`budget_data.json`)

Click **Load Data** after opening the app. It loads 6 categories with realistic student transactions.

> The demo file is included in this repository. If you change it while testing, restore it with `git checkout -- budget_data.json`.

| Category | Balance | Spent | Chart share |
|---|---:|---:|---:|
| Wallet | Rs 8,000 | Rs 0 | — |
| Food | Rs 2,000 | Rs 8,000 | 40% |
| Education | Rs 1,500 | Rs 4,000 | 20% |
| Clothes | Rs 1,000 | Rs 3,000 | 15% |
| Transport | Rs 1,400 | Rs 2,600 | 13% |
| Entertainment | Rs 1,100 | Rs 2,400 | 12% |

- **Income:** Rs 35,000 (Monthly allowance + Freelance web project)
- **Expenses:** Rs 20,000
- **Total Balance:** Rs 15,000
- **Savings Rate:** 43%

## Demo Flow

1. Open `budgetwise.py` → click **Load Data** → show summary cards, chart, balances, history.
2. Select `Food` in Step 2 → history shows transfer from Wallet, groceries, canteen, dinner, etc.
3. Add a new expense: Category `Food`, Amount `250`, Note `Coffee with friends` → **Add Expense** → balances, summary cards, chart and history update.
4. Try invalid input: Amount `abc` or `999999` → warning dialog, no crash.
5. Move Money: From `Wallet` → To `Books` (after creating Books) or `Food`, Amount `500` → **Move Money**.
6. Click **Save Data**, close app, reopen, **Load Data** → everything is back.
7. Click **Help** to show the built-in guide.

## Group & Modules

| Module | Feature | Owner |
|---|---|---|
| 1 | Category Management — create categories, balances | Hassaan (2026f-bse-125) |
| 2 | Income & Expense Recording — add income/expense with validation | Ali (2026f-bse-109) |
| 3 | Transfers & Input Validation — move money, error dialogs | Hassaan (2026f-bse-125) |
| 4 | Spending Dashboard — Canvas bar chart of expense % | Ayan (2026f-bse-118) |
| 5 | Transaction History & Persistence — history list, JSON save/load | Husain (2026f-bse-310) |

## Files

| File | Purpose |
|---|---|
| `budgetwise.py` | **Complete app in one file** (run this) |
| `main.py` | GUI + integration for the multi-file version |
| `models.py` | `Category` class (from my freeCodeCamp Budget App) |
| `transactions.py` | `add_income`, `add_expense` |
| `transfers.py` | `transfer_funds`, `validate_amount` |
| `chart.py` | `draw_spend_chart(canvas, categories)` |
| `storage.py` | `save_data`, `load_data`, `format_ledger_lines` |

## PF Concepts Applied

- Variables, data types and operators
- `if-elif-else`, `for` and `while` loops, nested statements
- Functions with parameters and return values
- Lists and dictionaries for categories and ledger entries
- Input validation and exception handling (`try`/`except`)


## AI-assisted development

I used AI tools as a coding assistant to help implement and refine this project. I reviewed the code, tested the features and edge cases, verified the demo calculations, and prepared this project for demonstration and viva.
