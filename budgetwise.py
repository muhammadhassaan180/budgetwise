import json
import math
import os
import tkinter as tk
from tkinter import font as tkfont, messagebox, ttk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "budget_data.json")

# ======================================================================
# MODULE 1 — Category Management (Hassaan, 2026f-bse-125)
# ======================================================================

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

# ======================================================================
# MODULE 2 — Income & Expense Recording (Ali, 2026f-bse-109)
# Uses validate_amount() from Module 3 (shared input validation).
# ======================================================================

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

# ======================================================================
# MODULE 3 — Transfers & Input Validation (Hassaan, 2026f-bse-125)
# ======================================================================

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

# ======================================================================
# MODULE 4 — Spending Dashboard (Ayan, 2026f-bse-118)
# ======================================================================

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


# ======================================================================
# MODULE 5 — Transaction History & Persistence (Husain, 2026f-bse-310)
# ======================================================================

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

# ======================================================================
# GUI + INTEGRATION (Hassaan, 2026f-bse-125)
# ======================================================================

BG = "#F1F5F9"
CARD = "#FFFFFF"
BORDER = "#E2E8F0"
TEXT = "#0F172A"
MUTED = "#64748B"
PRIMARY = "#4F46E5"
PRIMARY_DARK = "#4338CA"
GREEN = "#059669"
GREEN_DARK = "#047857"
RED = "#E11D48"
RED_DARK = "#BE123C"
AMBER = "#D97706"
DARK_BAR = "#0F172A"
DARK_BTN = "#1E293B"
DARK_BTN_HOVER = "#334155"


