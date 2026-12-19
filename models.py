"""BudgetWise - Module 1: Category Management.

The Category class is based on my freeCodeCamp Budget App project:
each category has a name, a ledger and a running balance.
"""

def _clean_description(description):
    """Return a non-empty description for a ledger entry."""
    text = "" if description is None else str(description).strip()
    return text if text else "No description"

class Category:
    """A budget category: name, transaction ledger and current balance."""

    def __init__(self, name):
        self.name = str(name).strip()
        self.ledger = []  # list of {"amount": float, "description": str}

    def deposit(self, amount, description="", transfer=False):
        """Add money to this category."""
        amount = round(float(amount), 2)
        self.ledger.append({
            "amount": amount,
            "description": _clean_description(description),
            "transfer": bool(transfer),
        })

    def check_funds(self, amount):
        """Return True if the category has at least `amount` available."""
        return round(float(amount), 2) <= self.get_balance()

    def withdraw(self, amount, description="", transfer=False):
        """Remove money if funds allow. Return True on success, False otherwise."""
        amount = round(float(amount), 2)
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if self.check_funds(amount):
            self.ledger.append({
                "amount": -amount,
                "description": _clean_description(description),
                "transfer": bool(transfer),
            })
            return True
        return False

    def get_balance(self):
        """Return the sum of all ledger amounts."""
        return round(sum(item["amount"] for item in self.ledger), 2)

    def __str__(self):
        title = self.name.center(30, "*")
        rows = ""
        for item in self.ledger:
            rows += f"{item['description'][:23]:<23}{item['amount']:>7.2f}\n"
        return f"{title}\n{rows}Total: {self.get_balance():.2f}"

if __name__ == "__main__":
    food = Category("Food")
    food.deposit(1000, "Pocket money")
    print("Balance after deposit:", food.get_balance())

    print("Withdraw 350 ->", food.withdraw(350, "Groceries"))
    print("Balance after expense:", food.get_balance())

    print("Withdraw 999999 ->", food.withdraw(999999, "Too much"))
    print("Balance unchanged:", food.get_balance())
    print()
    print(food)
