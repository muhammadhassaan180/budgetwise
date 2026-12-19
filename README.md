# BudgetWise — Personal Expense Tracker

Semester project for **Programming Fundamentals (SWE-102L)** — Software Engineering Department, SSUET.
Section **C** — Lab Instructor: **Mahnoor Khan**

A desktop expense tracker built with **Python 3.12 + Tkinter/ttk** (standard library only).

## Simple words (what everything means)

- **Category (money box):** a labeled box for one type of money. Examples: `Food`, `Transport`, `Clothes`. Each box has its own balance and history.
- **Add Income:** money going **into** the selected box (pocket money, salary).
- **Add Expense:** money going **out of** the selected box (groceries, bus fare).
- **Move Money:** moving your own money from one box to another. It does not change your total balance and is not counted as an expense.
- **Balance:** how much money is currently in that box.
- **Spending Dashboard:** bar chart showing where your expenses went (each category's share of total expenses).

## How to Run (easiest — one file)

Open **`budgetwise.py`** in VS Code and click the **Run** button. No terminal needed.

(Or from a terminal: `python3 budgetwise.py`)

Multi-file version (module by module): `python3 main.py`

## Demo Steps (what to click/check)

1. **Step 1:** type `Food` → **Create Category**. Type `Transport` → **Create Category**.
2. **Step 2:** Category = `Transport`, Amount `2000`, Note `Monthly bus` → **Add Income**.
3. Category = `Food`, Amount `5000`, Note `Pocket money` → **Add Income**.
4. Category = `Food`, Amount `350`, Note `Groceries` → **Add Expense**.
   - Balances: Food `4,650`, Transport `2,000`, Total `6,650`.
   - Chart: Food bar = `100%`.
   - History title: `Transaction History — Food`.
5. Category = `Transport`, Amount `200`, Note `Bus fare` → **Add Expense**.
   - Chart now shows two bars: Food ~64%, Transport ~36%.
6. **Step 3:** From `Food`, To `Transport`, Amount `500` → **Move Money**.
   - Food `4,150`, Transport `2,300`; total stays `6,450`; chart does not change (moving money is not an expense).
7. **Error check:** enter Amount `abc` or `999999` → **Add Expense** → warning dialog, app does not crash.
8. **Step 4:** click **Save Data**, close the app, reopen it, click **Load Data** → everything comes back.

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

## Individual Module Tests

```bash
python3 models.py
python3 transactions.py
python3 transfers.py
python3 chart.py      # opens the chart test window
python3 storage.py
```
