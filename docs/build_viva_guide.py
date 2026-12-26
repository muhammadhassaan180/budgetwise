"""Build the BudgetWise Code & Viva Guide HTML (print to PDF with headless Chrome).

Usage:
    python3 docs/build_viva_guide.py
    google-chrome --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer \
      --print-to-pdf=docs/BudgetWise_Viva_Guide.pdf \
      file:///tmp/budgetwise_viva_guide.html
"""
import html

def esc(s):
    return html.escape(s.strip('\n'))

def code(s):
    return f'<pre>{html.escape(s.strip("\n"))}</pre>'

def table(headers, rows, widths=None):
    out = ['<table>']
    if widths:
        out.append('<colgroup>' + ''.join(f'<col style="width:{w}">' for w in widths) + '</colgroup>')
    out.append('<thead><tr>' + ''.join(f'<th>{h}</th>' for h in headers) + '</tr></thead><tbody>')
    for row in rows:
        out.append('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>')
    out.append('</tbody></table>')
    return '\n'.join(out)

CSS = r"""
@page { size: A4; margin: 12mm 13mm 13mm 13mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Ubuntu', 'DejaVu Sans', sans-serif; color: #1e293b; font-size: 9.4pt; line-height: 1.42; margin: 0; }
h1 { font-size: 24pt; color: #0f172a; margin: 0 0 6px; line-height: 1.15; }
h2 { font-size: 15pt; color: #1e1b4b; margin: 0 0 6px; padding-bottom: 4px; border-bottom: 2px solid #e2e8f0; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #4338ca; margin: 11px 0 3px; page-break-after: avoid; }
h4 { font-size: 10pt; color: #0f172a; margin: 8px 0 2px; page-break-after: avoid; }
p { margin: 3px 0 6px; }
ul, ol { margin: 4px 0 8px 18px; padding: 0; }
li { margin: 2px 0; }
code { font-family: 'Ubuntu Mono', 'DejaVu Sans Mono', monospace; font-size: 8.8pt; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; color: #be123c; }
pre { font-family: 'Ubuntu Mono', 'DejaVu Sans Mono', monospace; font-size: 7.8pt; line-height: 1.33; background: #f8fafc; border: 1px solid #e2e8f0; border-left: 4px solid #4f46e5; border-radius: 6px; padding: 8px 10px; margin: 5px 0 9px; white-space: pre-wrap; color: #0f172a; }
pre code { background: none; padding: 0; color: #0f172a; font-size: 7.8pt; }
table { width: 100%; border-collapse: collapse; margin: 5px 0 9px; font-size: 8.6pt; }
th { background: #1e1b4b; color: #ffffff; text-align: left; padding: 4px 6px; font-size: 8.4pt; }
td { padding: 3px 6px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
tr { page-break-inside: avoid; }
tr:nth-child(even) td { background: #f8fafc; }
.callout { background: #eef2ff; border-left: 4px solid #4f46e5; padding: 6px 10px; border-radius: 6px; margin: 6px 0; page-break-inside: avoid; }
.callout.good { background: #ecfdf5; border-left-color: #059669; }
.callout.warn { background: #fff7ed; border-left-color: #f59e0b; }
.callout.rose { background: #fff1f2; border-left-color: #e11d48; }
.small { font-size: 8.8pt; color: #64748b; }
.tag { display: inline-block; background: #e0e7ff; color: #3730a3; border-radius: 10px; padding: 1px 8px; font-size: 8pt; font-weight: bold; margin-right: 4px; }
.newpage { page-break-before: always; }
.avoid { page-break-inside: avoid; }
.cover { min-height: 252mm; display: flex; flex-direction: column; justify-content: space-between; }
.cover-top { padding-top: 10mm; }
.logo { width: 54px; height: 54px; border-radius: 50%; background: #4f46e5; color: white; font-weight: bold; font-size: 24px; display: flex; align-items: center; justify-content: center; margin-bottom: 14px; }
.cover h1 { font-size: 32pt; margin-bottom: 4px; }
.cover .sub { font-size: 16pt; color: #4338ca; font-weight: bold; margin-bottom: 10px; }
.cover .desc { font-size: 11pt; color: #475569; max-width: 150mm; }
.cover .band { height: 7px; background: linear-gradient(90deg, #4f46e5, #059669, #f59e0b, #e11d48); border-radius: 4px; margin: 14px 0 0; }
.meta { margin-top: 8mm; border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px 14px; background: #f8fafc; font-size: 10pt; }
.meta table { margin: 0; font-size: 10pt; }
.meta td { border: none; padding: 3px 4px; background: transparent !important; }
.meta td:first-child { color: #64748b; width: 42mm; }
.cover-foot { color: #64748b; font-size: 9pt; border-top: 1px solid #e2e8f0; padding-top: 8px; }
.grid2 { display: flex; gap: 12px; }
.grid2 > div { flex: 1; }
.card { border: 1px solid #e2e8f0; border-radius: 8px; padding: 7px 10px; background: #ffffff; margin-bottom: 7px; page-break-inside: avoid; }
.card h4 { margin-top: 0; color: #1e1b4b; }
.statrow { display: flex; gap: 8px; margin: 6px 0; page-break-inside: avoid; }
.stat { flex: 1; border: 1px solid #e2e8f0; border-top: 4px solid #4f46e5; border-radius: 6px; padding: 6px 9px; background: #ffffff; }
.stat .lbl { font-size: 7.5pt; color: #64748b; font-weight: bold; letter-spacing: .3px; }
.stat .val { font-size: 14pt; font-weight: bold; color: #0f172a; }
.diagram { border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px; background: #f8fafc; margin: 5px 0 8px; page-break-inside: avoid; }
.dbox { border: 1px solid #cbd5e1; border-radius: 6px; background: #ffffff; padding: 6px 8px; font-size: 8.6pt; text-align: center; }
.dbox b { color: #1e1b4b; }
.drow { display: flex; gap: 6px; align-items: stretch; margin: 5px 0; }
.drow > * { flex: 1; }
.arrow { text-align: center; color: #4f46e5; font-weight: bold; font-size: 11pt; margin: 2px 0; }
.qa { margin: 5px 0 6px; padding: 5px 8px; border: 1px solid #e2e8f0; border-radius: 6px; background: #ffffff; page-break-inside: avoid; }
.qa .q { font-weight: bold; color: #1e1b4b; }
.qa .a { margin-top: 2px; }
.qnum { display: inline-block; background: #4f46e5; color: white; border-radius: 50%; width: 18px; height: 18px; text-align: center; line-height: 18px; font-size: 8pt; font-weight: bold; margin-right: 4px; }
.toc td { border-bottom: 1px dashed #e2e8f0; background: transparent !important; }
.toc .n { width: 10mm; color: #4f46e5; font-weight: bold; }
"""

parts = []
parts.append(f"<!doctype html><html><head><meta charset='utf-8'><title>BudgetWise — Code &amp; Viva Guide</title><style>{CSS}</style></head><body>")

# ---------------- COVER ----------------
parts.append("""
<div class='cover'>
  <div class='cover-top'>
    <div class='logo'>B</div>
    <h1>BudgetWise</h1>
    <div class='sub'>Personal Expense Tracker</div>
    <div class='desc'>Code &amp; Viva Guide — a beginner-friendly explanation of the app, every module, the calculations, and how to answer questions in the viva.</div>
    <div class='desc' style='margin-top:10px;font-size:9.5pt;color:#64748b'><b>Inside:</b> 1-page cheat sheet · App &amp; UI guide · Architecture · Full code walkthrough · Demo calculation check · 25 viva Q&amp;A · Speaking notes for each member · Glossary &amp; checklist</div>
    <div class='band'></div>
  </div>
  <div class='meta'>
    <table>
      <tr><td>Course</td><td><b>Programming Fundamentals (SWE-102L)</b></td></tr>
      <tr><td>Section / Lab</td><td>Section C · Lab Instructor: Mahnoor Khan</td></tr>
      <tr><td>Project</td><td>BudgetWise — Personal Expense Tracker (Python + Tkinter GUI)</td></tr>
      <tr><td>Group Leader</td><td><b>Muhammad Hassaan</b> — 2026f-bse-125</td></tr>
      <tr><td>Group Members</td><td>Ali — 2026f-bse-109 &nbsp;·&nbsp; Ayan — 2026f-bse-118 &nbsp;·&nbsp; Husain — 2026f-bse-310</td></tr>
      <tr><td>Technology</td><td>Python 3.12 · Tkinter / ttk · JSON (standard library only)</td></tr>
    </table>
  </div>
  <div class='cover-foot'>
    Read the <b>1-page cheat sheet</b> first (page 2). Every section is written in simple English — no prior coding knowledge is assumed.
  </div>
</div>
""")

