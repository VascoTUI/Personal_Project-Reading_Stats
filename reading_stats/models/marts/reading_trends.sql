{{ config(materialized='table') }}

with yearly_stats as (
    select
        read_year,
        count(book_id) as books_read,
        sum(pages) as total_pages,
        avg(rating) as avg_rating,
        -- Count "Massive" books (>500 pages)
        sum(case when pages > 500 then 1 else 0 end) as massive_books
    from {{ ref('stg_goodreads') }}
    where read_year is not null
    group by read_year
)

select
    read_year,
    books_read,
    total_pages,
    -- Are you reading longer books?
    round(total_pages / books_read, 0) as avg_pages_per_book,
    -- What % of your reading list is "heavy"
    round((massive_books::float / books_read) * 100, 1) as massive_book_pct,
    round(avg_rating, 2) as avg_rating
from yearly_stats
order by read_year desc
