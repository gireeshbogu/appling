---
name: new
description: Create a new iPhone app that's ready for Appling in one step - a SwiftUI app with a UI test target, settings and approvals in place, no Xcode setup screens.
argument-hint: <AppName> [what the app is for]
disable-model-invocation: true
---

# Create a new app

Request: **$ARGUMENTS**

The first word is the app's name; anything after it describes the app.

## 1. Create it

Run `appling-new <AppName>`. It:
- creates a SwiftUI iPhone app with a UI test target, a shared scheme and a launch test
- sets the bundle ID to `com.<Mac user name>.<appname>` and the signing team from the user's Apple Development certificate, if one exists
- writes `.appling/config.env`, starts a git repository and allows Appling's commands in the project

Add `--org com.something` only if the user gave one. Don't ask for an Organization Identifier: the default is fine, and they can change it later in Xcode.

If the output says the app was made in a new subfolder, tell the user to start Claude Code there (`cd <folder> && claude`) and run the rest from that session.

## 2. Prove it builds

Run `appling-try setup-check`. The first build takes a few minutes. It runs two tests: the app launches, and its first screen passes Apple's accessibility audit, with screenshots in light mode, dark mode and the largest text size. If only the design test fails, read the audit's message, fix the first screen and run it again. If it fails, read the trace's `build.log` and `result.json`, explain the cause in one line, fix it, and run it again. Don't edit `project.pbxproj` by hand unless the error points to it.

## 3. Hand over

Tell the user in a few lines: the app's name and folder, the bundle ID, whether a signing team was found (if not, they pick one in Xcode > Signing & Capabilities before running on an iPhone), and how many skills are in their library (`appling-library`).

If they described the app, suggest the first 3 to 5 features as `/appling:feature` commands, smallest and most testable first. Put features the Simulator can't fully test, such as the camera, Face ID or Apple Pay, last, and say why. Mention any library skill that matches.

If the app needs accounts, saved data that syncs, or a server (for example AI calls with a secret key), suggest `/appling:stack` before those features, and mention any setup skill in the library (`appling-library setup`).

To open the app in Xcode: `open <AppName>.xcodeproj`.
