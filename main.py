"""BudgetWise - Personal Expense Tracker (multi-file version).

Module-by-module version: models.py, transactions.py, transfers.py,
chart.py, storage.py and main.py. The single-file version is budgetwise.py.
"""

import os
import tkinter as tk
from tkinter import font as tkfont, messagebox, ttk

from chart import draw_spend_chart
from models import Category
from storage import format_ledger_lines, load_data, save_data
from transactions import add_expense, add_income
from transfers import transfer_funds

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "budget_data.json")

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
