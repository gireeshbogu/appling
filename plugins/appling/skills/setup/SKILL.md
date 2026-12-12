---
name: setup
description: Prepare this Xcode project for Appling - check the Mac, find the scheme and simulator, write .appling/config.env, and prove the try loop works.
disable-model-invocation: true
---

# Set up Appling in this project

Work through these steps and tell the user briefly what you found and did.

0. **Offer to stop the approval prompts.** Claude Code asks before each new command, and Appling runs many. Ask the user once: "Allow Appling's own commands (appling-*, xcodebuild, xcrun simctl, xcrun xcresulttool and its Xcode tools) in this project without asking each time?" If yes, run `appling-allow`, which adds allow rules to this project's `.claude/settings.local.json`. Tell them it's one approval instead of many, and that they can remove the rules from that file at any time. If no, carry on; they'll be asked per command.

1. **Check the Mac.** Run `appling-doctor`. If something is MISSING, tell the user the one-line fix it prints and stop until it's fixed.

2. **Simulator tools are optional.** If tools from the `plugin:appling:xcodebuild` MCP server are available, they let you tap through the app. If not, carry on: Appling's own commands build, test and take screenshots. Mention once that `/mcp` shows why that server didn't start (it needs Node.js 18 or newer).

3. **Find the project.** From the project folder, look for `*.xcworkspace` (prefer it when present, e.g. with CocoaPods) or `*.xcodeproj`. Run `xcodebuild -list -json` (add `-workspace` or `-project`) to list the schemes and targets.
   - Pick the app's scheme. If there are several plausible ones, ask the user which.
   - Note whether there's a UI test target (a target whose name ends in `UITests`).

4. **Read the app's details.** Run `xcodebuild -showBuildSettings -scheme <scheme>` (with the workspace or project) and read `PRODUCT_NAME` and `PRODUCT_BUNDLE_IDENTIFIER`.

5. **Pick a simulator.** Run `xcrun simctl list devices available` and choose the newest iPhone, e.g. `iPhone 16`. The destination is `platform=iOS Simulator,name=<that name>`.

6. **Write `.appling/config.env`** in the project root:
   ```sh
   APPLING_WORKSPACE=""                 # or "MyApp.xcworkspace"
   APPLING_PROJECT="MyApp.xcodeproj"    # used when no workspace
   APPLING_SCHEME="MyApp"
   APPLING_DESTINATION="platform=iOS Simulator,name=iPhone 16"
   APPLING_APP_NAME="MyApp"             # PRODUCT_NAME, the process name in logs
   APPLING_BUNDLE_ID="com.example.myapp"
   APPLING_APP_LABEL="My app"           # short human name, listed in skill cards
   ```
   Ask the user for `APPLING_APP_LABEL` only if `PRODUCT_NAME` isn't a good human name.

7. **Keep traces out of git.** If the project is a git repository, add `.appling/traces/` to `.gitignore` and tell the user. Keep `.appling/config.env` and `.appling/features/` tracked.

8. **UI tests.** If there's no UI test target, tell the user Appling needs one, and how to add it in Xcode: File > New > Target > UI Testing Bundle, with the app as the target to test. Editing the project file by hand to add targets is fragile, so don't do it.

9. **Prove the loop.** Run `appling-try setup-check` once. It runs the project's tests and saves a trace. If it fails because of the project rather than Appling (for example a missing signing team for the Simulator), explain the cause and the fix.

10. **Finish** with one short summary: scheme, simulator, the number of skills in the library (`appling-library`), and the next step: `/appling:feature <what the app should do>`. Suggest `/appling:design` to add Appling's design checks and review the app's screens. If the project already has a `supabase/` folder or a Worker (`wrangler.jsonc` or `wrangler.toml`), suggest `/appling:stack` to bring them into Appling's checks.
