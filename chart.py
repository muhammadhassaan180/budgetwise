"""BudgetWise - Module 4: Spending Dashboard.

Draws a vertical bar chart of spending percentages on a Tkinter Canvas.
The percentage calculation is adapted from my Budget App project.
"""


def _spent_in(category):
    """Total money spent in a category (sum of negative ledger amounts)."""
    total = 0.0
    for item in getattr(category, "ledger", []):
        try:
            amount = float(item.get("amount", 0))
        except (AttributeError, TypeError, ValueError):
            continue
        description = str(item.get("description", ""))
        if amount < 0 and not description.startswith("Transfer to "):
            total += abs(amount)
    return total


def draw_spend_chart(canvas, categories):
    """Draw a spending bar chart for the given categories on `canvas`."""
    canvas.delete("all")

    width = canvas.winfo_width()
    height = canvas.winfo_height()
    if width <= 1:
        width = 480
    if height <= 1:
        height = 280

    if not categories:
        canvas.create_text(width / 2, height / 2, text="No categories yet",
                           font=("Arial", 11), fill="#555555")
        return

    spent_values = [_spent_in(category) for category in categories]
    total_spent = sum(spent_values)
    if total_spent <= 0:
        canvas.create_text(width / 2, height / 2, text="No spending data yet",
                           font=("Arial", 11), fill="#555555")
        return

    percentages = [(spent / total_spent) * 100 for spent in spent_values]
    colors = ["#4F81BD", "#9BBB59", "#F79646", "#8064A2", "#4BACC6", "#C0504D"]

    left, right, top, bottom = 55, 20, 45, 48
    chart_width = max(width - left - right, 40)
    chart_height = max(height - top - bottom, 40)

    canvas.create_text(width / 2, 18, text="Spending by Category",
                       font=("Arial", 11, "bold"), fill="#222222")

    # Horizontal grid lines and y-axis labels.
    for level in (0, 25, 50, 75, 100):
        y = top + chart_height * (1 - level / 100)
        canvas.create_line(left, y, left + chart_width, y, fill="#DDDDDD")
        canvas.create_text(left - 8, y, text=f"{level}%", anchor="e",
                           font=("Arial", 8), fill="#555555")

    # Baseline
    baseline = top + chart_height
    canvas.create_line(left, baseline, left + chart_width, baseline, fill="#888888")

    count = len(categories)
    slot_width = chart_width / count
    bar_width = min(64, slot_width * 0.55)

    for index, category in enumerate(categories):
        percent = percentages[index]
        bar_height = chart_height * (percent / 100)
        center_x = left + slot_width * (index + 0.5)
        x1 = center_x - bar_width / 2
        x2 = center_x + bar_width / 2
        y1 = baseline - bar_height

        canvas.create_rectangle(x1, y1, x2, baseline,
                                fill=colors[index % len(colors)], outline="")
        canvas.create_text(center_x, y1 - 9, text=f"{percent:.0f}%",
                           font=("Arial", 9, "bold"), fill="#222222")

        name = str(getattr(category, "name", "?"))
        label = name if len(name) <= 8 else name[:8] + "..."
        canvas.create_text(center_x, baseline + 14, text=label,
                           font=("Arial", 9), fill="#222222")


if __name__ == "__main__":
    import tkinter as tk

    class DemoCategory:
        def __init__(self, name, ledger):
            self.name = name
            self.ledger = ledger

    window = tk.Tk()
    window.title("Spending Chart Test")
    canvas = tk.Canvas(window, width=480, height=280, bg="white")
    canvas.pack()

    categories = [
        DemoCategory("Food", [
            {"amount": 5000.0, "description": "Pocket money"},
            {"amount": -1200.0, "description": "Groceries"},
            {"amount": -350.0, "description": "Lunch"},
        ]),
        DemoCategory("Transport", [
            {"amount": 2000.0, "description": "Monthly bus"},
            {"amount": -1200.0, "description": "Bus card"},
        ]),
        DemoCategory("Books", [
            {"amount": 1500.0, "description": "Gift"},
            {"amount": -2000.0, "description": "Textbooks"},
        ]),
    ]

    window.update_idletasks()
    draw_spend_chart(canvas, categories)
    window.mainloop()
