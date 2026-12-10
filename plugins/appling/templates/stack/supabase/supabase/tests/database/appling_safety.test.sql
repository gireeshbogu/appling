-- Appling's safety checks for __NAME__'s database. Run with: supabase test db
-- They stay in the project and keep passing as tables are added.
begin;
select plan(2);

select ok(
  current_setting('server_version_num')::int >= 150000,
  'the database is Postgres 15 or newer'
);

-- Every table the app can reach must have row level security on,
-- so one person can never read or change another person's rows by accident.
select is_empty(
  $$ select tablename::text from pg_tables
     where schemaname = 'public' and not rowsecurity $$,
  'every table in public has row level security on'
);

select * from finish();
rollback;