# ---------------- CHEAT SHEET ----------------
parts.append("""
<div class='newpage'></div>
<h2>Read this first — 1-page cheat sheet</h2>
<p><b>BudgetWise in one sentence:</b> a desktop expense tracker written in Python with a Tkinter GUI where you create money boxes (categories), add income, add expenses, move money between boxes, and see live balances, summary cards, a spending chart and transaction history. Everything is stored in <code>budget_data.json</code> when you click <b>Save Data</b>.</p>

<div class='statrow'>
  <div class='stat' style='border-top-color:#4f46e5'><div class='lbl'>TOTAL BALANCE</div><div class='val'>Rs 15,000</div></div>
  <div class='stat' style='border-top-color:#059669'><div class='lbl'>INCOME</div><div class='val'>Rs 35,000</div></div>
  <div class='stat' style='border-top-color:#e11d48'><div class='lbl'>EXPENSES</div><div class='val'>Rs 20,000</div></div>
  <div class='stat' style='border-top-color:#d97706'><div class='lbl'>SAVINGS RATE</div><div class='val'>43%</div></div>
</div>

<div class='grid2'>
  <div class='card'>
    <h4>The 5 ideas behind the app</h4>
    <ol>
      <li><b>Category = money box.</b> Each category (Wallet, Food, Transport, Education, Clothes, Entertainment) has a name, a ledger list and a balance.</li>
      <li><b>Ledger entry = one dictionary</b> <code>{"amount": float, "description": str, "transfer": bool}</code>. Positive amount = money in; negative amount = money out.</li>
      <li><b>Balance</b> = sum of all ledger amounts in that category (rounded to 2 decimals).</li>
      <li><b>Transfers are special:</b> both entries are marked <code>transfer=True</code>. They move money between boxes, so they are <b>not</b> counted as Income, Expenses or chart spending.</li>
      <li><b>Validation</b> happens before any money moves: <code>validate_amount</code> returns <code>(True, amount)</code> or <code>(False, error message)</code>.</li>
    </ol>
  </div>
  <div class='card'>
    <h4>The key formulas you must know</h4>
    <p><b>Balance:</b> <code>sum(item["amount"] for item in ledger)</code></p>
    <p><b>Income / Expenses:</b> sum of positive / negative amounts where <code>transfer</code> is False (expenses use <code>abs</code>).</p>
    <p><b>Savings Rate:</b> <code>(Income − Expenses) ÷ Income × 100</code></p>
    <p><b>Chart share:</b> <code>category spent ÷ total expenses × 100</code> — only categories with spending &gt; 0 are drawn.</p>
  </div>
</div>

<div class='callout good'>
<b>Say this in the viva:</b> “A category is simply a money box. <i>Add Income</i> puts money into the selected box, <i>Add Expense</i> takes money out, and <i>Move Money</i> shifts money between two boxes without changing total balance. The chart shows where my expenses went — transfers are not counted.”
</div>

<div class='grid2'>
  <div>
    <h4>Demo data (click <i>Load Data</i>)</h4>
    <table>
      <thead><tr><th>Category</th><th>Balance</th><th>Spent</th><th>Chart</th></tr></thead>
      <tbody>
        <tr><td>Wallet</td><td>Rs 8,000</td><td>Rs 0</td><td>—</td></tr>
        <tr><td>Food</td><td>Rs 2,000</td><td>Rs 8,000</td><td>40%</td></tr>
        <tr><td>Education</td><td>Rs 1,500</td><td>Rs 4,000</td><td>20%</td></tr>
        <tr><td>Clothes</td><td>Rs 1,000</td><td>Rs 3,000</td><td>15%</td></tr>
        <tr><td>Transport</td><td>Rs 1,400</td><td>Rs 2,600</td><td>13%</td></tr>
        <tr><td>Entertainment</td><td>Rs 1,100</td><td>Rs 2,400</td><td>12%</td></tr>
      </tbody>
    </table>
  </div>
  <div>
    <h4>File map (single file: <code>budgetwise.py</code>)</h4>
    <table>
      <thead><tr><th>Module</th><th>Main code</th><th>Owner</th></tr></thead>
      <tbody>
        <tr><td>1</td><td><code>Category</code> class</td><td>Hassaan</td></tr>
        <tr><td>2</td><td><code>add_income</code>, <code>add_expense</code></td><td>Ali</td></tr>
        <tr><td>3</td><td><code>validate_amount</code>, <code>transfer_funds</code></td><td>Hassaan</td></tr>
        <tr><td>4</td><td><code>_spent_in</code>, <code>draw_spend_chart</code></td><td>Ayan</td></tr>
        <tr><td>5</td><td><code>save_data</code>, <code>load_data</code></td><td>Husain</td></tr>
        <tr><td>GUI</td><td><code>BudgetWiseApp</code> + <code>main()</code></td><td>Hassaan</td></tr>
      </tbody>
    </table>
    <p class='small'>Multi-file version: <code>models.py</code>, <code>transactions.py</code>, <code>transfers.py</code>, <code>chart.py</code>, <code>storage.py</code>, <code>main.py</code> — same logic, one file per module.</p>
  </div>
</div>


""")

# ---------------- SECTION 1 ----------------
parts.append("""
<div class='newpage'></div>
<h2>1. App overview, UI guide and demo flow</h2>

<h3>1.1 What problem does BudgetWise solve?</h3>
<p>Students receive pocket money or a monthly allowance and spend it on food, transport, books, clothes and entertainment. BudgetWise keeps that money organised in labelled boxes (categories), records every transaction, and shows where the money went through summary cards, a bar chart and a history table. Data is saved locally; use <b>Load Data</b> next time.</p>

<h3>1.2 The UI at a glance</h3>
<div class='diagram'>
  <div class='dbox' style='background:#0f172a;color:#e2e8f0;border-color:#0f172a'><b style='color:#fff'>Top bar</b> — BudgetWise brand &nbsp;|&nbsp; Save Data &nbsp;|&nbsp; Load Data &nbsp;|&nbsp; Help</div>
  <div class='drow'>
    <div class='dbox' style='border-top:4px solid #4f46e5'><b>Total Balance</b><br>Rs 15,000</div>
    <div class='dbox' style='border-top:4px solid #059669'><b>Income</b><br>Rs 35,000</div>
    <div class='dbox' style='border-top:4px solid #e11d48'><b>Expenses</b><br>Rs 20,000</div>
    <div class='dbox' style='border-top:4px solid #d97706'><b>Savings Rate</b><br>43%</div>
  </div>
  <div class='drow'>
    <div style='flex:0 0 33%'>
      <div class='dbox' style='text-align:left'><b>Step 1 — Create a Category</b><br>type name + <i>Create</i></div>
      <div class='dbox' style='text-align:left;margin-top:5px'><b>Step 2 — Add Income / Expense</b><br>Category · Amount · Note · green/red buttons</div>
      <div class='dbox' style='text-align:left;margin-top:5px'><b>Step 3 — Move Money</b><br>From · To · Amount · <i>Move Money</i></div>
    </div>
    <div style='flex:1'>
      <div class='dbox'><b>Spending Breakdown</b><br>bar chart of expenses by category</div>
      <div class='drow'>
        <div class='dbox'><b>Balances</b><br>table of all categories</div>
        <div class='dbox'><b>Transaction History</b><br>ledger of selected category<br><span style='color:#059669'>green + income</span> · <span style='color:#e11d48'>red − expense</span> · <span style='color:#64748b'>grey transfer</span></div>
      </div>
    </div>
  </div>
</div>

<h3>1.3 Simple words for every part</h3>
<table>
  <thead><tr><th style='width:28%'>Part</th><th>What it means / what it does</th></tr></thead>
  <tbody>
    <tr><td><b>Category (money box)</b></td><td>A labelled box for one type of money, e.g. Food, Transport, Clothes. It has its own balance and transaction history. “Wallet” is used as the starting source box: add your allowance there, then move money to other boxes.</td></tr>
    <tr><td><b>Add Income</b></td><td>Money going <b>into</b> the selected box (monthly allowance, freelance project). Adds a positive amount to the ledger.</td></tr>
    <tr><td><b>Add Expense</b></td><td>Money going <b>out of</b> the selected box (groceries, bus pass, books). Adds a negative amount; blocked if balance is too low.</td></tr>
    <tr><td><b>Move Money</b></td><td>Moves your own money from one box to another. Adds a negative entry with <code>transfer=True</code> in the From box and a positive entry with <code>transfer=True</code> in the To box. Total balance stays the same.</td></tr>
    <tr><td><b>Summary cards</b></td><td>Total Balance = sum of all category balances. Income = positive non-transfer amounts. Expenses = absolute value of negative non-transfer amounts. Savings Rate = (Income − Expenses) ÷ Income × 100.</td></tr>
    <tr><td><b>Spending Breakdown</b></td><td>Bar chart: for each category with expenses, share = category spent ÷ total expenses × 100. Categories with zero spending (like Wallet) are hidden. Transfers are excluded.</td></tr>
    <tr><td><b>Balances table</b></td><td>All categories and their current balances. Scrollable if there are many categories.</td></tr>
    <tr><td><b>Transaction History</b></td><td>Ledger of the category selected in Step 2. Income shown green with “+”, expenses red with “−”, transfers grey. Scrollable.</td></tr>
    <tr><td><b>Save Data / Load Data</b></td><td>Writes / reads <code>budget_data.json</code> located next to <code>budgetwise.py</code>.</td></tr>
    <tr><td><b>Help</b></td><td>Shows a popup with the 3-step guide and the definition of a category.</td></tr>
  </tbody>
</table>

<h3>1.4 Demo flow — what to click and what to expect</h3>
<table>
  <thead><tr><th style='width:8%'>Step</th><th style='width:42%'>Action</th><th>Expected result</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Open <code>budgetwise.py</code> in VS Code → click <b>Run</b>.</td><td>Modern BudgetWise window opens; Balance, Income and Expenses show Rs 0 (Savings Rate shows “—”); chart says “No expenses recorded yet”.</td></tr>
    <tr><td>2</td><td>Click <b>Load Data</b> (top right).</td><td>6 categories load: Wallet, Food, Transport, Education, Clothes, Entertainment. Cards show Total Balance Rs 15,000 · Income Rs 35,000 · Expenses Rs 20,000 · Savings Rate 43%. Chart shows 5 bars (Food 40%, Transport 13%, Education 20%, Clothes 15%, Entertainment 12%).</td></tr>
    <tr><td>3</td><td>In Step 2 choose <b>Food</b> from the Category dropdown.</td><td>History title becomes “Transaction History — Food”; rows show Transfer from Wallet (+Rs 10,000), groceries, canteen, etc.</td></tr>
    <tr><td>4</td><td>Step 2: Category <b>Food</b>, Amount <code>250</code>, Note <code>Coffee with friends</code> → click <b>Add Expense</b>.</td><td>Success dialog “Expense of Rs 250.00 recorded in Food.” Food balance becomes Rs 1,750; Expenses card becomes Rs 20,250; history gets a new red row.</td></tr>
    <tr><td>5</td><td>Try invalid input: Amount <code>abc</code> or <code>999999</code> → <b>Add Expense</b>.</td><td>Warning dialog appears (“Enter a valid amount greater than 0.” or “Insufficient funds…”); app does not crash and balance does not change.</td></tr>
    <tr><td>6</td><td>Step 3: From <b>Wallet</b>, To <b>Food</b>, Amount <code>500</code> → click <b>Move Money</b>.</td><td>Wallet balance −500, Food balance +500; Total Balance and chart do not change because moving money is not an expense.</td></tr>
    <tr><td>7</td><td>Click <b>Save Data</b>, close the window, run again, click <b>Load Data</b>.</td><td>All categories, balances, history and chart come back from <code>budget_data.json</code>.</td></tr>
    <tr><td>8</td><td>Click <b>Help</b>.</td><td>Popup shows the 3-step guide and the meaning of a category.</td></tr>
  </tbody>
</table>

<div class='callout warn'><b>Remember:</b> the app does not auto-load on launch. You must click <b>Load Data</b> to see saved data. If you are on another PC, copy <code>budget_data.json</code> into the same folder as <code>budgetwise.py</code>.</div>
""")

