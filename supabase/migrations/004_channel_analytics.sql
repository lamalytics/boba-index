-- Boba Index: channel analytics tables (mirror of the pipeline CSVs in pipeline/templates/).
-- Private like drinks: RLS on, no policies, no grants to anon/authenticated.
-- Data is loaded by Claude via the Supabase MCP or by scripts with the secret key; never committed here.

-- Allowed metrics per platform (= pipeline/metrics_schema.csv). The analyst rejects anything else.
create table public.metric_definitions (
  platform   text not null check (platform in ('youtube', 'tiktok', 'instagram')),
  metric     text not null,
  unit       text not null check (unit in ('count', 'pct', 'seconds')),
  definition text not null,
  where_found text,
  primary key (platform, metric)
);

-- One row per posted video (= boba_index_videos.csv), linked to the drink it scores.
create table public.videos (
  video          text primary key check (video ~ '^ep[0-9]{3}$'),
  episode_no     int  not null unique,
  drink_id       bigint references public.drinks (id),
  format         text not null default 'F1',
  hook_template  text,
  length_s       numeric check (length_s > 0),
  post_date      date,
  pred_rank_1d   int,
  pred_rank_7d   int,
  test_id        text,
  notes          text,
  created_at     timestamptz not null default now()
);

-- Long-format metric snapshots (= boba_index_metrics_long.csv). A same-day re-read replaces the row.
create table public.video_metrics (
  snapshot  date    not null,
  platform  text    not null,
  video     text    not null references public.videos (video),
  metric    text    not null,
  value     numeric not null,
  source    text    not null check (source in ('studio_read', 'screenshot', 'creator_report', 'export', 'chart_read')),
  created_at timestamptz not null default now(),
  primary key (snapshot, platform, video, metric),
  foreign key (platform, metric) references public.metric_definitions (platform, metric)
);

-- Retention curve points (= boba_index_retention.csv).
create table public.retention_points (
  snapshot      date    not null,
  platform      text    not null check (platform in ('youtube', 'tiktok', 'instagram')),
  video         text    not null references public.videos (video),
  second        numeric not null check (second >= 0),
  pct_remaining numeric not null check (pct_remaining >= 0),
  source        text    not null check (source in ('studio_read', 'screenshot', 'creator_report', 'export', 'chart_read')),
  primary key (snapshot, platform, video, second)
);

-- Hook log (= boba_index_hook_log.md): what the opening was, what leaked, and the test result.
create table public.hook_log (
  video        text primary key references public.videos (video),
  first_line   text,
  frame1       text,
  biggest_leak text,
  result       text,
  updated_at   timestamptz not null default now()
);

alter table public.metric_definitions enable row level security;
alter table public.videos            enable row level security;
alter table public.video_metrics     enable row level security;
alter table public.retention_points  enable row level security;
alter table public.hook_log          enable row level security;

revoke all on public.metric_definitions, public.videos, public.video_metrics,
              public.retention_points, public.hook_log from anon, authenticated;

-- Latest snapshot of each metric, one row per video (read-only, reader's own access applies).
create view public.video_scoreboard with (security_invoker = true) as
select v.video, v.episode_no, d.shop_name, d.city, d.state, d.boba_index, v.length_s, v.test_id,
       m.platform, m.metric, m.value, m.snapshot
from public.videos v
left join public.drinks d on d.id = v.drink_id
left join lateral (
  select distinct on (platform, metric) platform, metric, value, snapshot
  from public.video_metrics vm where vm.video = v.video
  order by platform, metric, snapshot desc
) m on true;
revoke all on public.video_scoreboard from public, anon, authenticated;
