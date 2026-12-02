# IMDb Grapher

A Python command-line tool that turns the IMDb episode ratings of a TV show into a season-by-episode heatmap image.

![Python](https://img.shields.io/badge/python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)](LICENSE)

![Example heatmap for Breaking Bad](imdb_heatmap.png)

*Example output for Breaking Bad (`tt0903747`).*

## Features

- Accepts an IMDb title ID (`tt0903747`) or any IMDb URL that contains one
- Detects the show's seasons and reads every season's episode list
- Plots a Season x Episode grid on a red-yellow-green 0-10 color scale; missing episodes stay white
- Writes the rating value into each cell when the show has fewer than 30 episodes per season and fewer than 20 seasons
- Saves a 300 DPI PNG (default `imdb_heatmap.png`, configurable with `-o`)

## Requirements

- Python 3
- `requests`, `beautifulsoup4`, `matplotlib`, `numpy`

## Quick start

```bash
git clone https://github.com/MrHakan/IMDb-Grapher.git
cd IMDb-Grapher
pip install requests beautifulsoup4 matplotlib numpy
python imdb_grapher.py tt0903747
```

Use a URL instead of an ID:

```bash
python imdb_grapher.py "https://www.imdb.com/title/tt0903747/"
```

Choose the output file:

```bash
python imdb_grapher.py tt0903747 -o breaking_bad.png
```

| Argument | Description |
| --- | --- |
| `show_id` | IMDb show ID (e.g. `tt0903747`) or URL |
| `-o`, `--output` | Output image file (default: `imdb_heatmap.png`) |

## How it works

1. Loads the show page to get the title, then the season 1 episode page.
2. Reads the JSON that IMDb embeds in its pages (`__NEXT_DATA__`) to get the list of seasons.
3. Loads each season's episode page and collects the episode number, title and average rating. Episodes without a rating are skipped.
4. Builds a NumPy grid and renders it with Matplotlib.

The scraper depends on IMDb's current page layout. If IMDb changes how it embeds
episode data, the tool reports that no episodes were found.

## Use responsibly

The tool makes one request per season plus two for the show itself. Respect
IMDb's [conditions of use](https://www.imdb.com/conditions) and keep usage personal.

## License

MIT. See [LICENSE](LICENSE).
