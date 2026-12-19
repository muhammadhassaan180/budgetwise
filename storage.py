"""BudgetWise - Module 5: Transaction History & Persistence.

Saves and loads categories as plain JSON data and formats ledgers
for the history panel in the GUI.
"""

import json
import math
import os

def save_data(filename, categories_data):
    """Save category dictionaries as JSON. Return True on success, False on error."""
    try:
        with open(filename, "w", encoding="utf-8") as handle:
            json.dump(categories_data, handle, indent=2, ensure_ascii=False)
        return True
    except (OSError, TypeError, ValueError):
        return False

def load_data(filename):
    """Load category dictionaries from JSON. Return a clean list, [] on any problem."""
    try:
        with open(filename, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, ValueError, TypeError):
        return []

    if not isinstance(raw, list):
        return []

    cleaned = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        name = entry.get("name")
        ledger = entry.get("ledger")
        if not isinstance(name, str) or not name.strip() or not isinstance(ledger, list):
            continue

        clean_ledger = []
        for item in ledger:
            if not isinstance(item, dict):
                continue
            raw_amount = item.get("amount")
            if isinstance(raw_amount, bool):
                continue
            try:
                amount = float(raw_amount)
            except (TypeError, ValueError, OverflowError):
                continue
            if not math.isfinite(amount):
                continue
            description = item.get("description", "")
            if description is None:
                description = ""
            description = str(description)
            if "transfer" in item:
                is_transfer = item.get("transfer") is True
            else:
                # Old saved files had no transfer flag; detect by description once.
                is_transfer = description.startswith(("Transfer to ", "Transfer from "))
            clean_ledger.append({
                "amount": amount,
                "description": description,
                "transfer": is_transfer,
            })

        cleaned.append({"name": name.strip(), "ledger": clean_ledger})

    return cleaned

def format_ledger_lines(ledger):
    """Return formatted ledger lines (description left, amount right)."""
    if not ledger:
        return ["No transactions yet."]

    lines = []
    for item in ledger:
        try:
            amount = float(item.get("amount", 0))
        except (AttributeError, TypeError, ValueError):
            continue
        if not math.isfinite(amount):
            continue
        description = str(item.get("description", ""))
        lines.append(f"{description[:24]:<24}{amount:>10.2f}")

    if not lines:
        return ["No transactions yet."]
    return lines

if __name__ == "__main__":
    sample = [
        {
            "name": "Food",
            "ledger": [
                {"amount": 5000.0, "description": "Pocket money"},
                {"amount": -350.0, "description": "Groceries"},
            ],
        },
        {
            "name": "Transport",
            "ledger": [
                {"amount": 2000.0, "description": "Monthly bus"},
            ],
        },
    ]

    test_file = "test_data.json"
    print("save_data:", save_data(test_file, sample))
    loaded = load_data(test_file)
    print("load_data:", loaded)
    print("missing file:", load_data("missing_file.json"))
    print("ledger lines:")
    for line in format_ledger_lines(sample[0]["ledger"]):
        print("  " + line)
    print("empty ledger:", format_ledger_lines([]))

    if os.path.exists(test_file):
        os.remove(test_file)
