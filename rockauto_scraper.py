"""RockAuto scraper: launcher adaptation of original T036 assistant cells.
See docs/PROVENANCE.md for source and public packaging changes. No scraper logic or bug fixes added.
Run deliberately: this writes CSVs and deletes the previous session results.
"""

# !pip install requests beautifulsoup4 lxml pandas

import os
import re
import time
import random
from urllib.parse import urlencode
from datetime import datetime

import requests
from bs4 import BeautifulSoup
import pandas as pd

# -------- Config --------
BASE_URL = "https://www.rockauto.com/en/partsearch/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}
REQUEST_TIMEOUT = 30
SLEEP_RANGE_SEC = (3.0, 7.0)   # polite delay

# Files
INPUT_CSV     = "parts.csv"                # must have a column 'partnum'
OUTPUT_CSV    = "rockauto_results.csv"     # this session only (we clear it at start)
HISTORY_CSV   = "rockauto_history.csv"     # append across sessions, never cleared

# Column order you want
desired_order = [
    "searched_partnum",
    "source_url",
    "manufacturer",
    "manufacturer_number",
    "category",
    "details",
    "price_raw",
    "price_value",
    "date",
]

# RockAuto total price span id pattern (e.g., dtotal[326][v])
PRICE_TOTAL_ID_RE = re.compile(r"^dtotal\[\d+\]\[v\]$")

def build_search_url(partnum: str) -> str:
    qs = urlencode({"partnum": partnum})
    return f"{BASE_URL}?{qs}"

def parse_price(text: str):
    if not text:
        return None
    cleaned = re.sub(r"[^0-9\.,]", "", text).replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None

def extract_category_from_text(text: str) -> str | None:
    """Extract text after 'Category:' (case/spacing tolerant)."""
    if not text:
        return None
    m = re.search(r"category\s*:\s*(.+)", text, flags=re.IGNORECASE)
    return m.group(1).strip() if m else None

def find_category_for_row(listing_tr: BeautifulSoup) -> str | None:
    """Category may be in the listing row or the immediate footnote row beneath it."""
    same_row_span = listing_tr.select_one("span.listing-footnote-text")
    if same_row_span:
        cat = extract_category_from_text(same_row_span.get_text(strip=True))
        if cat:
            return cat

    sib = listing_tr.find_next_sibling(lambda tag: tag.name == "tr")
    if sib:
        footnote_span = sib.select_one("span.listing-footnote-text")
        if footnote_span:
            cat2 = extract_category_from_text(footnote_span.get_text(strip=True))
            if cat2:
                return cat2
    return None

def collect_details_text(container: BeautifulSoup) -> list[str]:
    """Collect texts from spans like <span class='span-link-underline-remover'>...</span>."""
    if not container:
        return []
    items = []
    for sp in container.select("span.span-link-underline-remover"):
        t = sp.get_text(strip=True)
        if t:
            items.append(t)
    # de-duplicate while preserving order
    seen, out = set(), []
    for it in items:
        if it not in seen:
            seen.add(it)
            out.append(it)
    return out

def find_details_for_row(listing_tr: BeautifulSoup) -> str | None:
    """Details may be in the same row or the footnote row beneath it."""
    details = collect_details_text(listing_tr)
    if not details:
        sib = listing_tr.find_next_sibling(lambda tag: tag.name == "tr")
        if sib:
            details = collect_details_text(sib)
    return " | ".join(details) if details else None

def scrape_one_page(page_url: str) -> list[dict]:
    """Scrape one RockAuto search page and return rows."""
    resp = requests.get(page_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    today = datetime.now().date().isoformat()
    out_rows = []

    # Anchor on manufacturer; then work within the same <tr>
    for mfg in soup.select("span.listing-final-manufacturer"):
        manufacturer = mfg.get_text(strip=True)
        row = mfg.find_parent("tr")
        if row is None:
            continue

        # Manufacturer's part number
        partnum_el = row.select_one("span.listing-final-partnumber")
        manufacturer_number = partnum_el.get_text(strip=True) if partnum_el else None

        # Total price (id like dtotal[###][v])
        price_span = row.find("span", id=PRICE_TOTAL_ID_RE)
        price_raw  = price_span.get_text(strip=True) if price_span else None
        price_val  = parse_price(price_raw)

        # Category & Details
        category = find_category_for_row(row)
        details  = find_details_for_row(row)

        out_rows.append({
            "manufacturer": manufacturer,
            "manufacturer_number": manufacturer_number,
            "category": category,
            "details": details,
            "price_raw": price_raw,
            "price_value": price_val,
            "date": today,
        })

    return out_rows

def scrape_for_part(partnum: str) -> pd.DataFrame:
    """Scrape one searched part number; tag with partnum + source_url."""
    url  = build_search_url(partnum)
    rows = scrape_one_page(url)
    for r in rows:
        r["searched_partnum"] = partnum
        r["source_url"] = url
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.reindex(columns=desired_order)
    return df


def main():
    # 0) Clear this session's OUTPUT_CSV so it starts fresh
    if os.path.exists(OUTPUT_CSV):
        os.remove(OUTPUT_CSV)
        print(f"Cleared previous session file: {OUTPUT_CSV}")
    
    # 1) Load input part numbers
    parts_df = pd.read_csv(INPUT_CSV, dtype=str)
    if "partnum" not in parts_df.columns:
        raise ValueError("Input CSV must contain a header column named 'partnum'.")
    
    parts = parts_df["partnum"].fillna("").map(str).str.strip().tolist()
    print(f"Parts in list: {len(parts)}")
    
    # 2) Scrape & append incrementally to BOTH files
    for i, part in enumerate(parts, start=1):
        if not part:
            continue
        print(f"[{i}/{len(parts)}] {part}")
    
        try:
            df_part = scrape_for_part(part)
            if df_part.empty:
                print("  - No rows found.")
            else:
                print(f"  - Found {len(df_part)} row(s).")
    
                # Append immediately to this session's results
                write_header_results = not os.path.exists(OUTPUT_CSV)
                df_part.to_csv(
                    OUTPUT_CSV,
                    mode="a",
                    header=write_header_results,
                    index=False,
                    encoding="utf-8",
                )
    
                # Append immediately to the long-term history
                write_header_history = not os.path.exists(HISTORY_CSV)
                df_part.to_csv(
                    HISTORY_CSV,
                    mode="a",
                    header=write_header_history,
                    index=False,
                    encoding="utf-8",
                )
    
        except KeyboardInterrupt:
            print("\nInterrupted by user. Everything up to this point is saved in:")
            print(" -", OUTPUT_CSV)
            print(" -", HISTORY_CSV)
            raise
        except Exception as e:
            print(f"  ! Error: {e}")
    
        # Polite delay
        time.sleep(random.uniform(*SLEEP_RANGE_SEC))
    
    print("\nRun complete.")
    print("This session's results:", OUTPUT_CSV)
    print("All-time history:", HISTORY_CSV)


if __name__ == "__main__":
    main()
