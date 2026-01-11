
import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
import argparse
import logging
import re
from typing import List, Dict, Optional, Tuple

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)

class IMDbScraper:
    BASE_URL = "https://www.imdb.com"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }

    def __init__(self, show_id_or_url: str):
        self.show_id = self._extract_show_id(show_id_or_url)
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def _extract_show_id(self, input_str: str) -> str:
        
        match = re.search(r"tt\d+", input_str)
        if match:
            return match.group(0)
        raise ValueError(f"Could not extract IMDb Show ID from '{input_str}'")

    def _get_soup(self, url: str) -> Optional[BeautifulSoup]:
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            return None

    def get_show_title(self) -> str:
        
        url = f"{self.BASE_URL}/title/{self.show_id}/"
        soup = self._get_soup(url)
        if not soup:
            return "Unknown Show"
        
        h1 = soup.find("h1")
        if h1:
            return h1.text.strip()
        
        meta_title = soup.find("meta", property="og:title")
        if meta_title:
            return meta_title["content"].split(" (")[0]
            
        return "Unknown Show"

    def get_season_episodes(self, season: int) -> List[Dict]:
        
        url = f"{self.BASE_URL}/title/{self.show_id}/episodes?season={season}"
        logger.info(f"Scraping Season {season} ({url})...")
        soup = self._get_soup(url)
        if not soup:
            return []

        episodes = []
    def get_season_episodes(self, season: int) -> List[Dict]:
        
        url = f"{self.BASE_URL}/title/{self.show_id}/episodes?season={season}"
        logger.info(f"Scraping Season {season} ({url})...")
        soup = self._get_soup(url)
        if not soup:
            return []

        episodes = []
        
        next_data_tag = soup.find("script", id="__NEXT_DATA__")
        if next_data_tag:
            try:
                import json
                data = json.loads(next_data_tag.string)
                section = data.get("props", {}).get("pageProps", {}).get("contentData", {}).get("section", {})
                items = section.get("episodes", {}).get("items", [])
                
                if items:
                    for item in items:
                        try:
                            ep_num = int(item.get("episode", 0))
                            title = item.get("titleText", "Unknown")
                            rating = item.get("aggregateRating")
                            
                            if rating is not None:
                                episodes.append({
                                    "season": season,
                                    "episode": ep_num,
                                    "title": title,
                                    "rating": float(rating)
                                })
                        except (ValueError, TypeError):
                            continue
                    return episodes 
            except Exception as e:
                logger.warning(f"Failed to parse __NEXT_DATA__ JSON: {e}")

        episode_divs = soup.find_all("div", class_="info")
        
        if not episode_divs:
            episode_divs = soup.find_all("div", class_="ipc-title__text") # Weak signal
            pass

        if not episodes and not episode_divs:
             logger.warning(f"No episodes found for Season {season} via JSON or HTML.")
             return []

        
        return episodes

    def scrape_all(self) -> Tuple[str, List[Dict]]:
        
        title = self.get_show_title()
        logger.info(f"Found show: {title}")
        
        url = f"{self.BASE_URL}/title/{self.show_id}/episodes?season=1"
        soup = self._get_soup(url)
        seasons = [1]
        
        if soup:
             next_data_tag = soup.find("script", id="__NEXT_DATA__")
             if next_data_tag:
                 try:
                    import json
                    data = json.loads(next_data_tag.string)
                    section = data.get("props", {}).get("pageProps", {}).get("contentData", {}).get("section", {})
                    season_list = section.get("seasons", [])
                    if season_list:
                        seasons = sorted([int(s["value"]) for s in season_list if s["value"].isdigit()])
                        logger.info(f"Detected seasons from JSON: {seasons}")
                 except:
                     pass

        all_episodes = []
        for season in seasons:
            ep_data = self.get_season_episodes(season)
            all_episodes.extend(ep_data)
            
        return title, all_episodes

class IMDbVisualizer:
    @staticmethod
    def generate_heatmap(show_title: str, episodes: List[Dict], output_file: str):
        if not episodes:
            logger.warning("No data to plot.")
            return

        max_season = max(ep["season"] for ep in episodes)
        season_map = {s: i for i, s in enumerate(sorted(list(set(ep["season"] for ep in episodes))))}
        num_seasons = len(season_map)
        
        max_episode = max(ep["episode"] for ep in episodes)
        
        grid = np.full((num_seasons, max_episode), np.nan)
        
        for ep in episodes:
            s_idx = season_map.get(ep["season"])
            e_idx = ep["episode"] - 1 # 0-indexed
            if 0 <= e_idx < max_episode:
                grid[s_idx, e_idx] = ep["rating"]

        fig, ax = plt.figure(figsize=(12, 8)), plt.gca()
        
        cmap = plt.get_cmap("RdYlGn")
        
        current_cmap = cmap.copy()
        current_cmap.set_bad(color='white')

        im = ax.imshow(grid, cmap=current_cmap,  aspect='auto', vmin=0, vmax=10)
        
        sorted_seasons = sorted(season_map.keys())
        ax.set_yticks(range(len(sorted_seasons)))
        ax.set_yticklabels([f"S{s}" for s in sorted_seasons])
        
        ax.set_xticks(range(max_episode))
        ax.set_xticklabels([f"{i+1}" for i in range(max_episode)])
        
        ax.set_xlabel("Episode")
        ax.set_ylabel("Season")
        ax.set_title(f"IMDb Ratings Heatmap: {show_title}")
        
        plt.colorbar(im, label="Rating (0.0 - 10.0)")
        
        if max_episode < 30 and num_seasons < 20:
            for i in range(num_seasons):
                for j in range(max_episode):
                    val = grid[i, j]
                    if not np.isnan(val):
                        text_color = "black" if 4 < val < 8 else "white" 
                        ax.text(j, i, f"{val:.1f}", ha="center", va="center", color=text_color, fontsize=8)

        plt.tight_layout()
        plt.savefig(output_file, dpi=300)
        logger.info(f"Heatmap saved to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Generate a heatmap of IMDb TV show ratings.")
    parser.add_argument("show_id", help="IMDb Show ID (e.g., tt0903747) or URL")
    parser.add_argument("-o", "--output", default="imdb_heatmap.png", help="Output filename for the heatmap")
    
    args = parser.parse_args()
    
    try:
        scraper = IMDbScraper(args.show_id)
        title, data = scraper.scrape_all()
        
        if not data:
            logger.error("No episode data found. Check the Show ID or internet connection.")
            return

        IMDbVisualizer.generate_heatmap(title, data, args.output)
        
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()