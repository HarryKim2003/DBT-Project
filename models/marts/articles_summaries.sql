{{ config(materialized='table', unique_key='dedup_key', cluster_by=['topic','source','ingest_date']) }}

select
  dedup_key,
  id,
  url,
  title,
  topic,
  source,
  published_at,
  summary_short,
  summary_confidence,
  ingest_date
from {{ ref('stg_articles') }};
