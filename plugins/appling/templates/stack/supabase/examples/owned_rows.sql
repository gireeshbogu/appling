-- Example migration: a table where each person sees and changes only their own rows.
-- Copy into supabase/migrations/<timestamp>_<name>.sql and rename "items" to fit the feature.
create table public.items (
  id uuid primary key default gen_random_uuid(),
  owner uuid not null default auth.uid() references auth.users (id) on delete cascade,
  title text not null check (char_length(title) between 1 and 200),
  created_at timestamptz not null default now()
);

alter table public.items enable row level security;

create policy "people read their own items" on public.items
  for select to authenticated using (owner = (select auth.uid()));
create policy "people add their own items" on public.items
  for insert to authenticated with check (owner = (select auth.uid()));
create policy "people change their own items" on public.items
  for update to authenticated using (owner = (select auth.uid())) with check (owner = (select auth.uid()));
create policy "people delete their own items" on public.items
  for delete to authenticated using (owner = (select auth.uid()));

create index items_owner_idx on public.items (owner);
