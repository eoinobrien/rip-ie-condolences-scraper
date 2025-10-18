# RIP.ie Condolence Scraper

A Python CLI tool to scrape condolences from RIP.ie obituary pages.

## Features

- Scrape condolences from any RIP.ie obituary
- Support for pagination (all pages or specific number of pages)
- Multiple output formats: JSON, CSV, TXT
- Rate limiting to be respectful to the website
- Automatic URL conversion from obituary URL to condolences API

## Installation

### Option 1: Direct Installation (Recommended)

1. Clone or download this repository
2. Navigate to the project directory
3. Install in development mode:

```bash
# Navigate to project directory
cd c:\Users\eoobrien\gitrepos\rip-ie-condolences

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install the package in development mode
pip install -e .
```

### Option 2: Install Dependencies Only

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
# Using standard obituary URL
rip-scraper "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"

# Using condolences page URL
rip-scraper "https://rip.ie/death-notice/condolences/john-ryan-dublin-ranelagh-100000"

# Or if not installed as package:
python rip_scraper.py "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"
```

### Advanced Usage

```bash
# Scrape all pages
rip-scraper -a "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"

# Save as CSV
rip-scraper -f csv -o condolences.csv "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"

# Scrape maximum 5 pages
rip-scraper -a -m 5 "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"

# Custom records per page (max 60)
rip-scraper -r 30 "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"

# Save as text file with custom name
rip-scraper -f txt -o "condolences_john_ryan" "https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000"
```

### CLI Options

- `--output, -o`: Output file name (default: condolences.json)
- `--format, -f`: Output format - json, csv, or txt (default: json)
- `--all-pages, -a`: Scrape all pagination pages
- `--max-pages, -m`: Maximum number of pages to scrape
- `--records-per-page, -r`: Number of records per page (default: 60, max: 60)

## How It Works

1. **URL Parsing**: The tool extracts the death notice ID from the standard RIP.ie obituary URL
2. **GraphQL API**: Makes direct requests to RIP.ie's GraphQL API (`https://rip.ie/api/graphql`) with the `getCondolencesForDeathNotice` query
3. **Structured Data**: Receives clean, structured JSON data with condolence records, pagination info, and total counts
4. **Perfect Pagination**: Uses the API's built-in pagination with accurate page counts and remaining records
5. **Rate Limiting**: Includes 1-second delays between requests to be respectful
6. **Multiple Formats**: Outputs data in JSON, CSV, or human-readable text format

## Key Improvements

- **GraphQL API**: Uses RIP.ie's actual API instead of web scraping
- **Reliable Pagination**: Perfect pagination support with accurate page counts (e.g., "page 2 of 3, total: 150")
- **Clean Data**: Gets structured data directly from the API without HTML parsing
- **Unique IDs**: Each condolence has a unique ID for precise tracking
- **No Duplication**: API ensures no duplicate records across pages
- **Performance**: Much faster than HTML parsing
- **Robustness**: Less likely to break when website design changes

## URL Format

The tool accepts both RIP.ie URL formats:

**Standard obituary URLs:**
```
https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000
```

**Condolences page URLs:**
```
https://rip.ie/death-notice/condolences/john-ryan-dublin-ranelagh-100000
```

Both formats automatically extract the death notice ID (100000) to query the GraphQL API:
```graphql
query getCondolencesForDeathNotice($deathNoticeId: Float!, $list: ListInput!) {
  getCondolencesForDeathNotice(deathNoticeId: $deathNoticeId, query: $list) {
    records { id author message }
    perPage count page
  }
}
```

## Output Examples

### JSON Format
```json
[
  {
    "id": 12345678,
    "message": "My deepest sympathies to the family during this difficult time. John was a wonderful person who will be greatly missed.",
    "author": "Mary O'Sullivan"
  }
]
```

### CSV Format
```csv
id,message,author
12345678,"My deepest sympathies to the family during this difficult time. John was a wonderful person who will be greatly missed.","Mary O'Sullivan"
```

### Text Format
```
Condolence ID: 12345678
From: Mary O'Sullivan
Message: My deepest sympathies to the family during this difficult time. John was a wonderful person who will be greatly missed.
--------------------------------------------------
```

## Important Notes

- **Respectful Usage**: The tool includes rate limiting to avoid overwhelming the website
- **Terms of Service**: Ensure your usage complies with RIP.ie's terms of service
- **Data Privacy**: Handle scraped data responsibly as it contains personal information
- **Error Handling**: The tool includes comprehensive error handling for network issues and parsing errors

## Requirements

- Python 3.8 or higher
- Internet connection
- Dependencies: requests, click

## License

This tool is for educational and personal use. Please respect RIP.ie's terms of service and use responsibly.