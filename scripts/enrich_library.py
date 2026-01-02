import pandas as pd
import requests
import time
import os
import json

# --- CONFIG ---

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
seeds_dir = os.path.join(project_root, "reading_stats", "seeds")
INPUT_CSV = os.path.join(seeds_dir, "goodreads_history.csv")
OUTPUT_JSON = os.path.join(seeds_dir, "book_metadata.json")
OUTPUT_CSV = os.path.join(seeds_dir, "book_metadata.csv")
GOOGLE_BOOKS_API = "https://www.googleapis.com/books/v1/volumes"

def fetch_book_metadata(title, author):
    """
    Search Google Books API for the book and return Genre and Thumbnail.
    """
    query = f"intitle:{title}+inauthor:{author}"
    try:
        response = requests.get(GOOGLE_BOOKS_API, params={"q": query, "maxResults": 1})
        if response.status_code == 200:
            data = response.json()
            if "items" in data:
                volume = data["items"][0]["volumeInfo"]
                categories = volume.get("categories", ["Uncategorized"])
                image_links = volume.get("imageLinks", {})
                thumbnail = image_links.get("thumbnail", "")
                
                # Cleanup Genre (Google returns list, we take first)
                genre = categories[0] if categories else "Uncategorized"
                return genre, thumbnail
    except Exception as e:
        print(f"Error fetching {title}: {e}")
    
    return "Unknown", ""

def main():
    print("🚀 Starting Library Enrichment...")
    
    # 1. Load Goodreads Data
    df = pd.read_csv(INPUT_CSV)
    
    # 2. Load Existing Cache (if any) to avoid re-fetching
    if os.path.exists(OUTPUT_JSON):
        with open(OUTPUT_JSON, 'r') as f:
            cache = json.load(f)
    else:
        cache = {}

    # 3. Iterate and Fetch
    new_fetches = 0
    
    # We create a unique key based on Title + Author
    # (Using ISBN is better but Goodreads export often misses ISBNs for older books)
    for index, row in df.iterrows():
        key = f"{row['title']}_{row['author']}"
        
        if key not in cache:
            print(f"Fetching metadata for: {row['title']}...")
            genre, cover = fetch_book_metadata(row['title'], row['author'])
            
            cache[key] = {
                "title": row['title'],
                "author": row['author'],
                "genre": genre,
                "cover_url": cover
            }
            new_fetches += 1
            # Rate limiting (be nice to Google)
            time.sleep(0.5) 
    
    # 4. Save Cache
    # We save as JSON because it handles nested structures better, 
    # but dbt prefers CSV. Let's convert to CSV for dbt.
    
    with open(OUTPUT_JSON, 'w') as f:
        json.dump(cache, f, indent=4)
        
    # Convert Cache to DataFrame -> CSV for dbt seed
    enriched_df = pd.DataFrame.from_dict(cache, orient='index')
    enriched_df.to_csv(OUTPUT_CSV, index=False)
    
    print(f"✅ Done! Fetched {new_fetches} new books.")
    print(f"💾 Saved to seeds/book_metadata.csv")

if __name__ == "__main__":
    main()