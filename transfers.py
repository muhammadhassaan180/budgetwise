"""BudgetWise - Module 3: Transfers & Input Validation."""

import math

def validate_amount(value):
    """Return (True, float) for a valid positive amount, else (False, message)."""
    if value is None:
        return False, "Enter a valid amount greater than 0."
    text = str(value).strip()
    if not text:
        return False, "Enter a valid amount greater than 0."
    try:
        amount = float(text)
    except (TypeError, ValueError):
        return False, "Enter a valid amount greater than 0."
    if not math.isfinite(amount):
        return False, "Enter a valid amount greater than 0."
    amount = round(amount, 2)
    if amount <= 0:
        return False, "Enter a valid amount greater than 0."
    return True, amount

def transfer_funds(from_category, to_category, amount):
    """Transfer money between two categories. Return (ok, message)."""
    ok, result = validate_amount(amount)
    if not ok:
        return False, result
    amount_value = result

    if from_category is to_category or from_category.name == to_category.name:
        return False, "Choose two different categories."

    if not from_category.check_funds(amount_value):
        return (
            False,
            f"Insufficient funds in {from_category.name}. "
            f"Available balance: Rs {from_category.get_balance():.2f}.",
        )

    from_category.withdraw(amount_value, f"Transfer to {to_category.name}", transfer=True)
    to_category.deposit(amount_value, f"Transfer from {from_category.name}", transfer=True)
    return (
        True,
        f"Transferred Rs {amount_value:.2f} from {from_category.name} "
        f"to {to_category.name}.",
    )

if __name__ == "__main__":
    from models import Category

    food = Category("Food")
    food.deposit(5000, "Pocket money")
    transport = Category("Transport")
    transport.deposit(2000, "Monthly bus")

    print("valid transfer:", transfer_funds(food, transport, "500"))
    print("balances:", food.get_balance(), transport.get_balance())
    print("same category:", transfer_funds(food, food, 100))
    print("insufficient funds:", transfer_funds(food, transport, 999999))
    print("tiny amount 0.001:", transfer_funds(food, transport, "0.001"))
    print("non-numeric:", transfer_funds(food, transport, "abc"))
    print("empty amount:", transfer_funds(food, transport, ""))
    print("negative amount:", transfer_funds(food, transport, -5))
