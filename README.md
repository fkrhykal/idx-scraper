# IDX Scraper

A Python-based utility to scrape, download, and organize publicly listed company (emiten) profiles and financial report filings (Inline XBRL/iXBRL zip files) from the **Indonesia Stock Exchange (IDX)**.

## Features

- **Company Profiles Scraper**: Fetch details of listed companies (emitens) including addresses, divisions, sectors, contact info, and registration dates.
- **Financial Report Downloader**: Search financial reports by company code, year, and period, and automatically download the `inlineXBRL.zip` files.
- **Storage Abstractions**: Flexible storage interface to persist financial reports locally on the file system or in-memory (useful for testing).
- **Taxonomy & Sector Mapping**: Standard IDX classification mappings provided under `data/`.

## Project Structure

- **`scripts/`**
  - `emiten_scraper.py`: Core logic for requesting company profiles using `cloudscraper`.
  - `report_scraper.py`: Handles financial report queries, parses attachments, and handles iXBRL downloads.
  - `emiten_scraper_test.py` & `report_scraper_test.py`: Pytest suite for scraper logic.
- **`data/`**
  - `emiten_classification.json`: Maps listed companies to their corresponding sectors and sub-sectors.
  - `ixbrl_classification.json`: Taxonomy of industries and sectors.
  - `ixbrl_entrypoint.json`: Mapping of financial statement section IDs based on industry type.
- **`emiten_classification.ipynb`**: Notebook that groups company profiles and exports the JSON classifications.
- **`sector_mapping.ipynb`**: Workspace for exploring sector-specific datasets.

## Installation & Setup

This project uses `uv` for python package management.

1. Ensure you have Python 3.12+ and `uv` installed.
2. Sync the project dependencies:
   ```bash
   uv sync
   ```

## Usage

### 1. Fetching Company Profiles

```python
from scripts.emiten_scraper import get_emitens

# Retrieve first 10 listed company profiles
response = get_emitens(length=10)
for emiten in response['data']:
    print(emiten['KodeEmiten'], "-", emiten['NamaEmiten'])
```

### 2. Downloading Financial Reports (iXBRL)

```python
from pathlib import Path
from scripts.report_scraper import get_financial_reports, get_ixbrl_attachment, download_ixbrl, FileSystemIXBRLStorage

# Search BBCA audit report for 2022
reports = get_financial_reports("BBCA", year=2022, periode="audit")

if reports["ResultCount"] > 0:
    attachments = reports["Results"][0]["Attachments"]
    ixbrl = get_ixbrl_attachment(attachments)
    
    if ixbrl:
        storage = FileSystemIXBRLStorage(path=Path("data/"))
        filename = download_ixbrl(ixbrl, storage=storage)
        print(f"Downloaded iXBRL to data/{filename}")
```

## Running Tests

Verify the project is set up correctly by running the tests using pytest:

```bash
uv run pytest
```
