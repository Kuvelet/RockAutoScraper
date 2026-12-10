# RockAuto Part Search & Price Scraping

Python scraper for RockAuto part-number searches. Collects manufacturer listings and saves current-run results and cumulative history as CSV files.

## Input and output

Input is a CSV with a `partnum` column. Each returned listing becomes a row containing the requested number, manufacturer, listed part number, category, details, source URL, price text, numeric price, and local calendar date. Listings without an extracted price retain blank price fields.

- `rockauto_results.csv`: results from the current run, cleared at startup.
- `rockauto_history.csv`: observations appended across runs, including repeated searches.

Requested and returned part numbers remain separate. The scraper does not verify product equivalence. Displayed totals can include a core charge, a deposit refunded when the old part is returned.

## Implementation

The script requests each search page, extracts its manufacturer rows, and appends the results to both files before continuing. Inputs are processed sequentially, with timeouts and pauses between requests. Each run processes the input list again; there is no saved progress checkpoint.

| Technology | Use |
|---|---|
| Python | Search loop, pacing, and extraction |
| Requests | Search-page HTML retrieval |
| BeautifulSoup / lxml | Product-listing parsing |
| pandas | Input reading and CSV output |
| JupyterLab | Notebook interface to the same code |

## My work

I defined the input and output fields, separated requested and listed identifiers, and refined incremental saving and repeated-search behavior. Development used AI coding assistance, with a small live sample reviewed against the source pages.

## Verification

Recorded validation includes 12 passing offline tests for extraction, file handling, repeated inputs, and failure behavior. A December 10, 2026 check used three queries and returned 12 listings: nine priced and three marked out of stock at the source. These checks cover the documented cases, not current compatibility with every search result.

## References

- [Python source](rockauto_scraper.py) and [notebook](RockAutoScraper.ipynb)
- [Validation evidence](docs/VALIDATION.md)
- [Implementation behavior and review points](docs/RECREATE.md#known-behavior-and-review-points)
- [Source provenance and public adaptations](docs/PROVENANCE.md)
- [Five-scraper project overview](https://kuvelet.github.io/portfolio/scraping/)
