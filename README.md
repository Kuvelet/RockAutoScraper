# RockAuto Part Search & Price Scraping

**A Python workflow that turns a list of part numbers into dated retailer listings, with prices, product details, and source links available for review.**

Researching a part can mean reviewing several manufacturers and related listings. I built this scraper to collect that information consistently, keeping each search connected to the products it returned. The result is a current-run CSV and a cumulative observation history for spreadsheet review or later analysis.

## The business problem

A price alone is not enough to understand a parts listing. A researcher also needs the manufacturer, the number shown on the listing, its description, and the original page. A search can return several products, so recording only the requested number can obscure what was actually priced.

## What I built

The scraper accepts a part-number list and collects manufacturer listings from each search page. Every row retains the searched number, listed manufacturer and part number, category, details, source URL, price text, numeric price, and local calendar date.

When a search returns multiple manufacturers, each listing becomes its own row. Listings without a price remain visible with blank price fields. Two outputs support different review tasks:

- **Current-run results:** listings collected during the latest run.
- **Cumulative history:** observations appended across runs, including repeated searches.

## How it works

1. **Read the research list.** Load part numbers from CSV and process each nonblank input in order.
2. **Retrieve the search page.** Build an encoded search URL and request its HTML, with a timeout and pauses between inputs.
3. **Extract the listings.** Locate manufacturer rows, collect their identifiers and details, and retain both displayed and numeric prices.
4. **Save the observations.** Add the searched number, URL, and date, then append the rows to both outputs before continuing.

Each run searches the list again. Keeping repeated observations is intentional: the history records what was collected on each occasion, rather than treating a previously seen part as finished.

## Technologies and system design

| Technology | Role |
|---|---|
| Python | Coordinates searches, pacing, extraction, and saving |
| Requests | Retrieves search-page HTML |
| BeautifulSoup and lxml | Locate and read product-listing elements |
| pandas and CSV | Organize the input and nine-column output |
| JupyterLab | Provides the notebook interface alongside the Python script |

The workflow connects **part-number input → HTML retrieval → listing extraction → current results and history**. Saving after each input keeps completed work from remaining only in memory.

## My contribution

I defined the research workflow and refined its fields and saving behavior through development with AI coding assistance. My decisions included separating requested and listed identifiers, retaining repeated observations, using a date-only field, and saving each search's results immediately. I also reviewed a small live sample against its source pages to check how the records should be interpreted.

## Why it matters

The output gives price research a traceable starting point: a reviewer can filter listings, inspect descriptions, and return to the source page. Product equivalence still requires review, and displayed totals can include a core charge—a deposit refunded when the old part is returned. Keeping the original identifiers and price text supports that review before observations are used in comparisons.

## Current scope

The repository contains the complete script and notebook, documentation, and offline tests. A December 10, 2026 three-query live check collected **12 listings: nine priced and three whose source rows indicated out of stock**. The public suite has **12 passing offline tests** covering extraction, output handling, repeated inputs, and failure behavior. This evidence describes the checked sample and software behavior; it does not establish large-batch coverage or current website compatibility.

## Technical review

- [Scraper implementation](rockauto_scraper.py) and [notebook](RockAutoScraper.ipynb)
- [Validation evidence](docs/VALIDATION.md) and [documented implementation behavior](docs/RECREATE.md#known-behavior-and-review-points)
- [Source provenance and public adaptations](docs/PROVENANCE.md)
- [The five-site collection project](https://kuvelet.github.io/portfolio/scraping/)