# ---------------- SECTION 2 ----------------
parts.append("""
<h2>2. Architecture, files and data model</h2>

<h3>2.1 How the pieces fit together</h3>
<div class='diagram'>
  <div class='drow'>
    <div class='dbox' style='flex:0 0 24%'><b>User</b><br>clicks buttons<br>types amounts</div>
    <div class='dbox' style='flex:1'><b>BudgetWiseApp (GUI)</b><br><code>_build_ui</code> · <code>refresh_all</code> · handlers: <code>on_add_income</code>, <code>on_add_expense</code>, <code>on_transfer</code>, <code>on_save</code>, <code>on_load</code></div>
    <div class='dbox' style='flex:1'><b>Logic functions</b><br><code>validate_amount</code> · <code>add_income</code> · <code>add_expense</code> · <code>transfer_funds</code> · <code>_spent_in</code></div>
    <div class='dbox' style='flex:0 0 24%'><b>Category objects</b><br><code>name</code><br><code>ledger = [dict, …]</code><br><code>get_balance()</code></div>
  </div>
  <div class='arrow'>↓ &nbsp; after every change, refresh_all() updates the screen &nbsp; ↓</div>
  <div class='drow'>
    <div class='dbox'><b>Summary cards</b><br>balance, income, expenses, savings %</div>
    <div class='dbox'><b>Balances table</b><br>all categories</div>
    <div class='dbox'><b>History table</b><br>selected category ledger</div>
    <div class='dbox'><b>Spending chart</b><br>Canvas bars</div>
    <div class='dbox'><b>JSON file</b><br><code>save_data</code> / <code>load_data</code></div>
  </div>
</div>

<h3>2.2 Files in the project</h3>
<table>
  <thead><tr><th>File</th><th>What is inside</th><th>Module / Owner</th></tr></thead>
  <tbody>
    <tr><td><b><code>budgetwise.py</code></b></td><td><b>Complete app in one file</b> — sections in order: Module 1 → 2 → 3 → 4 → 5 → GUI. This is the file you run in VS Code.</td><td>All modules</td></tr>
    <tr><td><code>models.py</code></td><td><code>Category</code> class: deposit, withdraw, check_funds, get_balance.</td><td>Module 1 — Hassaan (125)</td></tr>
    <tr><td><code>transactions.py</code></td><td><code>add_income</code>, <code>add_expense</code>; imports shared <code>validate_amount</code>.</td><td>Module 2 — Ali (109)</td></tr>
    <tr><td><code>transfers.py</code></td><td><code>validate_amount</code>, <code>transfer_funds</code>.</td><td>Module 3 — Hassaan (125)</td></tr>
    <tr><td><code>chart.py</code></td><td><code>_spent_in</code>, <code>draw_spend_chart(canvas, categories)</code>.</td><td>Module 4 — Ayan (118)</td></tr>
    <tr><td><code>storage.py</code></td><td><code>save_data</code>, <code>load_data</code>, <code>format_ledger_lines</code>.</td><td>Module 5 — Husain (310)</td></tr>
    <tr><td><code>main.py</code></td><td><code>BudgetWiseApp</code> GUI + integration for the multi-file version.</td><td>GUI — Hassaan (125)</td></tr>
    <tr><td><code>budget_data.json</code></td><td>Saved demo data (6 categories, 33 ledger entries: 23 income/expense + 10 transfers). Loaded by <b>Load Data</b>.</td><td>Data file</td></tr>
    <tr><td><code>README.md</code></td><td>Short user manual and demo steps.</td><td>Documentation</td></tr>
  </tbody>
</table>

<h3>2.3 The data model — what a category looks like in memory</h3>
<div class='grid2'>
  <div>
    <p>A category is an object with a <b>name</b> and a <b>ledger</b> (a list of dictionaries). Every transaction is one dictionary:</p>
    """ + code('''{
    "amount": -2200.0,
    "description": "Weekly groceries",
    "transfer": False
}''') + """
    <p><b>Sign rule:</b> <code>amount &gt; 0</code> means money entered the box; <code>amount &lt; 0</code> means money left the box. The balance is simply the sum of all <code>amount</code> values.</p>
    <p><b>Transfer flag:</b> <code>"transfer": True</code> marks a move between two boxes. It lets the summary cards and chart ignore moves without guessing from the description text.</p>
  </div>
  <div>
    <p><b>Food category example</b> (from the demo data):</p>
    """ + code('''Food.ledger = [
  {"amount": +10000.0, "description": "Transfer from Wallet", "transfer": True},
  {"amount":  -2200.0, "description": "Weekly groceries",     "transfer": False},
  {"amount":  -1500.0, "description": "Mess and canteen",     "transfer": False},
  {"amount":  -1200.0, "description": "Family dinner",        "transfer": False},
  {"amount":   -900.0, "description": "Snacks and tea",       "transfer": False},
  {"amount":  -1100.0, "description": "Groceries restock",    "transfer": False},
  {"amount":  -1100.0, "description": "Bakery and fruits",    "transfer": False},
]
Food.get_balance() = 10000 - 2200 - 1500 - 1200 - 900 - 1100 - 1100
                   = 2000.00
Food spending (_spent_in) = 2200 + 1500 + 1200 + 900 + 1100 + 1100
                          = 8000.00   # transfer row is skipped''') + """
  </div>
</div>

<h3>2.4 Single-file vs multi-file version</h3>
<p><b>Both are the same app.</b> The single file <code>budgetwise.py</code> is easiest to run (open in VS Code → Run). The multi-file version separates each module into its own file so it matches the group proposal and makes ownership clear. In the single file, the module banners look like:</p>
""" + code('''# ======================================================================
# MODULE 1 — Category Management (Hassaan, 2026f-bse-125)
# ======================================================================
# MODULE 2 — Income & Expense Recording (Ali, 2026f-bse-109)
# MODULE 3 — Transfers & Input Validation (Hassaan, 2026f-bse-125)
# MODULE 4 — Spending Dashboard (Ayan, 2026f-bse-118)
# MODULE 5 — Transaction History & Persistence (Husain, 2026f-bse-310)
# GUI + INTEGRATION (Hassaan, 2026f-bse-125)''') + """

<div class='callout'><b>Why the separation matters:</b> the logic modules do not depend on the GUI. You can run <code>python3 models.py</code>, <code>python3 transactions.py</code>, <code>python3 transfers.py</code>, <code>python3 storage.py</code> in a terminal and see test output without opening any window. This made testing and debugging much easier.</div>
""")

