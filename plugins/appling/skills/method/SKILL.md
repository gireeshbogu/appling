---
name: method
description: The Appling learning loop for iPhone apps. Use when the user asks to build, fix or improve a feature in an iOS or SwiftUI Xcode project where Appling is set up (a .appling/config.env exists), or asks how Appling works. Covers reusing tested skills, building one feature at a time in the iPhone Simulator, recording every try, saving what passed as a skill, and evolving better versions.
---

# The Appling method

Appling works like NVIDIA's ASPIRE, adapted to iPhone apps. A **feature** is the unit of work (ASPIRE's task). An **app** is a set of features. A **skill** is a tested, reusable building block saved in a library that every app on this Mac shares (`~/.appling/library`).

The loop has three steps, each with its own command:

| Step | Command | What happens |
|---|---|---|
| 1. Try and record | `/appling:feature <what it should do>` | Reuse matching skills, write a test, build in the Simulator, record every try, fix until the test passes |
| 2. Save what works | `/appling:save <feature> [skill-name]` | Turn a feature whose latest try passed into a skill card with its code, test, proof and lessons |
| 3. Explore | `/appling:evolve <feature>` and `/appling:practice` | Try other versions of a feature and keep the best; pick what to learn next |

`/appling:setup` prepares a project, `/appling:import` starts from an app you already have, `/appling:autopilot` practises on its own inside a time box and leaves a digest, `/appling:design` reviews screens against Apple's design rules, `/appling:stack` adds the backend and accounts (Supabase, a Cloudflare Worker, GitHub, the Apple Developer account), `/appling:deploy` puts the tested backend online, `/appling:library` lists the skills, and `/appling:graph` draws what has been learned.

## Rules that always apply

- **Library first.** Before writing a feature, run `appling-library <keywords>` and read the matching cards with `appling-library --show <skill>`. Reuse their code and follow their "What went wrong" notes.
- **One feature at a time, with a test.** Every feature gets an automatic test that checks what a person would see, written before or with the code.
- **Every try is recorded.** Run tests with `appling-try <feature>`, never with bare `xcodebuild test`, so the try is saved in `.appling/traces/<feature>/`. After each try, write what you changed and why in that try's `notes.md`.
- **Look as well as test.** Save screens with `appling-shot <feature> <label>` (add `--launch` to open the app first) and read them. The xcodebuild MCP tools (server `plugin:appling:xcodebuild`) are optional extras for tapping through the app.
- **Only tested work becomes a skill.** `appling-promote` refuses features whose latest try failed or ran no tests. Don't work around it.
- **Design is checked, not hoped for.** Every screen's UI test runs Apple's accessibility audit (`applingAudit`) and saves light, dark and largest-text screenshots (`applingDesignShots`). Build to the `design` skill's checklist from the Human Interface Guidelines; the user judges how it looks.
- **Backends are tested locally first.** Database changes are migrations with pgTAP tests (row level security on every table, and a test that people only see their own rows). Server routes have tests that run in the Workers runtime. Record them with `appling-check <feature> db|server`, and run UI tests against the local backend with `appling-try <feature> --with-backend`.
- **Nothing goes online without a yes.** Creating repos or projects, `supabase db push`, `wrangler deploy`, Apple account changes and anything that costs money: say what it changes, ask, then do it. Prefer a command or file, then a connector, then the browser.
- **Keys stay out.** The user types passwords, secret keys and codes themselves. Secrets live in `.dev.vars` locally and in the provider's secret store online, never in code, git, a trace or a skill; `appling-promote --finish` refuses a skill that holds one.
- **Be honest about the Simulator.** Mark skills `simulator-tested` unless the user confirms a real-iPhone check. The Simulator has no real camera, Back Tap or health sensors, and system sheets (Apple Pay, Face ID, permission alerts) usually have to be stubbed in UI tests.

## Helper commands (on PATH while the plugin is on)

| Command | Use |
|---|---|
| `appling-doctor` | Check Xcode, Simulator, Node and the project config |
| `appling-try <feature> [--only Target/Class] [--variant v2] [--with-backend] [-- xcodebuild args]` | One recorded try: build, test, save the trace, print the result; `--with-backend` starts the local Supabase and Worker first |
| `appling-check <feature> server\|db\|signing\|all [--reset]` | One recorded backend try: Worker tests, database tests, or a signed build for a real iPhone |
| `appling-stack supabase\|cloudflare\|github\|apple` | Add backend parts to the project as files (asks first) |
| `appling-shot <feature> [label] [--launch]` | Save a Simulator screenshot into the latest try; `--launch` opens the app first |
| `appling-new <Name>` | Create a new app with a UI test target, ready for Appling |
| `appling-log <feature> [minutes]` | Save the app's recent log and new crash reports into the latest try |
| `appling-library [words] / --show <skill> / --path <skill>` | Search and read the skill library |
| `appling-promote <feature> <skill> [--app "Name"]` | Start a skill from a passing feature (step 2) |
| `appling-promote --finish <skill>` | Finish a skill: refuses if it holds a key or password |
| `appling-allow` | Let Claude Code run Appling's commands in this project without asking each time (writes `.claude/settings.local.json`) |
| `appling-import [--history] [--chats-export file]` | Find candidate skills in an existing app and its past sessions (never saves skills itself) |
| `appling-graph [--no-open]` | Write and open `~/.appling/graph.html`, a graph of everything learned |
