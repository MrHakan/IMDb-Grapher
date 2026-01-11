# IMDb Grapher

A Python CLI tool to visualize IMDb ratings for TV shows as a heatmap.

## Features
- Scrapes **all seasons** of a TV show.
- Robustly handles IMDb's dynamic pages (including new Next.js layout).
- Generates a **Season x Episode heatmap**.
- Command-line interface for easy use.

## Usage

1. Install dependencies:
   ```bash
   pip install requests beautifulsoup4 matplotlib numpy
   ```

2. Run the script with an IMDb Show ID (e.g., `tt0903747` for Breaking Bad):
   ```bash
   python imdb_grapher.py tt0903747
   ```
   
   Or use a URL:
   ```bash
   python imdb_grapher.py "https://www.imdb.com/title/tt0903747/"
   ```

3. Check the output file `imdb_heatmap.png`.

### Options
- `-o`, `--output`: Specify output filename (default: `imdb_heatmap.png`)
  ```bash
  python imdb_grapher.py tt0903747 -o breaking_bad.png
  ```
