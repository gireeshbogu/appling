---
name: apple_pay
description: One sentence on what this skill gives an app, without quotes. For example - Apple Pay checkout with a payment sheet, confirmation and receipt.
version: 1
kind: feature
stack: ios
area: Payments
apps: Food delivery, Travel planner
status: simulator-tested
backend: none
ios: "17.0"
updated: 2026-01-31
---

# /apple_pay

## What it does
Two or three sentences: what a person sees, and what the code handles for them.

## When to use it
- The kind of app or moment it fits.
- When not to use it, and what to use instead.

## Files
| File | What it is |
|---|---|
| `code/ApplePayButton.swift` | ... |
| `tests/ApplePayCheckoutUITests.swift` | The UI test that proves it |

<!-- Frontmatter:
  kind: feature (app code) or setup (accounts and services set up for an app).
  stack: the parts it uses, e.g. "ios", "ios, supabase", "ios, supabase, cloudflare", "github, apple".
  status: simulator-tested, or device-tested once checked on a real iPhone.
  backend: none, local-tested (checks passed on local copies) or deploy-tested (also checked online).
  Backend skills add rows for supabase/migrations/..., supabase/tests/database/... and server/... -->

## How to add it to an app
1. Capabilities, entitlements and Info.plist keys, with exact names.
2. Which files to copy and which placeholders to replace (migrations get a new timestamp).
3. How to wire it into a screen, in a few lines of Swift.
4. Backend: the secrets the Worker needs (names only, never values), and any setting in the Supabase or Apple dashboard.

For a setup skill, list the steps instead, each with the tool that did it (a command, a connector or the browser) and what the person had to do themselves (sign in, type a key, approve a cost).

## The test
What the test checks (including Apple's accessibility audit on each screen), the accessibility identifiers it relies on, and any launch argument (such as `-appling-uitest`) that swaps in a fake for system UI. For backend parts: what the database tests prove about who can see what, and what the server tests check.

## What went wrong before
Short, reusable lessons from the failed tries in `proof/tries.md`. One line each, phrased as advice.
- ...

## Approaches tried
Other versions compared by `/appling:evolve`, and why this one won. Leave out if none.

## Still to check on a real iPhone
What the Simulator couldn't prove, such as the real payment sheet or Face ID on a device. When it's been checked, set `status: device-tested`.

## Still to check online
For backend parts: what local copies can't prove, such as real sign-in with Apple, email delivery, speed and costs. When it's been checked on the deployed backend, set `backend: deploy-tested`. Leave out if the skill has no backend.

## Proof
Version N passed on <date> after <tries> tries in <simulator>. See `proof/README.md` and `proof/screens/`.
