# My Reading Stats

```sql reading_by_year
select
    read_year,
    books_read,
    avg_rating
from reading_db.reading_trends
order by read_year desc
```

<BarChart
  data={reading_by_year}
  x=read_year
  y=books_read
  title="Books Read per Year"
/>

<BigValue
  data={reading_by_year}
  value=books_read
  title="Books Read (Last Year)"
/>

## 📚 Digital Bookshelf

```sql library
select 
    title, 
    author, 
    genre, 
    cover_url 
from reading_db.library_enriched
where cover_url != ''
order by date_read desc
limit 10
```

<Grid cols=5>
  {#each library as book}
    <div style="text-align: center; margin-bottom: 20px;">
        <img src={book.cover_url} style="height: 150px; border-radius: 5px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);" />
        <p style="font-size: 0.8rem; margin-top: 5px; font-weight: bold;">{book.title}</p>
        <span style="font-size: 0.7rem; background: #eee; padding: 2px 6px; border-radius: 4px;">{book.genre}</span>
    </div>
  {/each}
</Grid>