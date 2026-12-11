-- Boba Index: lineage, idempotency, frozen verdicts, normalisation for every writer, audit trail.

-- 1. Provenance + frozen verdict columns
alter table public.drinks
  add column source               text not null default 'unknown'
    check (source in ('python', 'csv_sync', 'mcp', 'dashboard', 'unknown')),
  add column ingested_by          text,
  add column ingest_batch_id      uuid,
  add column drink_uid            text,
  add column updated_at           timestamptz not null default now(),
  add column rubric_version       text not null default 'v1',
  add column threshold_at_scoring int  not null default 90 check (threshold_at_scoring between 0 and 100),
  add column certified            boolean generated always as
    ((pearls_30 + tea_30 + sweetness_20 + value_20) >= threshold_at_scoring) stored;

-- 2. Normalise text + compute the natural key for ANY writer (Python, MCP, dashboard)
create or replace function public.drinks_normalise() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.shop_name  := regexp_replace(btrim(new.shop_name),  '\s+', ' ', 'g');
  new.city       := regexp_replace(btrim(new.city),       '\s+', ' ', 'g');
  new.metro      := regexp_replace(btrim(new.metro),      '\s+', ' ', 'g');
  new.drink_name := regexp_replace(btrim(new.drink_name), '\s+', ' ', 'g');
  new.state      := upper(btrim(new.state));
  -- must match boba_index.drink_uid() in Python
  new.drink_uid  := md5(concat_ws('|', new.shoot_date::text, lower(new.shop_name), lower(new.city),
                                   new.state, new.drink_role));
  if tg_op = 'UPDATE' then
    new.updated_at := now();
  end if;
  return new;
end $$;

create trigger drinks_normalise before insert or update on public.drinks
  for each row execute function public.drinks_normalise();

alter table public.drinks alter column drink_uid set not null;
alter table public.drinks add constraint drinks_drink_uid_key unique (drink_uid);

-- 3. Append-only audit trail of every insert / update / delete
create table public.drinks_history (
  history_id bigint generated always as identity primary key,
  drink_id   bigint not null,
  op         text   not null check (op in ('INSERT', 'UPDATE', 'DELETE')),
  changed_at timestamptz not null default now(),
  changed_by text   not null default current_user,
  old_row    jsonb,
  new_row    jsonb
);
alter table public.drinks_history enable row level security;   -- private, like drinks

create or replace function public.drinks_audit() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.drinks_history (drink_id, op, old_row, new_row)
  values (coalesce(new.id, old.id), tg_op,
          case when tg_op <> 'INSERT' then to_jsonb(old) end,
          case when tg_op <> 'DELETE' then to_jsonb(new) end);
  return null;
end $$;

create trigger drinks_audit after insert or update or delete on public.drinks
  for each row execute function public.drinks_audit();

-- history is append-only: nobody (but the table owner) may edit or delete it
create or replace function public.drinks_history_append_only() returns trigger
language plpgsql set search_path = '' as $$
begin
  raise exception 'drinks_history is append-only';
end $$;

create trigger drinks_history_no_edit before update or delete on public.drinks_history
  for each row execute function public.drinks_history_append_only();

revoke execute on function public.drinks_normalise(), public.drinks_audit(),
  public.drinks_history_append_only() from public, anon, authenticated;
