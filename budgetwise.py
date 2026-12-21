import json
import math
import os
import tkinter as tk
from tkinter import messagebox, ttk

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

class BudgetWiseApp:
    """Main Tkinter window for BudgetWise."""

    def __init__(self, root):
        self.root = root
        self.categories = []
        self._resize_job = None

        self.root.title("BudgetWise — Personal Expense Tracker")
        self.root.geometry("1060x700")
        self.root.minsize(960, 620)
        self.root.report_callback_exception = self._report_callback_error

        self._setup_style()
        self._build_ui()
        self.refresh_all()
        self.new_category_entry.focus_set()

    def _setup_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        self.root.configure(bg="#F4F6F9")
        style.configure(".", font=("Arial", 10))
        style.configure("TFrame", background="#F4F6F9")
        style.configure("TLabelframe", background="#F4F6F9")
        style.configure("TLabelframe.Label", background="#F4F6F9",
                        foreground="#1F3B57", font=("Arial", 10, "bold"))
        style.configure("TLabel", background="#F4F6F9", foreground="#222222")
        style.configure("Title.TLabel", font=("Arial", 16, "bold"), foreground="#1F3B57")
        style.configure("Total.TLabel", font=("Arial", 10, "bold"), foreground="#1F3B57")
        style.configure("TButton", padding=(8, 4))
        style.configure("Accent.TButton", font=("Arial", 10, "bold"),
                        foreground="#FFFFFF", background="#2E6DA4")
        style.map("Accent.TButton",
                  background=[("active", "#245782"), ("pressed", "#1D4668")],
                  foreground=[("disabled", "#E8EEF5")])

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        main = ttk.Frame(self.root, padding=8)
        main.grid(row=0, column=0, sticky="nsew")
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(2, weight=1)

        header = ttk.Frame(main)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        header.grid_columnconfigure(0, weight=1)
        ttk.Label(header, text="BudgetWise — Personal Expense Tracker",
                  style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(header, text="Help", command=self.show_help, width=8).grid(
            row=0, column=1, sticky="e")

        guide = tk.Label(
            main,
            text=("Category = a money box for one type of money (e.g., Food, Transport, Clothes).\n"
                  "How to use:  1) Type a name, click Create Category   2) Pick the category, enter Amount + Note, "
                  "click Add Income or Add Expense   3) Use Move Money to shift money between categories   4) Click Save Data."),
            bg="#E8F1FA", fg="#1F3B57", font=("Arial", 9), anchor="w", justify="left",
            padx=10, pady=4, wraplength=1000, highlightthickness=1,
            highlightbackground="#C7DBEF")
        guide.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 6))

        # ---------------- Left column: steps ----------------
        left = ttk.Frame(main)
        left.grid(row=2, column=0, sticky="nsew", padx=(0, 8))
        left.grid_columnconfigure(0, weight=1)

        # Step 1 — Create category
        cat_frame = ttk.LabelFrame(left, text="Step 1 — Create a Category (money box)", padding=8)
        cat_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        cat_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(cat_frame, text="Category name (e.g., Food, Transport):").grid(row=0, column=0, sticky="w")
        self.new_category_entry = ttk.Entry(cat_frame)
        self.new_category_entry.grid(row=1, column=0, sticky="ew", pady=(3, 6))
        ttk.Button(cat_frame, text="Create Category", command=self.add_category,
                   style="Accent.TButton").grid(row=2, column=0, sticky="ew")

        # Step 2 — Add income or expense
        tx_frame = ttk.LabelFrame(left, text="Step 2 — Add Income or Add Expense", padding=8)
        tx_frame.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        tx_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(tx_frame, text="Category (money box):").grid(row=0, column=0, sticky="w", pady=2)
        self.category_var = tk.StringVar()
        self.category_box = ttk.Combobox(tx_frame, textvariable=self.category_var,
                                         state="readonly", values=[])
        self.category_box.grid(row=0, column=1, sticky="ew", pady=2, padx=(6, 0))
        self.category_box.bind("<<ComboboxSelected>>", lambda _e: self.refresh_history())

        ttk.Label(tx_frame, text="Amount (Rs):").grid(row=1, column=0, sticky="w", pady=2)
        self.amount_entry = ttk.Entry(tx_frame)
        self.amount_entry.grid(row=1, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Label(tx_frame, text="Note (optional, e.g., Pocket money):").grid(
            row=2, column=0, sticky="w", pady=2)
        self.description_entry = ttk.Entry(tx_frame)
        self.description_entry.grid(row=2, column=1, sticky="ew", pady=2, padx=(6, 0))

        buttons = ttk.Frame(tx_frame)
        buttons.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        buttons.grid_columnconfigure(0, weight=1)
        buttons.grid_columnconfigure(1, weight=1)
        ttk.Button(buttons, text="Add Income", command=self.on_add_income,
                   style="Accent.TButton").grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(buttons, text="Add Expense", command=self.on_add_expense,
                   style="Accent.TButton").grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Step 3 — Transfers
        tr_frame = ttk.LabelFrame(left, text="Step 3 — Move Money Between Categories", padding=8)
        tr_frame.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        tr_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(tr_frame, text="From (money box):").grid(row=0, column=0, sticky="w", pady=2)
        self.from_var = tk.StringVar()
        self.from_box = ttk.Combobox(tr_frame, textvariable=self.from_var,
                                     state="readonly", values=[])
        self.from_box.grid(row=0, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Label(tr_frame, text="To (money box):").grid(row=1, column=0, sticky="w", pady=2)
        self.to_var = tk.StringVar()
        self.to_box = ttk.Combobox(tr_frame, textvariable=self.to_var,
                                   state="readonly", values=[])
        self.to_box.grid(row=1, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Label(tr_frame, text="Amount (Rs):").grid(row=2, column=0, sticky="w", pady=2)
        self.transfer_entry = ttk.Entry(tr_frame)
        self.transfer_entry.grid(row=2, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Button(tr_frame, text="Move Money", command=self.on_transfer,
                   style="Accent.TButton").grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        # Step 4 — Save / Load
        io_frame = ttk.LabelFrame(left, text="Step 4 — Save / Load Data", padding=8)
        io_frame.grid(row=3, column=0, sticky="ew")
        io_frame.grid_columnconfigure(0, weight=1)
        io_frame.grid_columnconfigure(1, weight=1)
        ttk.Button(io_frame, text="Save Data", command=self.on_save).grid(
            row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(io_frame, text="Load Data", command=self.on_load).grid(
            row=0, column=1, sticky="ew", padx=(4, 0))

        # ---------------- Right column: results ----------------
        right = ttk.Frame(main)
        right.grid(row=2, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        bal_frame = ttk.LabelFrame(right, text="Balances — all categories (money boxes)", padding=8)
        bal_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        bal_frame.grid_columnconfigure(0, weight=1)
        self.balance_list = tk.Listbox(bal_frame, height=4, activestyle="none",
                                       exportselection=False, font=("Arial", 10))
        self.balance_list.grid(row=0, column=0, sticky="ew")
        self.balance_scroll = ttk.Scrollbar(bal_frame, orient="vertical",
                                            command=self.balance_list.yview)
        self.balance_scroll.grid(row=0, column=1, sticky="ns")
        self.balance_list.configure(yscrollcommand=self.balance_scroll.set)
        self.total_var = tk.StringVar(value="Total balance: Rs 0.00")
        ttk.Label(bal_frame, textvariable=self.total_var,
                  style="Total.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))

        chart_frame = ttk.LabelFrame(right, text="Spending Dashboard", padding=8)
        chart_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 6))
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(0, weight=1)
        self.chart_canvas = tk.Canvas(chart_frame, width=480, height=230,
                                      bg="white", highlightthickness=1,
                                      highlightbackground="#CCCCCC")
        self.chart_canvas.grid(row=0, column=0, sticky="nsew")
        self.chart_canvas.bind("<Configure>", self._on_chart_resize)
        ttk.Label(
            chart_frame,
            text="Bars show where your expenses went: each category's share of total expenses. Moves/transfers are not counted.",
            font=("Arial", 8), foreground="#555555",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.history_frame = ttk.LabelFrame(right, text="Transaction History", padding=8)
        self.history_frame.grid(row=2, column=0, sticky="ew")
        self.history_frame.grid_columnconfigure(0, weight=1)
        self.history_text = tk.Text(self.history_frame, height=5, width=46, wrap="word",
                                    state="disabled", font=("Courier New", 10))
        self.history_text.grid(row=0, column=0, sticky="ew")
        self.history_scroll = ttk.Scrollbar(self.history_frame, orient="vertical",
                                            command=self.history_text.yview)
        self.history_scroll.grid(row=0, column=1, sticky="ns")
        self.history_text.configure(yscrollcommand=self.history_scroll.set)

    def show_help(self):
        messagebox.showinfo(
            "How to use BudgetWise",
            "1) Step 1: type a category name (e.g., Food) and click Create Category.\n\n"
            "2) Step 2: pick the category, enter Amount + Note, then click Add Income or Add Expense.\n\n"
            "3) Step 3: choose From and To categories and click Move Money to move money between boxes.\n\n"
            "4) Step 4: Save Data / Load Data (budget_data.json).\n\n"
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

    def refresh_balances(self):
        self.balance_list.delete(0, "end")
        if not self.categories:
            self.balance_list.insert("end", "No categories yet — create one in Step 1.")
            self.total_var.set("Total balance: Rs 0.00")
            return
        total = 0.0
        for category in self.categories:
            balance = category.get_balance()
            total += balance
            self.balance_list.insert("end", f"{category.name}:  Rs {balance:,.2f}")
        self.total_var.set(f"Total balance: Rs {total:,.2f}")

    def refresh_history(self):
        category = self.get_category(self.category_var.get())
        if category is None:
            self.history_frame.configure(text="Transaction History")
            lines = ["Select or create a category to see its history."]
        else:
            self.history_frame.configure(text=f"Transaction History — {category.name}")
            lines = [f"History — {category.name}"]
            lines += format_ledger_lines(category.ledger)

        self.history_text.configure(state="normal")
        self.history_text.delete("1.0", "end")
        self.history_text.insert("1.0", "\n".join(lines))
        self.history_text.configure(state="disabled")

    def refresh_all(self, prefer=None):
        self.refresh_categories(prefer=prefer)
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
