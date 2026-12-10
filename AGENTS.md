# RockAutoScraper continuation guide

Read README.md, docs/RECREATE.md, docs/PROVENANCE.md, docs/VALIDATION.md and PROJECT_CONTEXT.json before changing this project. These files contain the context needed on a new computer; no earlier chat or sibling repository is required.

The complete current algorithm is in rockauto_scraper.py and the four code cells of RockAutoScraper.ipynb. The CLI adds a main wrapper to the notebook runner. Keep changes to these two forms consistent. The notebook configuration is independent of the script configuration; neither loads examples/config.example.json.

Recreate an environment from the committed requirements and instructions, never by copying an old .venv. The verified Windows environment used Python 3.14.5. requirements-validated-windows.txt records its full package set; direct requirements are separately pinned. Do not claim cross-platform installation has been tested.

Preserve the chosen behavior unless the current user asks to change it: lowercase partnum input; nine-column output order; local date only; search every nonblank input every run; no result deduplication, cache, resume or skipping; immediate append to current results and history. The current results file is cleared before input validation. This known defect is intentionally characterized, not hidden.

Offline tests must block networking and use fictional fixtures. Browser/HTTP access, package installs, and publication require scope from the current request. Opening the notebook must not execute cells. Live results, personal inputs and virtual environments are ignored by Git; never commit cookies or business datasets. The root parts.csv is a header-only template.

Keep that tracked template empty when using private data: create ignored parts.local.csv and change INPUT_CSV. Git ignore rules do not protect populated tracked files. Review the actual staged content before publishing.

Keep the public README focused on the project story, technologies, contribution, usefulness and honest status. Put detailed recreation commands in docs/RECREATE.md. Show proposed public copy for review before publication when continuing the original publishing task. Do not invent impact figures, production-readiness claims or sole authorship.