# ---------------- SECTION 3.1 ----------------
parts.append("""
<h2>3. Code walkthrough</h2>
<p>This section explains every important function from <code>budgetwise.py</code>. Module 3 comes before Module 2 below because Module 2 calls <code>validate_amount</code> from Module 3. Code is copied from the actual project; explanations are in plain English.</p>

<h3>3.1 Module 1 — Category Management (Hassaan) — <code>models.py</code></h3>
<p><b>Purpose:</b> represent one money box. It stores a name and a ledger list, and provides methods to add money, remove money and calculate the balance.</p>
""" + code('''def _clean_description(description):
    """Return a non-empty description for a ledger entry."""
    text = "" if description is None else str(description).strip()
    return text if text else "No description"

class Category:
    """A budget category: name, transaction ledger and current balance."""

    def __init__(self, name):
        self.name = str(name).strip()
        self.ledger = []  # list of {"amount": float, "description": str, "transfer": bool}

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
            rows += f"{item['description'][:23]:<23}{item['amount']:>7.2f}\\n"
        return f"{title}\\n{rows}Total: {self.get_balance():.2f}"''') + """

<table>
  <thead><tr><th style='width:30%'>Code</th><th>What it does / why it is there</th></tr></thead>
  <tbody>
    <tr><td><code>__init__(self, name)</code></td><td>Runs when a new <code>Category("Food")</code> is created. Saves the trimmed name and starts an empty ledger list.</td></tr>
    <tr><td><code>_clean_description</code></td><td>If the user leaves the note empty (or it is <code>None</code>), store <code>"No description"</code> so every ledger row always has readable text.</td></tr>
    <tr><td><code>deposit(amount, description, transfer=False)</code></td><td>Converts amount to <code>float</code>, rounds to 2 decimals, appends a <b>positive</b> ledger entry. <code>transfer=True</code> is only used by Move Money.</td></tr>
    <tr><td><code>check_funds(amount)</code></td><td>Returns <code>True</code> when the category balance is at least the requested amount. Used before any withdrawal or transfer.</td></tr>
    <tr><td><code>withdraw(...)</code></td><td>Rounds the amount; if <code>&lt;= 0</code> raises <code>ValueError</code> (safety guard). If <code>check_funds</code> passes, appends a <b>negative</b> entry and returns <code>True</code>; otherwise returns <code>False</code> (insufficient funds).</td></tr>
    <tr><td><code>get_balance()</code></td><td><code>sum(item["amount"] for item in self.ledger)</code> rounded to 2 decimals. This is why positive/negative amounts make balance calculation one line.</td></tr>
    <tr><td><code>__str__()</code></td><td>Optional text version of the category (used in the module self-test / debugging).</td></tr>
  </tbody>
</table>

<div class='callout'><b>Why <code>transfer=False</code> is a default parameter:</b> normal calls like <code>category.deposit(500, "Pocket money")</code> still work without mentioning transfers. Only <code>transfer_funds</code> passes <code>transfer=True</code>.</div>

<h3>3.2 Module 3 — Transfers &amp; Input Validation (Hassaan) — <code>transfers.py</code></h3>
<p><b>Purpose:</b> one shared function checks whether an amount is valid, and <code>transfer_funds</code> moves money between two categories safely.</p>
""" + code('''def validate_amount(value):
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
    )''') + """

<table>
  <thead><tr><th style='width:30%'>Step</th><th>Explanation</th></tr></thead>
  <tbody>
    <tr><td>1. <code>value is None</code> / empty</td><td>Nothing typed → reject with a clear message.</td></tr>
    <tr><td>2. <code>float(text)</code> inside <code>try/except</code></td><td>Converts text from the Entry box to a number. If the user typed <code>abc</code>, Python raises <code>ValueError</code>, which is caught and converted into a friendly <code>(False, message)</code>.</td></tr>
    <tr><td>3. <code>math.isfinite(amount)</code></td><td>Rejects <code>nan</code> and <code>inf</code> (for example <code>float("nan")</code>) so they cannot enter the ledger.</td></tr>
    <tr><td>4. <code>round(amount, 2)</code> <b>before</b> <code>&lt;= 0</code></td><td><b>Important bug fix:</b> <code>0.001</code> is greater than 0 before rounding, but rounds to <code>0.00</code>. Checking after rounding rejects it cleanly instead of crashing inside <code>withdraw(0.0)</code>.</td></tr>
    <tr><td>5. Return tuple</td><td><code>(True, 250.0)</code> on success or <code>(False, "error text")</code> on failure. The GUI checks <code>ok</code> and shows either a success or warning dialog.</td></tr>
    <tr><td>6. Same-category check</td><td>Transferring from a category to itself makes no sense; returns “Choose two different categories.”</td></tr>
    <tr><td>7. <code>check_funds</code></td><td>If the From box does not have enough money, stop and show the available balance.</td></tr>
    <tr><td>8. Withdraw + deposit with <code>transfer=True</code></td><td>Creates two matching ledger rows: negative in From (“Transfer to X”) and positive in To (“Transfer from Y”). Both carry <code>transfer=True</code> so summary/chart ignore them.</td></tr>
  </tbody>
</table>

<h3>3.3 Module 2 — Income &amp; Expense Recording (Ali) — <code>transactions.py</code></h3>
<p><b>Purpose:</b> simple functions that record money coming in or going out. They use the shared <code>validate_amount</code> from Module 3 — one validation helper instead of duplicate code.</p>
""" + code('''def add_income(category, amount, description=""):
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
    )''') + """
<ul>
  <li><b>Both functions follow the same pattern:</b> validate → clean description → call the category method → return <code>(True, success message)</code> or <code>(False, error message)</code>.</li>
  <li><b>add_income</b> always succeeds once the amount is valid because depositing money has no balance limit.</li>
  <li><b>add_expense</b> depends on <code>category.withdraw()</code>. If the box does not have enough money, withdraw returns <code>False</code> and the function reports the available balance. No negative balance is ever created.</li>
  <li><b>Why return a message instead of showing a dialog here?</b> Keeping logic separate from Tkinter means these functions can be tested from the terminal, and the GUI decides how to display the result.</li>
</ul>

<div class='callout warn'><b>Edge cases handled:</b> empty amount, spaces only, <code>abc</code>, negative numbers, zero, <code>0.001–0.004</code> (rounds to 0.00 → rejected), <code>nan</code>, <code>inf</code>, overdraft (more than balance), and transferring to the same category.</div>
""")

