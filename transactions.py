"""BudgetWise - Module 2: Income & Expense Recording.

Standalone transaction helpers that work with any category object having
.deposit(), .withdraw(), .get_balance() and .name.
"""

from transfers import validate_amount

def _clean_description(description):
    text = "" if description is None else str(description).strip()
    return text if text else "No description"

def add_income(category, amount, description=""):
    """Deposit income into a category. Return (ok, message)."""
    ok, result = validate_amount(amount)
    if not ok:
        return False, result
    amount_value = result
    description = _clean_description(description)
    category.deposit(amount_value, description)
    return True, f"Income of Rs {amount_value:.2f} added to {category.name}."

def add_expense(category, amount, description=""):
    """Record an expense in a category. Return (ok, message)."""
    ok, result = validate_amount(amount)
    if not ok:
        return False, result
    amount_value = result
    description = _clean_description(description)
    if category.withdraw(amount_value, description):
        return True, f"Expense of Rs {amount_value:.2f} recorded in {category.name}."
    return (
        False,
        f"Insufficient funds in {category.name}. "
        f"Available balance: Rs {category.get_balance():.2f}.",
    )

if __name__ == "__main__":
    class DummyCategory:
        """Small test class with the same interface as models.Category."""

        def __init__(self, name):
            self.name = name
            self.ledger = []

        def deposit(self, amount, description=""):
            self.ledger.append({"amount": float(amount), "description": description})

        def withdraw(self, amount, description=""):
            if float(amount) <= self.get_balance():
                self.ledger.append({"amount": -float(amount), "description": description})
                return True
            return False

        def get_balance(self):
            return round(sum(item["amount"] for item in self.ledger), 2)

    wallet = DummyCategory("Pocket")
    tests = [
        ("valid income", lambda: add_income(wallet, "2500", "Pocket money")),
        ("valid expense", lambda: add_expense(wallet, 350, "Groceries")),
        ("non-numeric amount", lambda: add_expense(wallet, "abc", "Bad")),
        ("negative amount", lambda: add_income(wallet, "-50", "Bad")),
        ("empty amount", lambda: add_expense(wallet, "", "Bad")),
        ("expense bigger than balance", lambda: add_expense(wallet, 999999, "Too much")),
    ]
    for label, action in tests:
        print(f"{label}: {action()}")
