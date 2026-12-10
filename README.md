# RockAuto Part Search & Price Collection

Collect manufacturer listings and prices for a list of part numbers, with a fresh results file for each run and a cumulative observation history.

## The business problem

Researching parts across retailer listings involves more than copying a price. A search can return several brands and related part numbers, each with its own description and price. Keeping those details together makes the results easier to review and use in later pricing analysis.

This project turns a list of part numbers into structured CSV records while retaining the distinction between the requested number and the number shown on each listing.

## What I built

A Python scraper with a Jupyter notebook interface that searches RockAuto for each input part number and collects the returned manufacturer listings. Each observation includes the source URL, manufacturer, listed part number, category, details, price text, numeric price, and local calendar date.

For example, a search for `DEMO-100` might produce both `DEMO-100` and `DEMO-100-ALT`. Both remain visible so a reviewer can decide whether the second listing is relevant. These identifiers are fictional; the scraper does not establish that different numbers are interchangeable.

| Searched number | Listed number | Manufacturer | Numeric price |
|---|---|---|---:|
| DEMO-100 | DEMO-100 | Example Brand | 24.50 |
| DEMO-100 | DEMO-100-ALT | Alternate Brand | — |

Illustrative rows only. [Complete example](examples/output.example.csv).

## How it works

1. Read the part-number list and start a new session results file.
2. Request one search page for each nonblank input.
3. Extract manufacturer listings and their associated fields from the HTML.
4. Attach the searched number, source URL, and date.
5. Append each nonempty result to both the session file and the cumulative history before moving to the next input.

Repeated inputs and observations are retained. Each new run searches the input list again; the history is a record of observations, not a deduplicated product master.

## Technologies and design

| Technology | Role |
|---|---|
| Python | Sequential workflow, input handling, and pacing |
| Requests | Retrieve search-page HTML |
| BeautifulSoup with lxml | Locate listing rows and extract their fields |
| pandas and CSV | Shape the nine-column output and append results |
| JupyterLab | Inspect and run the workflow in notebook cells |

```mermaid
flowchart LR
    A[Part-number CSV] --> B[HTTP search request]
    B --> C[HTML listing extraction]
    C --> D[Tagged observation rows]
    D --> E[Current-run CSV]
    D --> F[Cumulative history CSV]
```

Saving after each input reduces the amount of completed work held only in memory. The two output writes are separate operations, so this is not a transactional guarantee.

## My contribution

I defined the part-search workflow and refined the required fields, date format, and persistence behavior through iterative development with AI coding assistance. I chose to retain repeated observations, keep requested and listed part numbers separate, and save each part's results immediately. I also reviewed a small live sample to distinguish successful extraction from correct product matching.

## Why it matters

The output creates a traceable starting point for reviewing retailer listings and comparing observations over time. It brings the price, product description, searched identifier, and source together in one record. Price-change reporting and cross-retailer normalization are potential downstream uses; they are not implemented here. No measured time savings or commercial impact are claimed.

## Current status and limitations

A December 10, 2026 live test of three queries produced 12 listings: nine with prices and three whose source listings said out of stock. This bounded test does not establish large-batch reliability or exact product matching. No new live scrape was performed while preparing this repository.

Prices can include core charges, and the CSV has no currency or availability column. Missing prices remain blank. The parser has known next-row and number-format limitations. The previous session file is removed before input validation, failed searches leave no status row, and history writes are not transactional. These behaviors remain visible in the source and [technical notes](docs/RECREATE.md).

The repository contains the complete script, notebook, fictional examples, and offline tests. [Validation evidence](docs/VALIDATION.md), [source provenance](docs/PROVENANCE.md), and [recreation documentation](docs/RECREATE.md) provide the supporting detail.