# ---------------- SECTION 3.2 ----------------
parts.append("""
<h3>3.4 Module 4 — Spending Dashboard (Ayan) — <code>chart.py</code></h3>
<p><b>Purpose:</b> calculate how much each category spent and draw a clean bar chart on a Tkinter <code>Canvas</code>.</p>
""" + code('''def _spent_in(category):
    """Total money spent in a category (sum of negative ledger amounts)."""
    total = 0.0
    for item in getattr(category, "ledger", []):
        try:
            amount = float(item.get("amount", 0))
        except (AttributeError, TypeError, ValueError):
            continue
        if amount < 0 and not item.get("transfer", False):
            total += abs(amount)
    return total''') + """
<p>Then <code>draw_spend_chart(canvas, categories)</code> draws the chart:</p>
<ol>
  <li><b>Clear old drawing:</b> <code>canvas.delete("all")</code> removes previous bars so the chart can be redrawn after every change or resize.</li>
  <li><b>Get size:</b> <code>winfo_width()/winfo_height()</code>; if the canvas is not on screen yet (value ≤ 1), use fallback 520 × 200.</li>
  <li><b>Pick a font:</b> tries Ubuntu, Segoe UI, DejaVu Sans, Liberation Sans, Arial so the chart looks good on different computers.</li>
  <li><b>Collect spending:</b> for each category, call <code>_spent_in()</code>. Only categories with <code>spent &gt; 0</code> are kept (Wallet has 0 spent, so it is hidden).</li>
  <li><b>Total:</b> <code>total_spent = sum(spent for _, spent in items)</code>. If there are no expenses, show “No expenses recorded yet”.</li>
  <li><b>Percent for each bar:</b> <code>percent = spent / total_spent * 100</code>. With demo data Food = 8000 / 20000 × 100 = 40%.</li>
  <li><b>Draw grid &amp; bars:</b> horizontal lines at 0/25/50/75/100%, a baseline, rectangles with height proportional to percent, percent label above, category name and Rs amount below.</li>
  <li><b>Long names:</b> names longer than 9 characters are cut to 8 + “...” (e.g., Entertainment → Entertai...).</li>
</ol>
""" + code('''# inside draw_spend_chart:
items = []
for category in categories or []:
    spent = _spent_in(category)
    if spent > 0:
        items.append((category, spent))
total_spent = sum(spent for _, spent in items)

if not items or total_spent <= 0:
    canvas.create_text(width / 2, height / 2, text="No expenses recorded yet", ...)
    return

for index, (category, spent) in enumerate(items):
    percent = spent / total_spent * 100
    bar_height = max(chart_height * (percent / 100), 4)
    ...
    canvas.create_rectangle(x1, y1, x2, baseline, fill=colors[index % len(colors)], outline="")
    canvas.create_text(center_x, y1 - 8, text=f"{percent:.0f}%", ...)
    canvas.create_text(center_x, baseline + 13, text=label, ...)
    canvas.create_text(center_x, baseline + 27, text=f"Rs {spent:,.0f}", ...)''') + """
<div class='callout'><b>Why <code>_spent_in</code> checks <code>not item.get("transfer", False)</code>:</b> a transfer out of Wallet is a negative amount, but it is not an expense — the money simply moved to another box. Earlier versions checked if the description started with “Transfer to ”, which wrongly ignored a real expense whose note was “Transfer to mom”. The explicit <code>transfer</code> flag fixes that.</div>

<h3>3.5 Module 5 — Transaction History &amp; Persistence (Husain) — <code>storage.py</code></h3>
<p><b>Purpose:</b> save all categories to a JSON file and load them back safely; format ledger lines for text history.</p>
""" + code('''def save_data(filename, categories_data):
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
    return cleaned''') + """
<table>
  <thead><tr><th style='width:28%'>Function / check</th><th>Why it matters</th></tr></thead>
  <tbody>
    <tr><td><code>save_data</code></td><td>Writes the whole list of categories as readable JSON (<code>indent=2</code>, UTF-8). If the file cannot be written, returns <code>False</code> instead of crashing.</td></tr>
    <tr><td><code>load_data</code> missing / bad JSON</td><td>If the file is missing, empty or corrupted, returns <code>[]</code> so the GUI can show “No saved data found”.</td></tr>
    <tr><td>Validate category shape</td><td>Each item must be a dictionary with a non-empty string <code>name</code> and a list <code>ledger</code>; invalid entries are skipped.</td></tr>
    <tr><td>Reject bool / non-finite</td><td>In Python <code>float(True) == 1.0</code>, and JSON can contain <code>NaN</code>/<code>Infinity</code>. These checks stop hand-edited weird values from breaking balances or charts.</td></tr>
    <tr><td>Transfer flag migration</td><td>New files store <code>"transfer": true/false</code>. Old saved files without the flag are recognised once by the “Transfer to/from …” description and then get a proper boolean flag.</td></tr>
    <tr><td><code>format_ledger_lines</code></td><td>Formats ledger rows as plain text: description cut to 24 chars left-aligned, amount right-aligned with 2 decimals. Used by the module self-test / plain-text history helper.</td></tr>
  </tbody>
</table>

<div class='callout good'><b>File location:</b> <code>BASE_DIR = os.path.dirname(os.path.abspath(__file__))</code> and <code>DATA_FILE = os.path.join(BASE_DIR, "budget_data.json")</code>. This means the data file is always saved next to <code>budgetwise.py</code>, no matter which folder VS Code runs the script from.</div>
""")

# ---------------- SECTION 3.3 GUI ----------------
parts.append("""
<h3>3.6 GUI + Integration — <code>BudgetWiseApp</code> (Hassaan)</h3>
<p><b>Purpose:</b> build the modern window, react to button clicks, call the logic modules, and refresh all displays.</p>

<h4>Startup</h4>
""" + code('''class BudgetWiseApp:
    def __init__(self, root):
        self.root = root
        self.categories = []          # list of Category objects
        self._resize_job = None       # debounce timer for chart resize
        self.root.title("BudgetWise — Personal Expense Tracker")
        self.root.geometry("1120x700")
        self.root.minsize(1100, 660)
        self.root.report_callback_exception = self._report_callback_error
        self._setup_style()
        self._build_ui()
        self.refresh_all()
        self.new_category_entry.focus_set()''') + """
<ul>
  <li><code>self.categories</code> is the single source of truth — a list of <code>Category</code> objects.</li>
  <li><code>_setup_style()</code>: chooses Ubuntu/Segoe UI/DejaVu font, sets ttk <b>clam</b> theme, colours, Entry/Combobox/Treeview/Scrollbar styles, and dropdown list colours.</li>
  <li><code>_build_ui()</code>: creates top bar, 4 summary cards, 3 left cards (Create, Add Income/Expense, Move Money), right dashboard (Spending chart, Balances table, Transaction History table).</li>
  <li><code>refresh_all()</code>: draws everything for the first time (empty state).</li>
</ul>

<h4>The refresh chain — what happens after every change</h4>
""" + code('''def refresh_all(self, prefer=None):
    self.refresh_categories(prefer=prefer)  # fill dropdowns (Category, From, To)
    self.refresh_summary()                  # update 4 summary cards
    self.refresh_balances()                 # update Balances table
    self.refresh_history()                  # update Transaction History table
    self.chart_canvas.update_idletasks()
    draw_spend_chart(self.chart_canvas, self.categories)  # redraw chart''') + """
<table>
  <thead><tr><th style='width:26%'>Refresh function</th><th>What it updates</th></tr></thead>
  <tbody>
    <tr><td><code>refresh_categories</code></td><td>Sets dropdown values for Category, From and To. Keeps current selection if still valid; if From and To are the same and 2+ categories exist, To is switched to another category automatically.</td></tr>
    <tr><td><code>refresh_summary</code></td><td>Loops over every ledger entry, skips entries with <code>transfer=True</code>, adds positives to <code>income</code> and absolute negatives to <code>expenses</code>. Sets card values: Total Balance, Income, Expenses, Savings Rate.</td></tr>
    <tr><td><code>refresh_balances</code></td><td>Clears the <code>Treeview</code> and inserts one row per category: name + <code>Rs balance</code>.</td></tr>
    <tr><td><code>refresh_history</code></td><td>Updates title to “Transaction History — Food” and inserts each ledger entry: description + signed amount. Tag colours: <b>green</b> income, <b>red</b> expense, <b>grey</b> transfer.</td></tr>
    <tr><td><code>draw_spend_chart</code></td><td>Redraws the bar chart using the current categories and expenses.</td></tr>
  </tbody>
</table>

<h4>Button handlers — the “controller” layer</h4>
<table>
  <thead><tr><th style='width:24%'>Handler</th><th>What happens when clicked</th></tr></thead>
  <tbody>
    <tr><td><code>add_category</code></td><td>Reads text from the entry; rejects empty name and duplicates (case-insensitive: “food” vs “Food”); appends a new <code>Category</code>; clears entry; calls <code>refresh_all(prefer=name)</code> so the new box is selected.</td></tr>
    <tr><td><code>_check_category</code></td><td>Helper: returns the selected category or shows a warning if no category is selected/created.</td></tr>
    <tr><td><code>on_add_income</code></td><td>Gets selected category, calls <code>add_income(category, amount, note)</code>. On success clears fields, refreshes all, shows info dialog; otherwise shows warning dialog.</td></tr>
    <tr><td><code>on_add_expense</code></td><td>Same flow with <code>add_expense</code>. Insufficient funds and invalid amounts are shown as warnings, balance unchanged.</td></tr>
    <tr><td><code>on_transfer</code></td><td>Checks From and To categories, calls <code>transfer_funds(from, to, amount)</code>; clears amount on success; refreshes all; shows “Money Moved” or “Move Failed”.</td></tr>
    <tr><td><code>on_save</code></td><td>Converts categories to plain dictionaries <code>[{"name": c.name, "ledger": c.ledger}, …]</code> and calls <code>save_data(DATA_FILE, data)</code>.</td></tr>
    <tr><td><code>on_load</code></td><td>Calls <code>load_data(DATA_FILE)</code>, rebuilds <code>Category</code> objects and ledger entries (including <code>transfer</code> flag), then refreshes everything. Shows “No saved data found” if empty.</td></tr>
    <tr><td><code>_on_chart_resize</code> / <code>_redraw_chart</code></td><td>When the window/canvas is resized, waits 120 ms (debounce) then redraws the chart at the new size — avoids flicker and repeated redraws.</td></tr>
    <tr><td><code>_report_callback_error</code></td><td>Safety net: any unexpected Tkinter callback error is shown as an error dialog instead of only printing a traceback in the terminal.</td></tr>
    <tr><td><code>show_help</code></td><td>Shows the built-in 3-step guide popup.</td></tr>
    <tr><td><code>main()</code></td><td><code>root = tk.Tk()</code> → <code>BudgetWiseApp(root)</code> → <code>root.mainloop()</code> keeps the window open and listens for clicks.</td></tr>
  </tbody>
</table>

<div class='callout'><b>Event-driven idea:</b> there is no <code>while True: input()</code> loop like a console app. <code>root.mainloop()</code> waits for events; each button has a <code>command=handler</code> that runs only when clicked. After the handler changes data, <code>refresh_all()</code> updates every widget.</div>

<h4>How a single click flows through the code (example: Add Expense)</h4>
<div class='diagram'>
  <div class='drow'>
    <div class='dbox'><b>1. User</b><br>selects Food, enters 250 + note, clicks Add Expense</div>
    <div class='dbox'><b>2. GUI handler</b><br><code>on_add_expense()</code> reads Entry values</div>
    <div class='dbox'><b>3. Logic</b><br><code>add_expense()</code> → <code>validate_amount()</code> → <code>category.withdraw()</code></div>
    <div class='dbox'><b>4. Data</b><br>negative entry appended to <code>Food.ledger</code></div>
    <div class='dbox'><b>5. Refresh</b><br>cards, balances, history, chart update; info dialog shown</div>
  </div>
</div>
""")

