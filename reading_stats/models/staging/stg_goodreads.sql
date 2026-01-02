{{ config(materialized='view') }}

with source as (
    select * from {{ ref('goodreads_history') }}
),

cleaned as (
    select
        title,
        author,
        rating,
        -- Generate a surrogate key using md5 hash of title+author
        md5(title || author) as book_id,
        -- Ensure pages is a number, default to 0 if null
        coalesce(pages, 0) as pages,
        -- Parse the date (Adjust format if your scrape differs)
        try_strptime(date_read, '%b %d, %Y') as date_read
    from source
    where title is not null
)

select
    *,
    -- Extract year for grouping
    date_part('year', date_read) as read_year
from cleaned
