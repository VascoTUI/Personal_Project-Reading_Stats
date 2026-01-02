select
    book_id,
    title,
    pages
from {{ ref('stg_goodreads') }}
where pages <= 0
