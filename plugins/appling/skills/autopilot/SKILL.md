---
name: autopilot
description: Appling practises on its own inside a time box - it learns the features your kind of apps need in its own practice apps, improves weak skills and re-checks old ones - then leaves a short digest. Set the focus once; review new skills in a few minutes a week.
argument-hint: [setup | run [minutes] | review | focus <words> | plan | status | stop]
disable-model-invocation: true
---

# Autopilot: practice while you're away

Asked for: **$ARGUMENTS**

Autopilot grows the skill library without you building apps. It practises in its **own practice apps** in `~/.appling/autopilot/apps/`, inside a **time box**. It only uses local copies and fakes. Nothing it learns is finished until **you** keep it in a review.

What to do depends on the argument:
- empty: if `appling-autopilot status` says it isn't set up, do **Setup**; otherwise show the status and offer: run now, review, change the focus or the schedule
- `setup`: **Setup** · `run` or `run 30`: **Run** · `review`: **Review** · `focus <words>`: **Change the focus** · `plan`: run `appling-autopilot plan` · `status`: run `appling-autopilot status` · `stop`: `appling-autopilot unschedule`

## The rules of a run (never break them)

- **Only practice apps.** Write code only under `~/.appling/autopilot/apps/`. Never touch the user's own apps or anything else on the Mac.
- **Nothing online, nothing paid.** No real accounts, no `/appling:deploy`, no `supabase link` or `db push`, no `wrangler deploy` or `login`, no `gh repo create`, no signing check, nothing that costs money. Backends run on local copies only; payments, AI and email use fakes.
- **The time box is real.** Run `appling-autopilot time` before every try. When it says less than 10 minutes, don't start a new feature. When it says time's up, stop trying: `appling-try` and `appling-check` refuse more tries in practice apps anyway.
- **Never lower the bar.** A feature's acceptance checks are the catalog's proof sentence (printed by `appling-autopilot next`) plus Apple's accessibility audit and the design screenshots. You may add checks, never remove or weaken one, and never change a test just to make it pass.
- **Nobody may be watching.** When you'd need a person (a choice only they can make, a broken tool, a third failed approach), don't ask: park the task with a `--question` and move on.
- **Nothing is finished without the user.** Save new skills with the `/appling:save` steps (promote, fill the folder, the skill-judge review), but **never** run `appling-promote --finish`: the skill stays waiting for the user's review. Add `catalog: <feature id>` to its card and `apps: Practice: <App type>`.

## Setup

Ask three questions together (use the question tool if you have one):

1. **What kinds of apps do you build, or want to?** A free answer: app types, a description ("calm private apps with AI"), or examples ("apps like a running tracker, a meditation app and a recipe app"). Examples are used only for their features, never their design, names or content.
2. **How long should each run be?** 30, 60 (recommended) or 120 minutes.
3. **How often?** Every night, weekends only, or only when you start it. If scheduled, at what time (default 2:00).

Then:
- Turn their words into app types: `appling-autopilot catalog <their words>`, and `appling-autopilot catalog` for the full list. Apps they've already built with Appling count too (see `appling-library`).
- Save the focus: `appling-autopilot focus --types <ids> --words "<their words>" --minutes <N>`. It prints the plan: the features those apps need, what's already in the library, the practice apps and the first tasks. Show it, and adjust if they want (`--add`, `--features`).
- If they chose a schedule: `appling-autopilot schedule --at <HH:MM> --minutes <N>` (add `--weekends`). It asks for approval because it adds a job to the Mac. Tell them the Mac needs to be on or asleep (not shut down) and plugged in; a missed run starts when it wakes.
- Offer a first run now, or a short one: `/appling:autopilot run 30`.

## Run

1. `appling-autopilot start --minutes <N>` (or without `--minutes` for their setting). It prints the first task.
2. Loop until time's up or the plan is empty. For each task (`appling-autopilot next` prints it):
   - **learn** a feature:
     1. `appling-autopilot app <app-type>` gives the practice app's name and folder. If it's new, run `appling-new <Name> "<App type> practice app"` from `~/.appling/autopilot/apps`, then `appling-try setup-check` inside it.
     2. If the feature needs a backend and the app has none, run `appling-stack supabase cloudflare` in it (files only).
     3. Check the library first (`appling-library <words>`) and reuse what's there.
     4. Write the spec in `.appling/features/<feature id>.md`, with the catalog's proof sentence as the acceptance checks, plus the audit and the screenshots. Note in it: "Checks from Appling's catalog; the user confirms when they review the skill."
     5. Build it with the `/appling:feature` steps (tries with notes, at most 5, the time checked before each). Use `--with-backend` for backend features.
     6. If it passes, save it with the `/appling:save` steps (no `--finish`), then `appling-autopilot done <task> passed --skill <skill>`.
     7. If it fails 5 times or time runs short, `appling-autopilot done <task> parked --note "<what blocked it>"`, adding `--question "<what a person must decide>"` if needed.
   - **combine** an app type: in its practice app, bring in its learned skills following each card's "How to add it", wire them into a simple app, and run every test together (`appling-try combine --with-backend` if it has a backend). Fix what breaks where features meet. If a skill needed a change, save its new version (it waits for review too). Record with `done`.
   - **evolve** a skill: follow `/appling:evolve` in a practice app that uses it (create one from an app type that includes it if needed). A better version is saved and waits for review. Record with `done`.
   - **recheck** a skill: put it into a practice app and run its test. If it still passes, record `passed`. Otherwise park it with a note saying what broke (a new iOS or Xcode, usually).
3. When time's up or nothing is left: `appling-autopilot digest`. It ends the run, writes the digest and, on a Mac, shows a notification. If someone is watching, show them the digest.

## Review (a few minutes a week)

1. `appling-autopilot review` lists the skills waiting. Read each one's `SKILL.md` and look at its screenshots in `proof/screens/` (light, dark, largest text).
2. For each, show the user what it does, what it proved, and the screenshots. Ask: **keep** or **skip**?
   - Keep: `appling-promote --finish <skill>` (it checks for secrets; it asks for approval).
   - Skip: `appling-autopilot skip <skill>` (moved aside, and autopilot won't learn it again unless they ask).
3. Answer the digest's questions with the user, and unpark tasks they've unblocked by running `appling-autopilot plan` again.

## Change the focus

`appling-autopilot focus --types <ids>` replaces the focus; `--add` adds to it; `--features <ids>` adds single features; `--unskip <id>` lets a skipped feature come back. Find ids with `appling-autopilot catalog <words>`. Show the new plan.
