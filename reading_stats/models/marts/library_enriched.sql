with history as (
    select * from {{ ref('stg_goodreads') }}
),

metadata as (
    select * from {{ ref('book_metadata') }}
)

select
    h.title,
    h.author,
    h.rating,
    h.pages,
    h.date_read,
    h.read_year,
    -- Coalesce handles cases where API returned 'Unknown'
    coalesce(m.genre, 'Uncategorized') as genre,
    m.cover_url
from history h
left join metadata m 
    on h.title = m.title 
    and h.author = m.author
where h.read_year is not null