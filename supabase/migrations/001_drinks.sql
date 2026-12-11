-- Boba Index: one row per drink scored.
-- price_per_oz and boba_index are computed by Postgres; scores are range-checked.
create table public.drinks (
  id             bigint generated always as identity primary key,
  created_at     timestamptz not null default now(),
  episode_no     int,
  shoot_date     date not null,
  post_date      date,
  state          text not null check (state ~ '^[A-Z]{2}$'),
  metro          text not null,
  city           text not null,
  shop_name      text not null,
  drink_role     text not null check (drink_role in ('control', 'signature')),
  drink_name     text not null,
  size_oz        numeric not null check (size_oz > 0),
  price_usd      numeric not null check (price_usd >= 0),
  sugar_level    text,
  ice_level      text,
  pearls_30      int not null check (pearls_30 between 0 and 30),
  tea_30         int not null check (tea_30 between 0 and 30),
  sweetness_20   int not null check (sweetness_20 between 0 and 20),
  value_20       int not null check (value_20 between 0 and 20),
  price_per_oz   numeric generated always as (round(price_usd / size_oz, 3)) stored,
  boba_index     int generated always as (pearls_30 + tea_30 + sweetness_20 + value_20) stored,
  wait_min       numeric,
  verdict_line   text,
  video_title    text,
  yt_url         text,
  yt_views       int,
  stayed_pct     numeric,
  avg_pct_viewed numeric,
  notes          text
);

-- Private by default: no policies, so the public (anon) key can't read or write.
-- boba_index.py uses the secret key from .env; Claude uses the Supabase MCP.
alter table public.drinks enable row level security;
