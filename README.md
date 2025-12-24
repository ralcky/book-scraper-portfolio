# Books to Scrape - Web Scraper

This project is a resilient web scraper built to extract book data from [books.toscrape.com](http://books.toscrape.com).

## Prerequisites

- Python 3.8+
- internet connection

## Setup

1. **Create a Virtual Environment**:
   ```powershell
   python -m venv venv
   ```

2. **Activate the Virtual Environment**:
   - Windows (PowerShell):
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - Windows (Command Prompt):
     ```cmd
     venv\Scripts\activate.bat
     ```
   - MacOS/Linux:
     ```bash
     source venv/bin/activate
     ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the scraper to generate `books_data.csv`:

```bash
python scraper.py
```

The scraper includes polite delays to respect the target server.

## Output Format

The output `books_data.csv` will contain:
- **Title**: text
- **Price**: float (e.g., 23.99)
- **Availability**: string (e.g., "In stock")
- **Rating**: integer (1-5)
