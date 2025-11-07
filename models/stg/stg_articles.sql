{{ config(materialized='view') }}

with base as (
  select
    id,
    dedup_key,
    url,
    lower(trim(title)) as title,
    source,
    author,
    safe.timestamp(published_at) as published_at,  
    body,
    full_text,
    topic,
    summary_short,
    coalesce(summary_confidence, 'unknown') as summary_confidence,
    date(ingest_date) as ingest_date
  from {{ source('news_raw', 'articles') }}
),

latest as (
  select as value any_value(b) 
  from (
    select b.*, row_number() over (partition by dedup_key order by ingest_date desc, published_at desc) as rn
    from base b
  )
  where rn = 1
)

select * from latest
