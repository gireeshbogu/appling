-- Example test: proves that people only see their own rows.
-- Copy into supabase/tests/database/<name>.test.sql next to the migration.
begin;
select plan(5);

-- Two people. auth.users rows are made directly; tests run in a transaction that is rolled back.
insert into auth.users (id, email) values
  ('11111111-1111-1111-1111-111111111111', 'a@example.com'),
  ('22222222-2222-2222-2222-222222222222', 'b@example.com');

-- Person A adds an item.
set local role authenticated;
set local request.jwt.claims = '{"sub": "11111111-1111-1111-1111-111111111111", "role": "authenticated"}';
insert into public.items (title) values ('A''s item');
select is((select count(*)::int from public.items), 1, 'A sees their own item');

-- Person B can't see it, change it or delete it.
set local request.jwt.claims = '{"sub": "22222222-2222-2222-2222-222222222222", "role": "authenticated"}';
select is((select count(*)::int from public.items), 0, 'B does not see A''s item');
update public.items set title = 'changed by B';
delete from public.items;
select throws_ok(
  $$ insert into public.items (owner, title) values ('11111111-1111-1111-1111-111111111111', 'pretending to be A') $$,
  '42501', null, 'B cannot add an item owned by A'
);

-- Someone not signed in sees nothing.
set local role anon;
set local request.jwt.claims = '{"role": "anon"}';
select is((select count(*)::int from public.items), 0, 'people who are not signed in see nothing');

-- Back as A: the item is untouched.
set local role authenticated;
set local request.jwt.claims = '{"sub": "11111111-1111-1111-1111-111111111111", "role": "authenticated"}';
select is((select title from public.items), 'A''s item', 'B''s update and delete changed nothing');

select * from finish();
rollback;