# ---------------- SECTION 4 ----------------
parts.append("""
<h2>4. Demo data — full calculation check</h2>
<p>These are the numbers stored in <code>budget_data.json</code> and shown when you click <b>Load Data</b>. If an instructor asks “how did you get this number?”, show this page.</p>

<table>
  <thead><tr><th>Category</th><th>Money in (non-transfer)</th><th>Transfers</th><th>Expenses</th><th>Balance</th><th>Chart share</th></tr></thead>
  <tbody>
    <tr><td><b>Wallet</b></td><td>+30,000 Monthly allowance<br>+5,000 Freelance project</td><td>−10,000 Food<br>−4,000 Transport<br>−5,500 Education<br>−4,000 Clothes<br>−3,500 Entertainment</td><td>Rs 0</td><td><b>Rs 8,000</b></td><td>hidden (0%)</td></tr>
    <tr><td><b>Food</b></td><td>—</td><td>+10,000 from Wallet</td><td>8,000</td><td><b>Rs 2,000</b></td><td><b>40%</b></td></tr>
    <tr><td><b>Transport</b></td><td>—</td><td>+4,000 from Wallet</td><td>2,600</td><td><b>Rs 1,400</b></td><td><b>13%</b></td></tr>
    <tr><td><b>Education</b></td><td>—</td><td>+5,500 from Wallet</td><td>4,000</td><td><b>Rs 1,500</b></td><td><b>20%</b></td></tr>
    <tr><td><b>Clothes</b></td><td>—</td><td>+4,000 from Wallet</td><td>3,000</td><td><b>Rs 1,000</b></td><td><b>15%</b></td></tr>
    <tr><td><b>Entertainment</b></td><td>—</td><td>+3,500 from Wallet</td><td>2,400</td><td><b>Rs 1,100</b></td><td><b>12%</b></td></tr>
  </tbody>
</table>

<div class='grid2'>
  <div class='card'>
    <h4>Worked arithmetic</h4>
    <p><b>Wallet:</b> 30,000 + 5,000 − 10,000 − 4,000 − 5,500 − 4,000 − 3,500 = <b>8,000</b></p>
    <p><b>Food:</b> 10,000 − 2,200 − 1,500 − 1,200 − 900 − 1,100 − 1,100 = <b>2,000</b></p>
    <p><b>Transport:</b> 4,000 − 1,200 − 600 − 500 − 300 = <b>1,400</b></p>
    <p><b>Education:</b> 5,500 − 2,400 − 700 − 900 = <b>1,500</b></p>
    <p><b>Clothes:</b> 4,000 − 1,500 − 900 − 400 − 200 = <b>1,000</b></p>
    <p><b>Entertainment:</b> 3,500 − 900 − 700 − 500 − 300 = <b>1,100</b></p>
  </div>
  <div class='card'>
    <h4>Summary cards</h4>
    <p><b>Total Balance</b> = 8,000 + 2,000 + 1,400 + 1,500 + 1,000 + 1,100 = <b>Rs 15,000</b></p>
    <p><b>Income</b> (positive, non-transfer) = 30,000 + 5,000 = <b>Rs 35,000</b></p>
    <p><b>Expenses</b> (negative, non-transfer) = 8,000 + 4,000 + 3,000 + 2,600 + 2,400 = <b>Rs 20,000</b></p>
    <p><b>Savings Rate</b> = (35,000 − 20,000) ÷ 35,000 × 100 = 42.857… → <b>43%</b></p>
    <p class='small'>Check: 35,000 income − 20,000 expenses = 15,000 balance ✓. Transfers cancel out (27,000 moved out of Wallet = 27,000 moved into the other boxes).</p>
  </div>
</div>

<h3>4.1 Chart percentages</h3>
<p>Only actual expenses are in the denominator: <code>total expenses = 8,000 + 4,000 + 3,000 + 2,600 + 2,400 = 20,000</code>.</p>
<table>
  <thead><tr><th>Category</th><th>Spent</th><th>Calculation</th><th>Displayed</th></tr></thead>
  <tbody>
    <tr><td>Food</td><td>8,000</td><td>8,000 ÷ 20,000 × 100 = 40.00</td><td>40%</td></tr>
    <tr><td>Education</td><td>4,000</td><td>4,000 ÷ 20,000 × 100 = 20.00</td><td>20%</td></tr>
    <tr><td>Clothes</td><td>3,000</td><td>3,000 ÷ 20,000 × 100 = 15.00</td><td>15%</td></tr>
    <tr><td>Transport</td><td>2,600</td><td>2,600 ÷ 20,000 × 100 = 13.00</td><td>13%</td></tr>
    <tr><td>Entertainment</td><td>2,400</td><td>2,400 ÷ 20,000 × 100 = 12.00</td><td>12%</td></tr>
    <tr><td><b>Total</b></td><td><b>20,000</b></td><td><b>100%</b></td><td><b>100%</b></td></tr>
  </tbody>
</table>
<p class='small'>Wallet is not shown because it has Rs 0 expenses. If a category has no expenses, it has no share of spending to draw. Percentages are formatted with <code>f"{percent:.0f}%"</code> (nearest whole number).</p>

<h3>4.2 What happens for different inputs?</h3>
<table>
  <thead><tr><th style='width:22%'>Input in Amount</th><th>Result</th></tr></thead>
  <tbody>
    <tr><td><code>250</code></td><td>Valid → amount 250.0; income/expense recorded normally.</td></tr>
    <tr><td><code>1_000</code></td><td>Python accepts underscores in numbers → 1000.0 (valid).</td></tr>
    <tr><td><code>abc</code>, empty, spaces</td><td><code>float()</code> fails or empty check fails → warning “Enter a valid amount greater than 0.” Nothing recorded.</td></tr>
    <tr><td><code>0</code>, <code>-50</code></td><td>Rejected because rounded amount ≤ 0.</td></tr>
    <tr><td><code>0.001</code> – <code>0.004</code></td><td>Rounds to 0.00 → rejected by <code>validate_amount</code>; no crash.</td></tr>
    <tr><td><code>0.005</code></td><td>Rounds to 0.01 → valid.</td></tr>
    <tr><td><code>999999</code> on Add Expense</td><td>Validation passes, but <code>withdraw</code> checks funds → warning “Insufficient funds… Available balance…”.</td></tr>
    <tr><td>Transfer with From = To</td><td>Rejected: “Choose two different categories.”</td></tr>
  </tbody>
</table>
""")

