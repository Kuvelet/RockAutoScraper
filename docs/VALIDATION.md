# Validation evidence

Public package preparation: December 10, 2026. Tests used the existing Windows Python 3.14.5 RockAuto environment; no package installation or live request was performed for this preparation.

The new public test suite passes **12 offline tests**. It runs actual scraper functions against fictional HTML and temporary CSVs, mocks HTTP responses, blocks network connections, and removes sleep delays. Checks cover extraction and output columns, URL encoding, missing prices, repeated inputs, cumulative history, empty/error results, and intentionally preserved defects: early output deletion, pandas missing-value identifiers, adjacent-row leakage, number-format assumptions, and nontransactional writes.

Command: `python -m unittest discover -s tests -v` using the installed runtime dependencies. These tests are more than syntax checks but are not current-site tests.

The separately authorized earlier live test on December 10 searched three identifiers and returned 12 listings: nine priced, three with no extracted price whose corresponding page rows said out of stock. Several listed part numbers differed from the requested numbers. One displayed total included a core charge. This establishes only that small observed sample; it does not establish exact part equivalence, currency normalization, broad selector coverage or reliability at scale. Full fetched pages and local run records remain outside this public package.

The public Python syntax, unexecuted notebook structure and original code-cell equality are checked separately during release review. No scraper code behavior was repaired while preparing the public copy. Exact historical dependency versions were unavailable; the supplied pins record the newer, actually installed Windows environment.
