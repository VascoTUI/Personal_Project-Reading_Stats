import duckdb
import pandas as pd
import os

# 1. Connect to the DB (Navigate up from scripts folder)
current_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(current_dir, "..", "..", "personal_project", "reading.duckdb")

# 2. Connect
con = duckdb.connect(db_path)

# 3. Query
query = """
    SELECT 
        read_year, 
        books_read, 
        avg_pages_per_book, 
        massive_book_pct,
        avg_rating
    FROM reading_trends 
    ORDER BY read_year DESC
"""

# 4. Print nicely
print("\n--- Reading Habits Analysis ---")
print(con.sql(query).df().to_markdown(index=False))
print("\n")