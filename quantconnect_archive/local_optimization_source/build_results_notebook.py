"""Create an executable, self-contained report from permitted backtest statistics."""
import json
from pathlib import Path

import nbformat as nbf
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "holdings.json").read_text())
runs = json.loads((ROOT / "cloud_runs.json").read_text())
results = json.loads((ROOT / "completed_results.json").read_text()) if (ROOT / "completed_results.json").exists() else {}
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = [md("""# Optimization Model V3 → QuantConnect

**Frozen portfolio execution test | 2025**

Three selectors chosen retrospectively by the class model's 2025 Sharpe: **Decision Tree, XGBoost and LightGBM**, each with equal allocation across 20 selected stocks and 19 ETFs. This report separates the original class results from actual QuantConnect results. It tests the saved portfolio decisions, not a rebuilt ML training pipeline.

**Timing:** formation after December 31, 2024 close; enter January 2, 2025 closing auction; exit December 31, 2025 closing auction. Starting capital $10 million. Long only, no rebalancing, a 0.5% sizing reserve, whole shares, Interactive Brokers brokerage defaults. Cash dividends remain in cash. Corporate actions follow LEAN's data and engine handling.

Cloud project: https://www.quantconnect.com/project/39731655/code

The existing factor project 38981678 has not been overwritten.
""")]
cells.append(code("import json\nimport numpy as np\nimport pandas as pd\nimport matplotlib.pyplot as plt\nfrom IPython.display import display, Markdown\n\n"
                  + "manifest = json.loads(" + repr(json.dumps(manifest)) + ")\n"
                  + "runs = json.loads(" + repr(json.dumps(runs)) + ")\n"
                  + "results = json.loads(" + repr(json.dumps(results)) + ")\n"
                  + "labels = {'decision_tree': 'Decision Tree EW', 'xgboost': 'XGBoost EW', 'lightgbm': 'LightGBM EW', 'spy': 'SPY control'}\n"
                  + "plt.rcParams.update({'figure.figsize': (11, 4), 'axes.spines.top': False, 'axes.spines.right': False})"))
