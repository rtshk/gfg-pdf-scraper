# GeeksforGeeks to PDF Scraper

A high-performance Python script to scrape tutorials and articles from GeeksforGeeks and compile them into cleanly formatted, ad-free PDF documents. The script uses Playwright to render pages fully, trigger lazy-loaded images by scrolling, and save the content elegantly.

## Features

- **Concurrent Downloading:** Leverages `asyncio` and Playwright's `async_api` with a Semaphore to download multiple PDFs simultaneously.
- **Lazy-Loaded Images Support:** Automatically scrolls through the page and forces image sources to load, ensuring no missing graphics in your PDFs.
- **Clean PDFs:** Blocks trackers, ads (`googlesyndication`, `doubleclick`), and unneeded multimedia to speed up network requests and keep the final PDFs clean.
- **Categorized Output:** Automatically creates numbered directories and cleanly named PDF files based on your provided dictionary.

## Prerequisites

- Python 3.8+
- [Playwright for Python](https://playwright.dev/python/)

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/rtshk/gfg-pdf-scraper.git
   cd gfg-pdf-scraper
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(If you don't have a `requirements.txt`, you just need to install playwright: `pip install playwright`)*

3. **Install Playwright Browsers:**
   ```bash
   playwright install chromium
   ```

## Usage

1. Open `scraper.py` in your favorite text editor.
2. Locate the `TOPICS` dictionary at the top of the file.
3. Replace the template with your desired syllabus. Format it as a nested dictionary where the top-level keys are the folder/chapter names, and the values are dictionaries mapping the article titles to their URLs.

### Example `TOPICS` structure:

```python
TOPICS = {
    "01. Introduction to Databases": {
        "01. What is a Database?": "https://www.geeksforgeeks.org/dbms/what-is-database/",
        "02. DBMS Architecture": "https://www.geeksforgeeks.org/dbms-architecture/"
    },
    "02. Advanced Concepts": {
        "01. ACID Properties": "https://www.geeksforgeeks.org/acid-properties-in-dbms/"
    }
}
```
*(Tip: Prefixing with numbers like `01.` ensures your folders and files are sorted sequentially by the OS!)*

4. Run the script:
   ```bash
   python scraper.py
   ```

5. The PDFs will be downloaded into an `output/` directory in the root of the project, organized neatly by topic.

## Configuration

- **Concurrency limit:** You can adjust the concurrent download limit by changing the value in `sem = asyncio.Semaphore(5)` inside `scraper.py`.
- **Output Directory:** Change the `OUTPUT_DIR = "output"` variable if you want files saved elsewhere.

## License

MIT License. See `LICENSE` for more information.
