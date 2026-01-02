.PHONY: all enrich transform refresh serve

# The "Do It All" command
all: fetch enrich transform refresh serve

# Step 1: Fetch Goodreads data:
fetch:
	@echo "\n📚 [1/5] Fetching profile from Goodreads..."
	cd scripts && uv run python extract_goodreads.py

# Step 2: Python Enrichment
enrich:
	@echo "\n📚 [2/5] Fetching metadata from Google Books..."
	cd scripts && uv run python enrich_library.py

# Step 3: dbt Transformation
transform:
	@echo "\n🏗️  [3/5] Building dbt models..."
	cd reading_stats && uv run dbt seed && uv run dbt build

# Step 4: Evidence Data Extraction
refresh:
	@echo "\n📊 [4/5] Refreshing dashboard cache..."
	cd my_dashboard && npm run sources

# Step 5: Start Dashboard
serve:
	@echo "\n🚀 [5/5] Starting Local Server..."
	cd my_dashboard && npm run dev
