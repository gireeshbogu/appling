---
name: stack
description: Add the backend and accounts an iPhone app needs - Supabase (database, sign-in), a Cloudflare Worker (the app's server), GitHub (code and automatic checks), the Apple Developer account (signing, App ID, capabilities) and Google (Sign in with Google) - prove each part works on this Mac, then connect them online with the user's OK.
argument-hint: <parts: supabase cloudflare github apple google, or all>
disable-model-invocation: true
---

# Add the backend and accounts

Parts asked for: **$ARGUMENTS**

If that's empty, ask which parts the app needs, with these choices (several can be picked):
- **Supabase**: a database, sign-in and file storage
- **Cloudflare Worker**: the app's own server, for secret keys and AI calls
- **GitHub**: the code online, with tests that run on every push
- **Apple Developer account**: signing, the App ID and capabilities, TestFlight
- **Google**: Sign in with Google (through Supabase)

If `.appling/config.env` doesn't exist, run `/appling:new` or `/appling:setup` first.

Treat this as a feature called `stack-setup`: every step is recorded, and what was learned becomes a **setup skill** that the next app reuses.

## 0. Look in the library first

Run `appling-library setup stack supabase cloudflare github apple google`. If a setup skill fits, read it with `appling-library --show <skill>` and follow its steps and its "What went wrong before" notes. That is the point: the second app's setup should take minutes.

## 1. Check the Mac

Run `appling-doctor --stack`. For each part asked for, it says what's missing and the one-line fix:
- Supabase runs locally in **Docker** (Docker Desktop or OrbStack) with the **Supabase tool** (`brew install supabase/tap/supabase`; Appling falls back to `npx supabase`).
- The Worker needs **Node.js 18+**.
- GitHub needs the **`gh` tool**, signed in (`gh auth login`, which the user runs).
- Apple needs **Xcode signed in** to the user's Apple account (Xcode > Settings > Accounts).
- Google needs a **Google account** that can make Google Cloud projects, signed in to **Chrome** with Claude in Chrome on; the `gcloud` tool is optional.

Stop and help the user fix what's missing before going on.

## 2. Add the parts, as files

Run `appling-stack <parts>`. It asks for approval because it adds files to the project. It writes:
- `supabase/` (via `supabase init`) with `tests/database/appling_safety.test.sql`, a test that every table has **row level security** on, so one person can never read another's rows
- `server/`, a Cloudflare Worker with a `/health` route, its tests (`npm test` runs them inside the real Workers runtime) and `wrangler.jsonc`
- `.github/workflows/`: server tests and database tests on every push; iPhone tests only when started by hand (Mac machines use GitHub's free minutes much faster)
- `<App>/Backend.swift`: the local and deployed addresses, read by the app
- `APPLING_STACK` in `.appling/config.env`

Then make the UI tests hand Appling's backend settings to the app. In each UI test that launches the app, after `let app = XCUIApplication()`, make sure this line is there (apps made with `/appling:new` 0.4.0 or later already have it):
```swift
app.launchEnvironment.merge(ProcessInfo.processInfo.environment.filter { $0.key.hasPrefix("APPLING_") }) { _, new in new }
```

## 3. Prove it on this Mac

- `appling-check stack-setup all` runs the Worker's tests and the database tests, starting the local Supabase if needed (the first start downloads it and takes several minutes; say so).
- If `apple` was asked for: `appling-check stack-setup signing` builds the app for a real iPhone with the user's team. It asks for approval, because Xcode may create the App ID and profiles in the user's Apple account. If it fails, its hints say what to fix (signed out of Xcode, no team picked).
- `appling-try stack-setup --with-backend` once, to prove the app still builds and its tests pass with the local backend running.

Fix and repeat until they pass, at most 5 tries each, writing each try's `notes.md` as in `/appling:feature`.

## 4. Connect it online (each step asks first)

Nothing so far touched the internet beyond downloads. Now connect each part to the user's real accounts. Before each step, say in one line what it creates or changes and ask. Never create anything that costs money without saying so. The user types every password, secret key and code themselves; never ask them to paste one into the chat.

How to do each step, in this order of preference:
1. **A command or a file** (the Supabase tool, `wrangler`, `gh`, `xcodebuild`): repeatable, and the next app can do it the same way.
2. **A connector**, if one is connected (Supabase, Cloudflare, GitHub): quick, and no copying of IDs.
3. **The browser** (Claude in Chrome or the built-in browser), for dashboard-only steps such as Apple's developer website and the Google Cloud console. The Gmail, Drive and Calendar connectors read and send the user's own mail and files; they can't set up sign-in, so don't use them for this. Dashboards change, so describe each click by what it does ("turn on Sign in with Apple for the App ID"), not by where it was.

The steps:
- **GitHub:** `gh repo create <name> --private --source . --push`. Then confirm the workflows ran: `gh run list --limit 5`.
- **Supabase:** create a project (the Supabase connector's `create_project`, or the dashboard; the free plan is enough to start; pick the region nearest the users). Then `supabase link --project-ref <ref>` and, after showing the migrations it will apply, `supabase db push`. Put the project URL and the public anon key in the release part of `Backend.swift`. The service role key never goes in the app or in git.
- **Cloudflare:** the user runs `npx wrangler login` once. Deploy with `/appling:deploy cloudflare`. Each secret goes in with `npx wrangler secret put NAME`, which the user types the value into. Put the Worker's address in `Backend.swift`.
- **Apple Developer account:** keep **Automatically manage signing** on, so Xcode creates the App ID and profiles. For each capability the app needs (Sign in with Apple, Push Notifications, iCloud, App Groups), add it in Xcode > Signing & Capabilities, then run `appling-check stack-setup signing` again to prove the profiles include it. Keys made on developer.apple.com (a Sign in with Apple key for Supabase, an APNs key for push) are downloaded **once**: the user keeps the `.p8` file safe, and it never goes into the project, git or a skill. The App Store Connect app record and TestFlight are made from Xcode (Product > Archive > Distribute) or the App Store Connect website, with the user.

- **Google (Sign in with Google, through Supabase):** do these in the user's **Chrome** (Claude in Chrome). It's already signed in to their Google account (the same sign-in as Gmail), and the consent screen and sign-in keys can only be made on the Google Cloud console website anyway. If the Chrome tools aren't available, ask the user to turn on Claude in Chrome (`/chrome` in Claude Code) rather than switching to another way. Open console.cloud.google.com in a new tab, check which Google account is shown at the top right and confirm it with the user, then say before each click what it creates.
  1. A Google Cloud project for the app (New project, named after the app). `gcloud projects create <id>` also works if the user already uses `gcloud`.
  2. The OAuth consent screen (Google Auth Platform > Branding): app name, support email, and the Supabase project's domain as an authorised domain. Keep it in testing with the user's own Google account as a test user until the app ships; publishing it is a separate step that Google may review.
  3. An OAuth client of type **Web application**, with the authorised redirect URI Supabase shows for Google (`https://<project-ref>.supabase.co/auth/v1/callback`; locally `http://127.0.0.1:54321/auth/v1/callback`). The browser shows the client ID and secret once: the user copies them into Supabase themselves (Authentication > Sign In / Providers > Google). For the local copy they go in `supabase/.env` as `SUPABASE_AUTH_EXTERNAL_GOOGLE_CLIENT_ID` and `SUPABASE_AUTH_EXTERNAL_GOOGLE_SECRET` (check that file is git-ignored), with the Google provider turned on in `supabase/config.toml` or `config.jsonc` reading `env(...)` for both.
  4. In the app, sign in with Supabase's Google sign-in through `ASWebAuthenticationSession`, which returns to the app on a custom scheme such as `<appname>://login-callback`. No URL type needs adding in Xcode for this. Add that address to Supabase's allowed redirect URLs (Authentication > URL Configuration; locally `additional_redirect_urls` in the config).
  5. UI tests can't drive Google's sign-in page: put sign-in behind a small protocol with a fake for `-appling-uitest`, and mark the skill "Still to check online: real Google sign-in".
  6. Tell the user: App Review asks apps that offer Google sign-in to also offer an equivalent private option, such as Sign in with Apple (App Store guideline 4.8), so plan both.

Write every online step, and anything that went wrong, in `.appling/features/stack-setup.md` under "Setup log": what was done, with which tool, and what to do differently next time. Those notes become the setup skill's lessons.

## 5. Save it

Tell the user what's set up locally and online, what still needs them, and suggest `/appling:save stack-setup <name>`, for example `supabase_cloudflare_stack`. The skill keeps the steps, the setup checks, the files with names replaced by placeholders, and the lessons. It never keeps keys, passwords, project refs or account IDs.

Then suggest the first full-stack feature, such as "sign in with Apple and keep each person's entries", with `/appling:feature`.
