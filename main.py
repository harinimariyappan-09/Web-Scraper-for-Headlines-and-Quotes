"""
Web Scraper for Headlines & Quotes
Fetches website content with requests, extracts it with BeautifulSoup,
and saves clean data as JSON or TXT.
"""
import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict

import requests
from bs4 import BeautifulSoup

DEFAULT_URLS = {
    "headlines": "https://news.ycombinator.com/",
    "quotes": "https://quotes.toscrape.com/",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0; educational project)"
}


def fetch_html(url: str) -> str:
    """Send an HTTP GET request and return the page HTML."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        return response.text
    except requests.exceptions.Timeout as exc:
        raise RuntimeError("The website took too long to respond. Try again.") from exc
    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(f"Website returned an HTTP error: {exc}") from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Could not connect to the website: {exc}") from exc


def scrape_headlines(html: str) -> List[Dict[str, str]]:
    """Extract technology/news headlines from a Hacker News-style page."""
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for link in soup.select(".titleline > a"):
        title = link.get_text(" ", strip=True)
        url = link.get("href", "").strip()
        if title:
            results.append({"title": title, "url": url})
    return results


def scrape_quotes(html: str) -> List[Dict[str, str]]:
    """Extract quote text and author from a Quotes to Scrape-style page."""
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for item in soup.select("div.quote"):
        quote_tag = item.select_one("span.text")
        author_tag = item.select_one("small.author")
        if quote_tag:
            results.append({
                "quote": quote_tag.get_text(" ", strip=True),
                "author": author_tag.get_text(" ", strip=True) if author_tag else "Unknown",
            })
    return results


def save_results(data: list, output_format: str, output_dir: Path) -> Path:
    """Save scraped records to a JSON or plain-text file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"scraped_data.{output_format}"

    if output_format == "json":
        output_path.write_text(
            json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8"
        )
    else:
        lines = []
        for index, item in enumerate(data, start=1):
            lines.append(f"{index}.")
            for key, value in item.items():
                lines.append(f"   {key.capitalize()}: {value}")
            lines.append("")
        output_path.write_text("\n".join(lines), encoding="utf-8")

    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract headlines or quotes from a website and save them."
    )
    parser.add_argument(
        "--type", choices=["headlines", "quotes"], default="headlines",
        help="Choose what to scrape (default: headlines)."
    )
    parser.add_argument(
        "--url", help="Website URL. Uses the matching demo website if omitted."