# ---------------- SECTION 5 VIVA QA ----------------
qa = [
("What is BudgetWise in one sentence?",
 "It is a Python Tkinter desktop expense tracker where money is kept in categories (money boxes); users add income, record expenses, move money between boxes, and see live balances, summary cards, a spending chart and transaction history saved in a JSON file."),
("What is a category? Why did you call it a money box?",
 "A category groups one type of money, like Food or Transport. Calling it a money box makes it easy to understand: each box has a name, a ledger of transactions, and its own balance. For example, Food holds food money and shows how much is left."),
("How is a category stored in memory?",
 "As an object of the Category class with two attributes: name (string) and ledger (a list of dictionaries). Each ledger entry is {\"amount\": float, \"description\": str, \"transfer\": bool}. The balance is not stored separately; it is calculated from the ledger."),
("Why use a list of dictionaries instead of separate lists?",
 "A dictionary keeps related fields together (amount, description, transfer). A list of dictionaries preserves order and is easy to loop over for balance, history, chart and JSON saving. Separate lists could get out of sync."),
("Why positive and negative amounts?",
 "Positive means money came into the box (income or incoming transfer); negative means money left the box (expense or outgoing transfer). Then balance is just the sum of all amounts, and adding an entry is a single append."),
("How does get_balance() work?",
 "It uses sum(item[\"amount\"] for item in self.ledger) and rounds to 2 decimals. Python's round() avoids floating point issues like 0.1 + 0.2 showing 0.30000000000000004."),
("How do you stop a user from spending more than the balance?",
 "Before withdrawing or transferring, check_funds(amount) compares the rounded amount with get_balance(). If there is not enough money, withdraw returns False and the GUI shows an Insufficient funds warning with the available balance. The ledger is not changed."),
("What is the difference between Add Expense and Move Money?",
 "Add Expense is real spending — money leaves the selected box and is counted in Expenses and the chart. Move Money transfers your own money from one box to another; both entries have transfer=True and are ignored by summary cards and chart, so total balance and expenses do not change."),
("Why store a transfer flag instead of checking the description text?",
 "Descriptions are user-typed notes. If someone writes a real expense with note “Transfer to mom”, a text check would wrongly hide it from the chart. An explicit transfer boolean records what the transaction actually is, not what the note says. Old saved files without the flag are converted once on load."),
("How does the app validate the amount?",
 "validate_amount checks None/empty, converts text with float() inside try/except, rejects non-numeric values, checks math.isfinite to reject NaN/Infinity, rounds to 2 decimals, then rejects if the rounded value is <= 0. It returns (True, amount) or (False, error message)."),
("Why do you round before checking <= 0?",
 "Because of a bug we found: 0.001 passes a raw > 0 check but rounds to 0.00. Then withdraw(0.0) raised ValueError and crashed the callback. Rounding first makes 0.001–0.004 invalid amounts with a clean warning."),
("How are the summary cards calculated?",
 "Total Balance is the sum of all category balances. Income adds all positive ledger amounts where transfer is False. Expenses adds the absolute value of all negative amounts where transfer is False. Savings Rate = (Income − Expenses) / Income × 100, shown as a whole percent."),
("How is the chart percentage calculated?",
 "For each category, spent = sum of abs(negative amounts) excluding transfers. Then percent = category spent / total expenses × 100. For the demo data Food = 8,000 / 20,000 × 100 = 40%. Categories with zero spending are hidden."),
("Why divide by total expenses and not total balance or income?",
 "The chart answers “where did my expenses go?” — a share of total spending. Dividing by total balance or income would mix savings with spending. The chart card subtitle says “Where your expenses went — moves/transfers are not counted”, so the chart is about spending only."),
("How does Save Data work?",
 "The GUI converts each Category object to a plain dictionary {\"name\": ..., \"ledger\": [...]} and calls save_data(DATA_FILE, data). It opens budget_data.json in UTF-8 and writes it with json.dump(indent=2). DATA_FILE is next to budgetwise.py using the script's folder path."),
("What if the saved file is missing, empty or corrupted?",
 "load_data catches OSError, ValueError and TypeError and returns an empty list. The GUI then shows “No saved data found”. It also checks that the JSON is a list of valid category dictionaries and skips invalid entries."),
("What happens if someone hand-edits the JSON with wrong types?",
 "load_data rejects boolean amounts (because float(True) would become 1.0), catches TypeError/ValueError/OverflowError when converting to float, and rejects NaN/Infinity with math.isfinite. Only clean numeric entries are loaded, so balances and charts never get NaN."),
("Why Tkinter and standard library only?",
 "Tkinter ships with Python, so the project runs offline on any machine with Python without pip installs or internet. It has all needed widgets: Entry, Combobox, Button, Canvas for the chart, Treeview for tables and messagebox for dialogs. That made the demo reliable."),
("How is the GUI separated from the logic?",
 "Core functions (Category, validate_amount, add_income, add_expense, transfer_funds, _spent_in, save_data, load_data) do not create windows; the chart drawing only uses a Canvas passed to it. The GUI handlers read inputs, call those functions and display returned messages. Each logic module can be tested from the terminal with python3 file.py."),
("What happens when you click a button in Tkinter?",
 "The app runs root.mainloop(), which waits for events. Each Button has a command=handler. Clicking calls the handler, which updates data and calls refresh_all() to update dropdowns, summary cards, balances table, history table and chart."),
("Why refresh_all() after every action?",
 "It keeps the whole screen consistent with the data: the same categories list drives dropdowns, summary cards, balance rows, history and chart. Calling one function after each change avoids forgetting to update a widget."),
("What is the chart resize timer for?",
 "The Canvas <Configure> event fires many times while resizing. _on_chart_resize cancels the previous timer with after_cancel and schedules _redraw_chart after 120 ms, so the chart redraws once when resizing settles instead of flickering continuously."),
("What PF concepts did you use?",
 "Variables and data types (str, float, bool, list, dict), arithmetic/comparison/logical operators, if/elif/else, for and while loops, nested statements, functions with parameters and return values, lists and dictionaries, input validation and exception handling (try/except), plus classes and objects for Category."),
("What was the hardest bug and how did you fix it?",
 "Small amounts like 0.001 passed validation, rounded to 0.00, and crashed inside withdraw because ValueError was not caught in the GUI handler. We changed validate_amount to round before checking <= 0, and added a callback error dialog as a safety net. We also replaced description-based transfer detection with an explicit transfer flag."),
("How did AI help in this project?",
 "We used AI as a coding assistant to help write and improve code, then tested every feature, reproduced edge cases, fixed bugs and verified calculations and saved data. Understanding each function and being able to explain it was our responsibility."),
]
parts.append("""
<h2>5. Viva questions &amp; model answers</h2>
<p class='small'>Read the bold question, try answering in your own words first, then compare with the answer. The answers are short on purpose — 2 to 4 sentences is enough in a viva.</p>
""")
for i, (q, a) in enumerate(qa, 1):
    parts.append(f"<div class='qa'><div class='q'><span class='qnum'>{i}</span>{q}</div><div class='a'>{a}</div></div>")

# ---------------- SECTION 6 SPEAKING NOTES ----------------
parts.append("""
<h2>6. Who explains what — speaking notes for each member</h2>
<p>Each member owns one module in the proposal. Learn your 2–3 sentences and point to the matching function in <code>budgetwise.py</code> (or your module file). Everyone should also know the one-page cheat sheet.</p>

<div class='card'>
  <h4><span class='tag'>LEADER</span> Muhammad Hassaan — 2026f-bse-125 — Modules 1 &amp; 3 + GUI integration</h4>
  <p><b>Say:</b> “I built the Category class and the transfer/validation logic, and integrated all modules into the Tkinter GUI. A Category has a name and a ledger list; deposit adds a positive amount, withdraw checks funds and adds a negative amount, and get_balance sums the ledger. validate_amount is shared by income, expense and transfer, and transfer_funds marks both entries with transfer=True so moving money never changes expenses or the chart. The GUI calls these functions from button handlers and refresh_all updates the cards, tables and chart after every action.”</p>
  <p class='small'>Be ready to show: <code>Category.deposit</code>, <code>Category.withdraw</code>, <code>validate_amount</code>, <code>transfer_funds</code>, <code>refresh_all</code>.</p>
</div>

<div class='card'>
  <h4><span class='tag'>MODULE 2</span> Ali — 2026f-bse-109 — Income &amp; Expense Recording</h4>
  <p><b>Say:</b> “My module has add_income and add_expense. Both first call the shared validate_amount, which checks empty, non-numeric, non-finite and non-positive amounts and returns a rounded value or an error message. add_income calls category.deposit and returns a success message. add_expense calls category.withdraw; if the category has enough funds it records the expense, otherwise it returns an Insufficient funds message with the available balance, so the balance never goes negative.”</p>
  <p class='small'>Be ready to show: <code>add_income</code>, <code>add_expense</code>, and the tuple pattern <code>(True, message)</code> / <code>(False, error)</code>.</p>
</div>

<div class='card'>
  <h4><span class='tag'>MODULE 4</span> Ayan — 2026f-bse-118 — Spending Dashboard</h4>
  <p><b>Say:</b> “My module calculates spending and draws the bar chart on a Tkinter Canvas. _spent_in loops over a category’s ledger, adds abs(amount) only for negative amounts that are not transfers. draw_spend_chart finds each category’s spending, divides by total expenses to get the percentage, draws grid lines and bars proportional to percent, and adds labels. Categories with zero spending like Wallet are skipped, and if there are no expenses it shows ‘No expenses recorded yet’.”</p>
  <p class='small'>Be ready to show: <code>_spent_in</code> and <code>draw_spend_chart</code>; know Food = 8,000 / 20,000 = 40%.</p>
</div>

<div class='card'>
  <h4><span class='tag'>MODULE 5</span> Husain — 2026f-bse-310 — Transaction History &amp; Persistence</h4>
  <p><b>Say:</b> “My module saves and loads the budget data as JSON. save_data writes the list of categories to budget_data.json and returns True or False if writing fails. load_data reads the file, returns an empty list if the file is missing or invalid, and validates every category and ledger entry — rejecting booleans and non-finite numbers and keeping the transfer flag. format_ledger_lines formats ledger rows as plain text for the history helper.”</p>
  <p class='small'>Be ready to show: <code>save_data</code>, <code>load_data</code>, and explain why a corrupted file does not crash the app.</p>
</div>

<h3>Suggested 4–5 minute demo split (if instructor asks each member to speak)</h3>
<table>
  <thead><tr><th style='width:18%'>Time</th><th style='width:22%'>Who</th><th>What to show / say</th></tr></thead>
  <tbody>
    <tr><td>0:00 – 0:40</td><td>Hassaan</td><td>Open app, click Load Data. “BudgetWise is a Python Tkinter expense tracker. Categories are money boxes. These cards show total balance, income, expenses and savings rate.”</td></tr>
    <tr><td>0:40 – 1:40</td><td>Hassaan</td><td>Show Food history; add an expense of 250 “Coffee with friends”; show cards/chart/history update. Try invalid input <code>abc</code> and huge amount → warning dialogs, no crash. Explain validation/rounding bug fix.</td></tr>
    <tr><td>1:40 – 2:20</td><td>Ali</td><td>Explain add_income/add_expense and shared validate_amount; show return messages and insufficient-funds protection.</td></tr>
    <tr><td>2:20 – 3:10</td><td>Ayan</td><td>Show Move Money (Wallet → Food 500) — balances change, total balance and chart do not; explain transfer flag and the demo chart shares 40/20/15/13/12 (click Load Data again if needed to reset the earlier practice expense).</td></tr>
    <tr><td>3:10 – 4:00</td><td>Husain</td><td>Show Save Data / Load Data, explain JSON file, corrupted-file handling, transfer flag migration, and that data is stored next to budgetwise.py.</td></tr>
    <tr><td>4:00 – 4:30</td><td>Hassaan</td><td>Close with PF concepts: loops, conditions, functions, lists/dicts, validation, try/except, classes; mention testing and fixes.</td></tr>
  </tbody>
</table>
""")

