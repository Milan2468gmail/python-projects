"""Web Scraper + Report Generator.

Scrapes quotes from https://quotes.toscrape.com (a site made for scraping practice),
cleans the data with Pandas, saves a CSV, and creates charts + a text report.

Install:  pip install requests beautifulsoup4 pandas matplotlib
Run:      python web_scraper_report.py
Output:   output/quotes.csv, output/report.txt, output/top_authors.png, output/top_tags.png
"""
import os
import time
from collections import Counter

import matplotlib
matplotlib.use("Agg")  # save charts without needing a display
import matplotlib.pyplot as plt
import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com"
OUTPUT_DIR = "output"
MAX_PAGES = 10
HEADERS = {"User-Agent": "Mozilla/5.0 (educational scraper project)"}


def scrape_page(url):
    """Return (list of quote dicts, relative url of next page or None)."""
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    rows = []
    for block in soup.select("div.quote"):
        rows.append({
            "text": block.select_one("span.text").get_text(strip=True),
            "author": block.select_one("small.author").get_text(strip=True),
            "tags": ",".join(t.get_text(strip=True) for t in block.select("a.tag")),
        })

    next_link = soup.select_one("li.next a")
    return rows, (next_link["href"] if next_link else None)


def scrape_all():
    all_rows, next_url, pages = [], "/", 0
    while next_url and pages < MAX_PAGES:
        print(f"Scraping page {pages + 1}: {BASE_URL}{next_url}")
        try:
            rows, next_url = scrape_page(BASE_URL + next_url)
        except requests.RequestException as e:
            print("Request failed:", e)
            break
        all_rows.extend(rows)
        pages += 1
        time.sleep(1)  # be polite to the server
    return pd.DataFrame(all_rows), pages


def clean(df):
    df = df.drop_duplicates(subset="text").copy()
    df["text"] = df["text"].str.strip("\u201c\u201d\" ")
    df["word_count"] = df["text"].str.split().str.len()
    return df.reset_index(drop=True)


def make_charts(df):
    top_authors = df["author"].value_counts().head(10)
    plt.figure(figsize=(9, 5))
    top_authors.sort_values().plot(kind="barh", color="steelblue")
    plt.title("Top 10 Authors by Number of Quotes")
    plt.xlabel("Quotes")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "top_authors.png"))
    plt.close()

    tags = Counter(t for row in df["tags"] for t in row.split(",") if t)
    top_tags = pd.Series(dict(tags.most_common(10)))
    plt.figure(figsize=(9, 5))
    top_tags.sort_values().plot(kind="barh", color="seagreen")
    plt.title("Top 10 Tags")
    plt.xlabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "top_tags.png"))
    plt.close()
    return top_authors, top_tags


def write_report(df, pages, top_authors, top_tags):
    lines = [
        "QUOTES SCRAPING REPORT",
        "=" * 30,
        f"Source: {BASE_URL}",
        f"Pages scraped: {pages}",
        f"Total unique quotes: {len(df)}",
        f"Unique authors: {df['author'].nunique()}",
        f"Average quote length: {df['word_count'].mean():.1f} words",
        f"Longest quote: {df['word_count'].max()} words",
        "",
        "Top 5 authors:",
    ]
    lines += [f"  {a}: {n}" for a, n in top_authors.head(5).items()]
    lines += ["", "Top 5 tags:"]
    lines += [f"  {t}: {n}" for t, n in top_tags.head(5).items()]

    with open(os.path.join(OUTPUT_DIR, "report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df, pages = scrape_all()
    if df.empty:
        print("No data scraped. Check your internet connection.")
        return
    df = clean(df)
    df.to_csv(os.path.join(OUTPUT_DIR, "quotes.csv"), index=False, encoding="utf-8")
    top_authors, top_tags = make_charts(df)
    write_report(df, pages, top_authors, top_tags)
    print(f"\nDone. Files saved in ./{OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
