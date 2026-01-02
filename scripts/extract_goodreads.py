import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
import os

# SETUP

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)

USER_ID = "84900608"
SHELF = "read"
BASE_URL = f"https://www.goodreads.com/review/list/{USER_ID}"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

books = []
page = 1

print(f"Starting extraction for User {USER_ID}...")

while True:
    print(f"Scraping page {page}...")
    params = {
        "shelf": SHELF,
        "per_page": 100,
        "page": page,
        "print": True,  # Returns a cleaner print-friendly version
    }

    response = requests.get(BASE_URL, headers=headers, params=params)

    if response.status_code != 200:
        print("Error fetching page")
        break

    soup = BeautifulSoup(response.content, "lxml")

    # Goodreads table rows have class "bookalike"
    rows = soup.find_all("tr", class_="bookalike")

    if not rows:
        print("No more books found.")
        break

    for row in rows:
        try:
            # Extract basic data using CSS selectors
            title = row.find("td", class_="field title").find("a").text.strip()
            author = row.find("td", class_="field author").find("a").text.strip()

            # Extract page count (needs regex cleaning)
            pages_text = row.find("td", class_="field num_pages").text.strip()
            pages = (
                int(re.search(r"\d+", pages_text).group())
                if re.search(r"\d+", pages_text)
                else 0
            )

            # Extract Rating (User's rating)
            rating_stars = row.find("td", class_="field rating").find_all(
                "span", class_="staticStar p10"
            )
            rating = len(rating_stars)

            # Extract Date Read
            date_text = row.find("td", class_="field date_read").find(
                "span", class_="date_read_value"
            )
            date_read = date_text.text.strip() if date_text else None

            books.append(
                {
                    "title": title,
                    "author": author,
                    "pages": pages,
                    "rating": rating,
                    "date_read": date_read,
                }
            )
        except AttributeError:
            continue

    page += 1
    time.sleep(1)  # Be polite to the server

# Save to CSV
df = pd.DataFrame(books)
seeds_path = os.path.join(
    project_root, "reading_stats", "seeds", "goodreads_history.csv"
)
df.to_csv(seeds_path, index=False)
print(f"Success! Extracted {len(df)} books to {seeds_path}")