# ---------------- SECTION 7 GLOSSARY ----------------
glossary = [
("Variable", "A named storage for a value, e.g. <code>amount = 250.0</code>."),
("Data type", "Kind of value: <code>str</code> (text), <code>float</code> (decimal number), <code>bool</code> (True/False), <code>list</code>, <code>dict</code>."),
("List", "Ordered collection, e.g. <code>self.ledger = []</code> stores transaction dictionaries."),
("Dictionary (dict)", "Key → value pairs, e.g. <code>{\"amount\": -2200.0, \"description\": \"Groceries\"}</code>."),
("Function", "Reusable block of code with a name, e.g. <code>add_income(...)</code>. Takes parameters and can return a value."),
("Return value", "The result a function sends back; here many functions return <code>(ok, message)</code> tuples."),
("Tuple", "Ordered pair like <code>(True, 250.0)</code> or <code>(False, \"error\")</code>."),
("Class / object", "A blueprint and an instance. <code>Category</code> is the class; <code>Category(\"Food\")</code> is an object."),
("Method", "A function inside a class, e.g. <code>category.deposit(...)</code>."),
("Condition", "<code>if / elif / else</code> chooses which code runs based on a True/False test."),
("Loop", "<code>for</code> repeats over items (ledger entries, categories); <code>while</code> repeats while a condition is true."),
("Exception / try-except", "Python's error handling. <code>try:</code> runs risky code; <code>except ValueError:</code> catches a specific error so the app does not crash."),
("JSON", "Text file format for storing lists/dicts; <code>budget_data.json</code> holds all categories and ledgers."),
("Widget", "A GUI element: Entry (text box), Combobox (dropdown), Button, Canvas (drawing area), Treeview (table)."),
("Callback / command", "Function connected to a button; runs when the user clicks it."),
("Event loop (<code>mainloop()</code>)", "Tkinter's loop that waits for clicks/typing and calls the right callback."),
("Canvas", "Tkinter drawing surface used for the Spending Breakdown bar chart."),
("Treeview", "Tkinter table widget used for Balances and Transaction History."),
("Refactor / cleanup", "Improving code structure without changing behaviour, e.g. sharing one validate_amount helper."),
]
parts.append("""
<h2>7. Glossary, test commands and final checklist</h2>

<h3>7.1 Beginner glossary</h3>
<table>
  <thead><tr><th style='width:24%'>Term</th><th>Simple meaning</th></tr></thead>
  <tbody>
""" + '\n'.join(f"<tr><td><b>{t}</b></td><td>{d}</td></tr>" for t, d in glossary) + """
  </tbody>
</table>

<h3>7.2 Run and test commands</h3>
""" + code('''# Run the complete app (single file) — or just click Run in VS Code
cd ~/Projects/budgetwise
python3 budgetwise.py

# Run the multi-file version
python3 main.py

# Module self-tests (no GUI window opens)
python3 models.py
python3 transactions.py
python3 transfers.py
python3 storage.py''') + """
<p><b>What each module test shows:</b> models — deposit/withdraw/overdraft and printed category; transactions — valid income/expense plus invalid inputs; transfers — valid transfer, same category, insufficient funds, tiny amount 0.001; storage — save/load, missing file returns <code>[]</code>, ledger formatting.</p>

<h3>7.3 Edge cases already fixed (good to mention in viva)</h3>
<table>
  <thead><tr><th>Issue</th><th>Fix</th></tr></thead>
  <tbody>
    <tr><td>Amounts 0.001–0.004 crashed <code>withdraw(0.0)</code> with unhandled ValueError; Add Income recorded Rs 0.00</td><td><code>validate_amount</code> now rounds to 2 decimals before checking <code>&lt;= 0</code>, so tiny amounts are rejected cleanly.</td></tr>
    <tr><td>Chart ignored expenses whose note started with “Transfer to ”</td><td>Ledger entries now store an explicit <code>transfer</code> boolean; chart and summary check the flag, not the description.</td></tr>
    <tr><td>Duplicate validation code in Module 2 and Module 3</td><td>One shared <code>validate_amount</code> function; <code>transactions.py</code> imports it from <code>transfers.py</code>.</td></tr>
    <tr><td>Hand-edited JSON could contain booleans / NaN / Infinity</td><td><code>load_data</code> rejects booleans and non-finite values and skips invalid entries.</td></tr>
    <tr><td>Old saved files had no <code>transfer</code> flag</td><td><code>load_data</code> detects old transfer descriptions once and stores a proper boolean flag.</td></tr>
    <tr><td>From/To dropdowns both stayed on the first category</td><td><code>refresh_categories</code> automatically picks a different To category when 2+ categories exist.</td></tr>
    <tr><td>Chart did not redraw after window resize</td><td>Canvas <code>&lt;Configure&gt;</code> binding with 120 ms debounce calls <code>draw_spend_chart</code>.</td></tr>
    <tr><td>Unexpected callback errors only printed traceback</td><td><code>report_callback_exception</code> shows an error dialog instead.</td></tr>
  </tbody>
</table>

<h3>7.4 Final checklist before viva</h3>
<ul>
  <li>☐ Open <code>budgetwise.py</code> in VS Code and run it once before entering the lab.</li>
  <li>☐ Click <b>Load Data</b> — confirm 6 categories, Rs 15,000 balance, Rs 35,000 income, Rs 20,000 expenses, 43% saved, 5 chart bars.</li>
  <li>☐ Practise the demo flow in Section 1.4 (at least twice, including one invalid input).</li>
  <li>☐ Each member can explain their module using Section 6 in their own words.</li>
  <li>☐ Keep a backup: <code>BudgetWise-demo.zip</code> contains <code>budgetwise.py</code>, <code>budget_data.json</code>, <code>README.md</code> and <code>docs/BudgetWise_Viva_Guide.pdf</code>.</li>
  <li>☐ If the saved data is changed during practice, copy the original <code>budget_data.json</code> back or use the zip copy.</li>
</ul>

<div class='callout good' style='margin-top:14px'>
<b>Final reminder:</b> if a question is about code you did not write, don’t guess. Say what the function is for in simple words, point to the file/module, and explain the idea — that is what the viva checks: understanding, not memorising every line.
</div>
""")

parts.append("</body></html>")
html_doc = '\n'.join(parts)
import os, tempfile
out_path = os.path.join(tempfile.gettempdir(), 'budgetwise_viva_guide.html')
with open(out_path, 'w', encoding='utf-8') as handle:
    handle.write(html_doc)
print('html written', len(html_doc), 'chars ->', out_path)
