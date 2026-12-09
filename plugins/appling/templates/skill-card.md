---
name: apple_pay
description: One sentence on what this skill gives an app, without quotes. For example - Apple Pay checkout with a payment sheet, confirmation and receipt.
version: 1
area: Payments
apps: Food delivery, Travel planner
status: simulator-tested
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

## How to add it to an app
1. Capabilities, entitlements and Info.plist keys, with exact names.
2. Which files to copy and which placeholders to replace.
3. How to wire it into a screen, in a few lines of Swift.

## The test
What the test checks, the accessibility identifiers it relies on, and any launch argument (such as `-appling-uitest`) that swaps in a fake for system UI.

## What went wrong before
Short, reusable lessons from the failed tries in `proof/tries.md`. One line each, phrased as advice.
- ...

## Approaches tried
Other versions compared by `/appling:evolve`, and why this one won. Leave out if none.

## Still to check on a real iPhone
What the Simulator couldn't prove, such as the real payment sheet or Face ID on a device. When it's been checked, set `status: device-tested`.

## Proof
Version N passed on <date> after <tries> tries in <simulator>. See `proof/README.md` and `proof/screens/`.
