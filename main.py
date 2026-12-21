"""BudgetWise - Personal Expense Tracker (multi-file version).

Module-by-module version: models.py, transactions.py, transfers.py,
chart.py, storage.py and main.py. The single-file version is budgetwise.py.
"""

import os
import tkinter as tk
from tkinter import messagebox, ttk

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
