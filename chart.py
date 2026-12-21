"""BudgetWise - Module 4: Spending Dashboard.

Draws a vertical bar chart of spending percentages on a Tkinter Canvas.
The percentage calculation is adapted from my Budget App project.
"""

import tkinter.font as tkfont


def _spent_in(category):
    """Total money spent in a category (sum of negative ledger amounts)."""
    total = 0.0
    for item in getattr(category, "ledger", []):
        try:
            amount = float(item.get("amount", 0))
        except (AttributeError, TypeError, ValueError):
            continue
        if amount < 0 and not item.get("transfer", False):
            total += abs(amount)
    return total

def draw_spend_chart(canvas, categories):
    """Draw a clean spending bar chart for the given categories on `canvas`."""
    canvas.delete("all")

    width = canvas.winfo_width()
    height = canvas.winfo_height()
    if width <= 1:
        width = 520
    if height <= 1:
        height = 200

    try:
        families = set(tkfont.families(canvas))
        family = next(
            (f for f in ("Ubuntu", "Segoe UI", "DejaVu Sans", "Liberation Sans", "Arial") if f in families),
            "DejaVu Sans",
        )
    except Exception:
        family = "DejaVu Sans"

    items = []
    for category in categories or []:
        spent = _spent_in(category)
        if spent > 0:
            items.append((category, spent))
    total_spent = sum(spent for _, spent in items)

    if not items or total_spent <= 0:
        canvas.create_text(width / 2, height / 2, text="No expenses recorded yet",
                           font=(family, 10), fill="#94A3B8")
        return

    colors = ["#4F46E5", "#059669", "#F59E0B", "#E11D48", "#0EA5E9", "#8B5CF6", "#EC4899", "#14B8A6"]

    left, right, top, bottom = 44, 16, 22, 50
    chart_width = max(width - left - right, 40)
    chart_height = max(height - top - bottom, 40)

    for level in (0, 25, 50, 75, 100):
        y = top + chart_height * (1 - level / 100)
        canvas.create_line(left, y, left + chart_width, y, fill="#EEF2F7")
        canvas.create_text(left - 8, y, text=f"{level}%", anchor="e",
                           font=(family, 7), fill="#94A3B8")

    baseline = top + chart_height
    canvas.create_line(left, baseline, left + chart_width, baseline, fill="#CBD5E1")

    count = len(items)
    slot_width = chart_width / count
    bar_width = min(56, slot_width * 0.5)

    for index, (category, spent) in enumerate(items):
        percent = spent / total_spent * 100
        bar_height = max(chart_height * (percent / 100), 4)
        center_x = left + slot_width * (index + 0.5)
        x1 = center_x - bar_width / 2
        x2 = center_x + bar_width / 2
        y1 = baseline - bar_height

        canvas.create_rectangle(x1, y1, x2, baseline,
                                fill=colors[index % len(colors)], outline="")
        canvas.create_text(center_x, y1 - 8, text=f"{percent:.0f}%",
                           font=(family, 9, "bold"), fill="#0F172A")

        name = str(getattr(category, "name", "?"))
        label = name if len(name) <= 9 else name[:8] + "..."
        canvas.create_text(center_x, baseline + 13, text=label,
                           font=(family, 9, "bold"), fill="#334155")
        canvas.create_text(center_x, baseline + 27, text=f"Rs {spent:,.0f}",
                           font=(family, 8), fill="#94A3B8")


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