cells.append(md("## 1. Run receipts and execution validity\n\nAn accepted backtest ID means the run was submitted. Only a delivered completed result is treated as a completed run. `Execution check = PASS` requires all intended entry fills, no failed orders, and no residual positions after exit. It does not certify corporate-action equivalence to the class dataset."))
cells.append(code("receipt_rows = []\nfor run in runs:\n    result = results.get(run['strategy'], {})\n    receipt_rows.append({'Strategy': labels[run['strategy']], 'Backtest ID': run['backtestId'],\n                         'Status': result.get('status', run['status']),\n                         'Execution': result.get('runtimeStatistics', {}).get('Execution check', 'Not delivered'),\n                         'Result URL': run['url']})\ndisplay(pd.DataFrame(receipt_rows))"))
cells.append(md("## 2. Performance comparison\n\nClass returns are gross January 2 close–December 31 returns. QuantConnect holding returns include modeled fees and the disclosed cash reserve. LEAN Sharpe uses its own risk-free/statistical conventions; it is not an exact reconciliation to the class French-factor Sharpe. Drawdown is displayed as a loss magnitude."))
cells.append(code("def number(value):\n    if value is None:\n        return np.nan\n    return float(str(value).replace('%', '').replace('$', '').replace(',', '').strip())\n\nrows = []\nfor name in ['decision_tree', 'xgboost', 'lightgbm', 'spy']:\n    result = results.get(name, {})\n    stats, runtime = result.get('statistics', {}), result.get('runtimeStatistics', {})\n    original = manifest['strategies'].get(name, {})\n    row = {'Strategy': labels[name], 'Class gross return %': original.get('class_2025_gross_return_pct', np.nan),\n           'QC net holding return %': number(runtime.get('Holding return', stats.get('Net Profit'))),\n           'Class Sharpe': original.get('class_2025_sharpe', np.nan),\n           'QC Sharpe': number(stats.get('Sharpe Ratio')),\n           'Class max drawdown %': abs(original.get('class_2025_mdd_pct', np.nan)),\n           'QC max drawdown %': abs(number(stats.get('Drawdown'))),\n           'QC total fees USD': number(stats.get('Total Fees')),\n           'QC total orders': number(stats.get('Total Orders')),\n           'Execution': runtime.get('Execution check', 'Not delivered')}\n    row['Return difference pp'] = row['QC net holding return %'] - row['Class gross return %']\n    rows.append(row)\ncomparison = pd.DataFrame(rows).set_index('Strategy')\ndisplay(comparison.round(3))\nif not results:\n    display(Markdown('**Cloud results have not yet been delivered. Blank QC columns are not zero returns.**'))"))
cells.append(code("fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))\nfor ax, (class_col, qc_col, title) in zip(axes, [\n    ('Class gross return %', 'QC net holding return %', 'Holding return (%)'),\n    ('Class Sharpe', 'QC Sharpe', 'Sharpe (different conventions)'),\n    ('Class max drawdown %', 'QC max drawdown %', 'Maximum drawdown loss (%)')]):\n    comparison[[class_col, qc_col]].plot.bar(ax=ax, color=['#94a3b8', '#0f766e'], width=.75)\n    ax.set_title(title)\n    ax.set_xlabel('')\n    ax.tick_params(axis='x', rotation=35)\n    ax.grid(axis='y', alpha=.2)\n    ax.legend(['Class model', 'QuantConnect'], fontsize=8)\n    for container in ax.containers:\n        ax.bar_label(container, fmt='%.2f', fontsize=8, padding=3)\nfig.suptitle('Class results versus actual cloud execution — missing QC bars mean pending results', y=1.04)\nplt.tight_layout()\nplt.show()"))
cells.append(md("## 3. What was actually held?\n\nInitial target = 1/39 per asset before the common cash reserve. Weights drift thereafter. The selected stock lists are copied from the original notebook's saved formation outputs; no 2025 returns enter a new ranking here."))
cells.append(code("selection = pd.DataFrame({labels[name]: value['stocks'] for name, value in manifest['strategies'].items()}, index=range(1, 21))\nselection.index.name = 'Selection rank'\ndisplay(selection)\ndisplay(pd.DataFrame({'Common ETF': manifest['etfs']}))\nfig, ax = plt.subplots(figsize=(6, 4))\nax.bar(['Individual stocks', 'Equity ETFs', 'Treasury ETFs', 'Commodity ETPs'],\n       np.array([20, 11, 4, 4]) / 39 * 100, color=['#0f766e', '#2563eb', '#a78bfa', '#f59e0b'])\nax.set_ylabel('Initial target capital (%) before reserve')\nax.tick_params(axis='x', rotation=20)\nax.bar_label(ax.containers[0], fmt='%.2f%%')\nplt.tight_layout()\nplt.show()"))
cells.append(md("""## 4. Interpretation and reconciliation

- **Execution improvement:** `calculate_order_quantity` replaces manual share math. Closing-auction orders are submitted 20 minutes before the actual exchange close. Default brokerage fee/fill/slippage models remain active. Compiler annotations and execution checks are included.
- **Risk and return:** compare net return, Sharpe and drawdown jointly. A larger return does not imply a better risk-adjusted outcome.
- **Dataset differences:** the class model uses LSEG/CRSP extracts; cloud execution uses QuantConnect's data. Cash dividend handling, splits, merger cash and successor entitlements can change outcomes. WDC/Sandisk, WBA and PARA require particular reconciliation; no guessed conversion is hardcoded. A completed run does not prove these are equivalent.
- **Dividend policy:** the class compounds asset total returns. Here dividends accumulate as cash; the strategies do not periodically reinvest them.
- **Benchmark:** the separately traded SPY control has matching dates, brokerage settings and cash reserve. It differs from the class S&P 500 total-return index. The cloud page's built-in benchmark can use a different observation convention.
- **Selection bias:** these three strategies were selected after inspecting 2025. This is a retrospective reproduction and execution check, not independent evidence of future profitability. Historical numerical financial vintages and membership remain the source model's stated limitations.
- **No invented equity curves:** this notebook plots returned summary statistics. The actual built-in equity and drawdown charts are on each linked QuantConnect results page.

## 5. Refined algorithm source
"""))
cells.append(md("```python\n" + (ROOT / "refined_main.py").read_text() + "\n```"))
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}})
shell = InteractiveShell.instance()
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from IPython.display import Image, display

def render_figures():
    for figure_number in plt.get_fignums():
        figure = plt.figure(figure_number)
        buffer = io.BytesIO()
        figure.savefig(buffer, format="png", bbox_inches="tight", dpi=130)
        display(Image(data=buffer.getvalue()))
    plt.close("all")

plt.show = render_figures
execution_count = 0
for cell in nb.cells:
    if cell.cell_type != "code":
        continue
    execution_count += 1
    with capture_output() as captured:
        result = shell.run_cell(cell.source, store_history=False)
    if result.error_before_exec or result.error_in_exec:
        raise RuntimeError(str(result.error_before_exec or result.error_in_exec))
    cell.execution_count = execution_count
    cell.outputs = []
    if captured.stdout:
        cell.outputs.append(nbf.v4.new_output("stream", name="stdout", text=captured.stdout))
    if captured.stderr:
        cell.outputs.append(nbf.v4.new_output("stream", name="stderr", text=captured.stderr))
    for output in captured.outputs:
        cell.outputs.append(nbf.v4.new_output("display_data", data=output.data, metadata=output.metadata))
nbf.write(nb, ROOT / "Optimization_Top3_Backtest_Results.ipynb")
print("Executed results notebook saved.")
