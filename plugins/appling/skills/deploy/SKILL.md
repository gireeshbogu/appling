---
name: deploy
description: Put the tested backend online - apply database migrations to the real Supabase project and deploy the Cloudflare Worker - after its checks pass, always asking first, then checking it works online.
argument-hint: [supabase | cloudflare | all]
disable-model-invocation: true
---

# Deploy the backend

What to deploy: **$ARGUMENTS** (empty means everything in `APPLING_STACK` that can be deployed: `supabase` and `cloudflare`).

Deploying changes what real people use, so this command never runs on its own and every step asks.

## 1. Prove it first

Run `appling-check deploy all`. If it fails, stop: tell the user what failed and suggest fixing it with `/appling:feature`. Never deploy something whose checks don't pass.

## 2. Show what will change, then ask

- **Supabase:** run `supabase migration list` (it compares local and online) and list the migrations not yet online, with one line each on what they do. Point out anything that deletes or changes existing data (`drop`, `delete`, `alter ... type`, `truncate`): that can't be undone without a backup.
- **Cloudflare:** run `npx wrangler deploy --dry-run` in `server/` and say what will be uploaded. List the secrets the Worker reads (`env.NAME`) and check that each exists online with `npx wrangler secret list`. Missing secrets are added by the user with `npx wrangler secret put NAME`.

Then ask one question: **Deploy these changes now?** (use the question tool if you have one).

## 3. Deploy

Only after a yes:
- **Supabase:** `supabase db push`
- **Cloudflare:** `npm --prefix server run deploy`

If a step fails, stop, show the error, and don't retry with force options.

## 4. Check it online

- Worker: request `https://<its address>/health` and check it answers `{"ok":true,...}`.
- Supabase: `supabase migration list` shows nothing left to apply.

Write what was deployed, when, and any problem in `.appling/features/deploy.md` under "Deploy log". Problems become lessons in the setup skill when it's saved again.

## 5. Report

Tell the user in a few lines what is online now, the Worker's address, and anything still to do by hand, such as filling the release addresses in `Backend.swift` or testing on a real iPhone with TestFlight.
