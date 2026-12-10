# Recreate RockAutoScraper on another computer

This repository is independent. It contains the full script and notebook, dependencies, launchers, configuration reference, fictional examples and offline tests. No private recovery archive is needed.

## Environment

The validated local environment was Windows, Python 3.14.5. `requirements.txt` pins the four runtime packages actually used there. `requirements-notebook.txt` adds the observed JupyterLab and ipykernel versions. `requirements-validated-windows.txt` records the complete installed environment as an alternative full pin set; it includes notebook tooling and transitive dependencies. It is a December 2026 snapshot, not the unknown environment used during original development. Package availability and platform support must be checked on a new machine.

With Python installed, open a terminal in the repository root. Windows convenience setup:

```powershell
.\setup.ps1 -Notebook
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The setup script creates a project-local environment and installs requirements; it never starts the scraper. If PowerShell policy blocks it, use equivalent commands in an allowed shell:

```text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
```

For the exact recorded full package set, replace the last requirement file with `requirements-validated-windows.txt`. Do not mix a copied environment with a new interpreter.

On macOS/Linux, use `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements-notebook.txt` and `.venv/bin/python -m unittest discover -s tests -v`. These platform instructions are prepared but were not installation-tested during publication preparation. No system browser is needed for HTTP scraping; Jupyter uses a browser for its interface.

## Inputs and configuration

Root `parts.csv` initially contains only `partnum`. Populate that lowercase column with the intended part numbers. `examples/parts.example.csv` demonstrates the layout with fictional identifiers; it is not a useful live search list.

For private input, leave the tracked `parts.csv` template empty, create an ignored file such as `parts.local.csv`, and set `INPUT_CSV` to that filename in the entrypoint you use. Git ignore rules do not protect files already tracked: do not stage a populated `parts.csv` template.

Configuration is in the constants near the top of the script or the first notebook code cell. `examples/config.example.json` is explanatory only and is not read automatically. Set `INPUT_CSV`, `OUTPUT_CSV`, `HISTORY_CSV`, timeout and sleep range there. Relative paths resolve from the working directory; the supplied launchers set it to the repository root.

Input is read as strings, but pandas' default missing-value recognition still treats values such as `NA` as missing. Repeated part numbers are retained. There is no login, API key, cookie file, persistent HTTP session, caching layer or database dependency.

## Deliberate execution

Open `open-jupyter.cmd` on Windows, or run `.venv/bin/python tools/launch.py notebook` on macOS/Linux. Select the environment's Python kernel. Review input and configuration, then run the four code cells in order. Opening the notebook alone does not run it. A fresh kernel avoids cached state from unrelated experiments.

For the script, Windows `run.ps1` calls the environment interpreter. The portable equivalent is `python tools/launch.py scrape`, using the intended environment's Python. This makes live requests. Running the notebook's last cell again starts a new output session.

Outputs are `rockauto_results.csv` (replaced for each session) and `rockauto_history.csv` (appended). Columns, in order: `searched_partnum`, `source_url`, `manufacturer`, `manufacturer_number`, `category`, `details`, `price_raw`, `price_value`, `date`. The date is the machine's local date, not UTC. Preserve any wanted session output before running again.

## Known behavior and review points

- Results are deleted before the input is validated. A bad or missing input can erase the prior session output.
- Result and history appends are separate; an interruption can leave them different. Existing history schemas are not migrated.
- No-results pages and request errors produce console messages but no persisted status row.
- The immediate-next-table-row fallback can borrow details/category from another product. Price parsing assumes comma thousands separators and decimal dots.
- No exact product identity check, pagination, retry, block detection, currency field, availability field or price-change calculation is implemented.
- Listing totals can include a refundable core charge. Blank price does not itself encode a reason such as out of stock.

Test changes offline first. Check selectors and a deliberately authorized small live sample before a large batch. Dependency imports and offline fixtures cannot establish current website compatibility.