class BudgetWiseApp:
    """Main Tkinter window for BudgetWise."""

    def __init__(self, root):
        self.root = root
        self.categories = []
        self._resize_job = None

        self.root.title("BudgetWise — Personal Expense Tracker")
        self.root.geometry("1120x700")
        self.root.minsize(1100, 660)
        self.root.report_callback_exception = self._report_callback_error

        self._setup_style()
        self._build_ui()
        self.refresh_all()
        self.new_category_entry.focus_set()

    def _setup_style(self):
        families = set(tkfont.families(self.root))
        self.font_family = next(
            (f for f in ("Ubuntu", "Segoe UI", "DejaVu Sans", "Liberation Sans", "Arial") if f in families),
            "DejaVu Sans",
        )
        self.root.configure(bg=BG)
        self.root.option_add("*TCombobox*Listbox.background", "#FFFFFF")
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#EEF2FF")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#1E1B4B")
        self.root.option_add("*TCombobox*Listbox.font", (self.font_family, 10))

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", font=(self.font_family, 10))
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=CARD, foreground=TEXT)

        style.configure("TEntry", fieldbackground="#FFFFFF", foreground=TEXT,
                        bordercolor="#CBD5E1", lightcolor="#CBD5E1", darkcolor="#CBD5E1",
                        insertcolor=TEXT, padding=3)
        style.map("TEntry",
                  bordercolor=[("focus", PRIMARY)],
                  lightcolor=[("focus", PRIMARY)],
                  darkcolor=[("focus", PRIMARY)])

        style.configure("TCombobox", fieldbackground="#FFFFFF", background="#FFFFFF",
                        foreground=TEXT, arrowcolor="#475569",
                        bordercolor="#CBD5E1", lightcolor="#CBD5E1", darkcolor="#CBD5E1",
                        padding=3)
        style.map("TCombobox",
                  fieldbackground=[("readonly", "#FFFFFF")],
                  foreground=[("readonly", TEXT)],
                  selectbackground=[("readonly", "#FFFFFF")],
                  selectforeground=[("readonly", TEXT)],
                  bordercolor=[("focus", PRIMARY)])

        style.configure("Modern.Treeview", background="#FFFFFF", fieldbackground="#FFFFFF",
                        foreground=TEXT, rowheight=28, borderwidth=0,
                        font=(self.font_family, 9))
        style.map("Modern.Treeview",
                  background=[("selected", "#EEF2FF")],
                  foreground=[("selected", "#1E1B4B")])
        style.configure("Modern.Treeview.Heading", background="#F8FAFC",
                        foreground=MUTED, font=(self.font_family, 8, "bold"),
                        relief="flat", borderwidth=0, padding=(6, 5))
        style.map("Modern.Treeview.Heading", background=[("active", "#F1F5F9")])

        style.configure("Vertical.TScrollbar", background="#CBD5E1", troughcolor="#F1F5F9",
                        bordercolor="#F1F5F9", arrowcolor="#64748B", relief="flat")

    # ------------------------------------------------------------------
    # Reusable UI helpers
    # ------------------------------------------------------------------
    def _label(self, parent, text, color="#475569", size=9, bold=False):
        weight = "bold" if bold else "normal"
        return tk.Label(parent, text=text, bg=CARD, fg=color,
                        font=(self.font_family, size, weight))

    def _flat_button(self, parent, text, command, bg, fg, hover_bg, padx=14, pady=6, size=9):
        button = tk.Button(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=hover_bg, activeforeground=fg,
            relief="flat", bd=0, highlightthickness=0, cursor="hand2",
            font=(self.font_family, size, "bold"), padx=padx, pady=pady,
        )
        button.bind("<Enter>", lambda _e: button.configure(bg=hover_bg))
        button.bind("<Leave>", lambda _e: button.configure(bg=bg))
        return button

    def _card(self, parent, title, subtitle=None):
        card = tk.Frame(parent, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER, highlightcolor=BORDER)
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        header = tk.Frame(card, bg=CARD)
        header.grid(row=0, column=0, sticky="ew", padx=14, pady=(8, 2))
        header.grid_columnconfigure(0, weight=1)
        title_label = tk.Label(header, text=title, bg=CARD, fg=TEXT,
                               font=(self.font_family, 11, "bold"))
        title_label.grid(row=0, column=0, sticky="w")
        if subtitle:
            tk.Label(header, text=subtitle, bg=CARD, fg=MUTED,
                     font=(self.font_family, 8)).grid(row=1, column=0, sticky="w", pady=(1, 0))

        body = tk.Frame(card, bg=CARD)
        body.grid(row=1, column=0, sticky="nsew", padx=14, pady=(2, 8))
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)
        return card, body, title_label

    def _stat_card(self, parent, title, accent):
        card = tk.Frame(parent, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER, highlightcolor=BORDER)
        card.grid_columnconfigure(0, weight=1)
        tk.Frame(card, bg=accent, height=4).grid(row=0, column=0, sticky="ew")
        tk.Label(card, text=title.upper(), bg=CARD, fg=MUTED,
                 font=(self.font_family, 8, "bold")).grid(
            row=1, column=0, sticky="w", padx=14, pady=(8, 0))
        var = tk.StringVar(value="Rs 0")
        tk.Label(card, textvariable=var, bg=CARD, fg=TEXT,
                 font=(self.font_family, 15, "bold")).grid(
            row=2, column=0, sticky="w", padx=14, pady=(1, 10))
        return card, var

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=16, pady=12)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        # ---------------- Top bar ----------------
        topbar = tk.Frame(main, bg=DARK_BAR, padx=16, pady=10)
        topbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        topbar.grid_columnconfigure(1, weight=1)

        logo = tk.Canvas(topbar, width=28, height=28, bg=DARK_BAR, highlightthickness=0)
        logo.grid(row=0, column=0, rowspan=2, padx=(0, 10))
        logo.create_oval(2, 2, 26, 26, fill=PRIMARY, outline="")
        logo.create_text(14, 14, text="B", fill="#FFFFFF", font=(self.font_family, 11, "bold"))

        tk.Label(topbar, text="BudgetWise", bg=DARK_BAR, fg="#FFFFFF",
                 font=(self.font_family, 16, "bold")).grid(row=0, column=1, sticky="w")
        tk.Label(topbar, text="Personal Expense Tracker", bg=DARK_BAR, fg="#94A3B8",
                 font=(self.font_family, 9)).grid(row=1, column=1, sticky="w")

        top_buttons = tk.Frame(topbar, bg=DARK_BAR)
        top_buttons.grid(row=0, column=2, rowspan=2, sticky="e")
        self._flat_button(top_buttons, "Save Data", self.on_save,
                          DARK_BTN, "#E2E8F0", DARK_BTN_HOVER).pack(side="left", padx=(0, 6))
        self._flat_button(top_buttons, "Load Data", self.on_load,
                          DARK_BTN, "#E2E8F0", DARK_BTN_HOVER).pack(side="left", padx=(0, 6))
        self._flat_button(top_buttons, "Help", self.show_help,
                          PRIMARY, "#FFFFFF", PRIMARY_DARK).pack(side="left")

        # ---------------- Summary cards ----------------
        stats = tk.Frame(main, bg=BG)
        stats.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        for col in range(4):
            stats.grid_columnconfigure(col, weight=1, uniform="stats")
        self.stat_vars = {}
        specs = [
            ("Total Balance", PRIMARY, "balance"),
            ("Income", GREEN, "income"),
            ("Expenses", RED, "expenses"),
            ("Savings Rate", AMBER, "saved"),
        ]
        for idx, (title, color, key) in enumerate(specs):
            card, var = self._stat_card(stats, title, color)
            card.grid(row=0, column=idx, sticky="ew", padx=(0, 10) if idx < 3 else 0)
            self.stat_vars[key] = var

        # ---------------- Content ----------------
        content = tk.Frame(main, bg=BG)
        content.grid(row=2, column=0, sticky="nsew")
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=0, minsize=350)
        content.grid_columnconfigure(1, weight=1)

        # Left column: forms
        left = tk.Frame(content, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.grid_columnconfigure(0, weight=1)

        # Step 1 — Create category
        card, body, _ = self._card(
            left, "Create a Category",
            "Step 1 · A category is a money box (e.g., Food, Transport, Clothes)")
        card.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        row = tk.Frame(body, bg=CARD)
        row.grid(row=0, column=0, sticky="ew")
        row.grid_columnconfigure(0, weight=1)
        self.new_category_entry = ttk.Entry(row)
        self.new_category_entry.grid(row=0, column=0, sticky="ew")
        self._flat_button(row, "Create", self.add_category,
                          PRIMARY, "#FFFFFF", PRIMARY_DARK).grid(row=0, column=1, padx=(8, 0))

        # Step 2 — Add income or expense
        card, body, _ = self._card(
            left, "Add Income / Expense",
            "Step 2 · Pick category, enter amount and note, then choose income or expense")
        card.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        body.grid_columnconfigure(1, weight=1)

        self._label(body, "Category").grid(row=0, column=0, sticky="w", pady=3)
        self.category_var = tk.StringVar()
        self.category_box = ttk.Combobox(body, textvariable=self.category_var,
                                         state="readonly", values=[])
        self.category_box.grid(row=0, column=1, sticky="ew", pady=3, padx=(10, 0))
        self.category_box.bind("<<ComboboxSelected>>", lambda _e: self.refresh_history())

        self._label(body, "Amount (Rs)").grid(row=1, column=0, sticky="w", pady=3)
        self.amount_entry = ttk.Entry(body)
        self.amount_entry.grid(row=1, column=1, sticky="ew", pady=3, padx=(10, 0))

        self._label(body, "Note").grid(row=2, column=0, sticky="w", pady=3)
        self.description_entry = ttk.Entry(body)
        self.description_entry.grid(row=2, column=1, sticky="ew", pady=3, padx=(10, 0))

        buttons = tk.Frame(body, bg=CARD)
        buttons.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        buttons.grid_columnconfigure(0, weight=1)
        buttons.grid_columnconfigure(1, weight=1)
        self._flat_button(buttons, "Add Income", self.on_add_income,
                          GREEN, "#FFFFFF", GREEN_DARK).grid(
            row=0, column=0, sticky="ew", padx=(0, 4))
        self._flat_button(buttons, "Add Expense", self.on_add_expense,
                          RED, "#FFFFFF", RED_DARK).grid(
            row=0, column=1, sticky="ew", padx=(4, 0))

        # Step 3 — Move money
        card, body, _ = self._card(
            left, "Move Money",
            "Step 3 · Shift money between boxes (not counted as an expense)")
        card.grid(row=2, column=0, sticky="ew")
        body.grid_columnconfigure(1, weight=1)

        self._label(body, "From").grid(row=0, column=0, sticky="w", pady=3)
        self.from_var = tk.StringVar()
        self.from_box = ttk.Combobox(body, textvariable=self.from_var,
                                     state="readonly", values=[])
        self.from_box.grid(row=0, column=1, sticky="ew", pady=3, padx=(10, 0))

        self._label(body, "To").grid(row=1, column=0, sticky="w", pady=3)
        self.to_var = tk.StringVar()
        self.to_box = ttk.Combobox(body, textvariable=self.to_var,
                                   state="readonly", values=[])
        self.to_box.grid(row=1, column=1, sticky="ew", pady=3, padx=(10, 0))

        self._label(body, "Amount (Rs)").grid(row=2, column=0, sticky="w", pady=3)
        self.transfer_entry = ttk.Entry(body)
        self.transfer_entry.grid(row=2, column=1, sticky="ew", pady=3, padx=(10, 0))

        self._flat_button(body, "Move Money", self.on_transfer,
                          DARK_BTN, "#FFFFFF", DARK_BTN_HOVER).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        # Right column: dashboard
        right = tk.Frame(content, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=0, minsize=235)
        right.grid_columnconfigure(1, weight=1)

        chart_card, chart_body, _ = self._card(
            right, "Spending Breakdown",
            "Where your expenses went — moves/transfers are not counted")
        chart_card.grid(row=0, column=0, columnspan=2, sticky="nsew", pady=(0, 8))
        self.chart_canvas = tk.Canvas(chart_body, height=200, bg="#FFFFFF",
                                      highlightthickness=0)
        self.chart_canvas.grid(row=0, column=0, sticky="nsew")
        self.chart_canvas.bind("<Configure>", self._on_chart_resize)

        bal_card, bal_body, _ = self._card(right, "Balances", None)
        bal_card.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        self.balance_tree = ttk.Treeview(
            bal_body, columns=("name", "balance"), show="headings",
            height=5, style="Modern.Treeview", selectmode="browse")
        self.balance_tree.heading("name", text="Category", anchor="w")
        self.balance_tree.heading("balance", text="Balance", anchor="e")
        self.balance_tree.column("name", width=105, anchor="w", stretch=True)
        self.balance_tree.column("balance", width=105, anchor="e", stretch=False)
        self.balance_tree.grid(row=0, column=0, sticky="nsew")
        bal_scroll = ttk.Scrollbar(bal_body, orient="vertical",
                                   command=self.balance_tree.yview)
        bal_scroll.grid(row=0, column=1, sticky="ns")
        self.balance_tree.configure(yscrollcommand=bal_scroll.set)
        self.balance_tree.tag_configure("empty", foreground="#94A3B8")

        hist_card, hist_body, hist_title = self._card(right, "Transaction History", None)
        self.history_title_label = hist_title
        hist_card.grid(row=1, column=1, sticky="nsew")
        self.history_tree = ttk.Treeview(
            hist_body, columns=("description", "amount"), show="headings",
            height=5, style="Modern.Treeview", selectmode="browse")
        self.history_tree.heading("description", text="Description", anchor="w")
        self.history_tree.heading("amount", text="Amount", anchor="e")
        self.history_tree.column("description", width=220, anchor="w", stretch=True)
        self.history_tree.column("amount", width=110, anchor="e", stretch=False)
        self.history_tree.tag_configure("income", foreground=GREEN)
        self.history_tree.tag_configure("expense", foreground=RED)
        self.history_tree.tag_configure("transfer", foreground=MUTED)
        self.history_tree.tag_configure("empty", foreground="#94A3B8")
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        hist_scroll = ttk.Scrollbar(hist_body, orient="vertical",
                                    command=self.history_tree.yview)
        hist_scroll.grid(row=0, column=1, sticky="ns")
        self.history_tree.configure(yscrollcommand=hist_scroll.set)

    def show_help(self):
        messagebox.showinfo(
            "How to use BudgetWise",
            "1) Step 1: type a category name (e.g., Food) and click Create.\n\n"
            "2) Step 2: pick the category, enter Amount + Note, then click Add Income or Add Expense.\n\n"
            "3) Step 3: choose From and To categories and click Move Money to move money between boxes.\n\n"
            "Save Data / Load Data (top right) stores everything in budget_data.json.\n\n"
            "What is a category? It is a money box for one type of money, e.g., Food, Transport, Clothes.\n\n"
            "The chart shows each category's share of total expenses (moves/transfers are not counted).",
            parent=self.root,
        )

    def _on_chart_resize(self, _event=None):
        if self._resize_job is not None:
            try:
                self.root.after_cancel(self._resize_job)
            except tk.TclError:
                pass
        self._resize_job = self.root.after(120, self._redraw_chart)

    def _redraw_chart(self):
        self._resize_job = None
        draw_spend_chart(self.chart_canvas, self.categories)

    def _report_callback_error(self, exc_type, exc_value, _exc_tb):
        """Show unexpected errors as a dialog instead of a console traceback."""
        messagebox.showerror(
            "Unexpected Error",
            f"{exc_type.__name__}: {exc_value}",
            parent=self.root,
        )

    # ------------------------------------------------------------------
    # Data helpers
    # ------------------------------------------------------------------
    def get_category(self, name):
        for category in self.categories:
            if category.name == name:
                return category
        return None

    def _check_category(self, variable, label):
        name = variable.get().strip()
        category = self.get_category(name)
        if category is None:
            messagebox.showwarning(
                "No Category",
                f"Select a {label} category first (or create a category in Step 1).",
                parent=self.root,
            )
            return None
        return category

    def _set_combo_values(self, variable, names, prefer=None):
        if prefer in names:
            variable.set(prefer)
        elif variable.get() in names:
            variable.set(variable.get())
        elif names:
            variable.set(names[0])
        else:
            variable.set("")

    def refresh_categories(self, prefer=None):
        names = [category.name for category in self.categories]
        self._set_combo_values(self.category_var, names, prefer=prefer)
        self.category_box.configure(values=names)

        self.from_box.configure(values=names)
        self.to_box.configure(values=names)
        if self.from_var.get() not in names:
            self.from_var.set(names[0] if names else "")
        if self.to_var.get() not in names:
            self.to_var.set(names[1] if len(names) > 1 else (names[0] if names else ""))
        if len(names) > 1 and self.from_var.get() == self.to_var.get():
            current_from = self.from_var.get()
            for name in names:
                if name != current_from:
                    self.to_var.set(name)
                    break

    def refresh_summary(self):
        total_balance = sum(category.get_balance() for category in self.categories)
        income = 0.0
        expenses = 0.0
        for category in self.categories:
            for item in category.ledger:
                if item.get("transfer"):
                    continue
                try:
                    amount = float(item.get("amount", 0))
                except (TypeError, ValueError):
                    continue
                if amount > 0:
                    income += amount
                elif amount < 0:
                    expenses += abs(amount)

        self.stat_vars["balance"].set(f"Rs {total_balance:,.0f}")
        self.stat_vars["income"].set(f"Rs {income:,.0f}")
        self.stat_vars["expenses"].set(f"Rs {expenses:,.0f}")
        if income > 0:
            rate = (income - expenses) / income * 100
            self.stat_vars["saved"].set(f"{rate:.0f}%")
        else:
            self.stat_vars["saved"].set("—")

    def refresh_balances(self):
        for item in self.balance_tree.get_children():
            self.balance_tree.delete(item)
        if not self.categories:
            self.balance_tree.insert("", "end",
                                     values=("No categories yet", "Rs 0.00"),
                                     tags=("empty",))
            return
        for category in self.categories:
            self.balance_tree.insert(
                "", "end",
                values=(category.name, f"Rs {category.get_balance():,.2f}"))

    def refresh_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        category = self.get_category(self.category_var.get())
        if category is None:
            self.history_title_label.configure(text="Transaction History")
            self.history_tree.insert("", "end",
                                     values=("Select or create a category to see its history", ""),
                                     tags=("empty",))
            return

        self.history_title_label.configure(text=f"Transaction History — {category.name}")
        if not category.ledger:
            self.history_tree.insert("", "end",
                                     values=("No transactions yet", ""),
                                     tags=("empty",))
            return

        for item in category.ledger:
            amount = float(item.get("amount", 0))
            description = str(item.get("description", ""))
            sign = "+" if amount > 0 else ("-" if amount < 0 else "")
            amount_text = f"{sign}Rs {abs(amount):,.2f}"
            if item.get("transfer"):
                tag = "transfer"
            elif amount >= 0:
                tag = "income"
            else:
                tag = "expense"
            self.history_tree.insert("", "end",
                                     values=(description, amount_text), tags=(tag,))

    def refresh_all(self, prefer=None):
        self.refresh_categories(prefer=prefer)
        self.refresh_summary()
        self.refresh_balances()
        self.refresh_history()
        self.chart_canvas.update_idletasks()
        draw_spend_chart(self.chart_canvas, self.categories)

    # ------------------------------------------------------------------
    # Button handlers
    # ------------------------------------------------------------------
    def add_category(self):
        name = self.new_category_entry.get().strip()
        if not name:
            messagebox.showwarning("Category Name Needed",
                                   "Type a category name first (for example Food).",
                                   parent=self.root)
            return
        if any(category.name.lower() == name.lower() for category in self.categories):
            messagebox.showwarning("Duplicate Category",
                                   f"A category named '{name}' already exists.",
                                   parent=self.root)
            return
        self.categories.append(Category(name))
        self.new_category_entry.delete(0, "end")
        self.refresh_all(prefer=name)

    def on_add_income(self):
        category = self._check_category(self.category_var, "budget")
        if category is None:
            return
        ok, message = add_income(category, self.amount_entry.get(),
                                 self.description_entry.get())
        if ok:
            self.amount_entry.delete(0, "end")
            self.description_entry.delete(0, "end")
            self.refresh_all(prefer=category.name)
            messagebox.showinfo("Income Added", message, parent=self.root)
        else:
            messagebox.showwarning("Input Error", message, parent=self.root)

    def on_add_expense(self):
        category = self._check_category(self.category_var, "budget")
        if category is None:
            return
        ok, message = add_expense(category, self.amount_entry.get(),
                                  self.description_entry.get())
        if ok:
            self.amount_entry.delete(0, "end")
            self.description_entry.delete(0, "end")
            self.refresh_all(prefer=category.name)
            messagebox.showinfo("Expense Added", message, parent=self.root)
        else:
            messagebox.showwarning("Input Error", message, parent=self.root)

    def on_transfer(self):
        from_category = self._check_category(self.from_var, "source")
        if from_category is None:
            return
        to_category = self._check_category(self.to_var, "destination")
        if to_category is None:
            return

        ok, message = transfer_funds(from_category, to_category,
                                     self.transfer_entry.get())
        if ok:
            self.transfer_entry.delete(0, "end")
            self.refresh_all(prefer=from_category.name)
            messagebox.showinfo("Money Moved", message, parent=self.root)
        else:
            messagebox.showwarning("Move Failed", message, parent=self.root)

    def on_save(self):
        data = [{"name": category.name, "ledger": category.ledger}
                for category in self.categories]
        if save_data(DATA_FILE, data):
            messagebox.showinfo("Saved", f"Data saved to {DATA_FILE}.", parent=self.root)
        else:
            messagebox.showerror("Save Failed",
                                 f"Could not write {DATA_FILE}.", parent=self.root)

    def on_load(self):
        rows = load_data(DATA_FILE)
        if not rows:
            messagebox.showwarning("No Data",
                                   f"No saved data found in {DATA_FILE}.",
                                   parent=self.root)
            return

        loaded = []
        for row in rows:
            category = Category(row["name"])
            category.ledger = [
                {"amount": float(item["amount"]),
                 "description": str(item.get("description", "")),
                 "transfer": item.get("transfer") is True}
                for item in row["ledger"]
            ]
            loaded.append(category)

        self.categories = loaded
        self.refresh_all(prefer=loaded[0].name)
        messagebox.showinfo("Loaded", f"Loaded {len(loaded)} categories from {DATA_FILE}.",
                            parent=self.root)


def main():
    root = tk.Tk()
    BudgetWiseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
