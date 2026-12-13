---
name: design
description: Apple's design rules for iPhone screens, turned into checks a test can prove - Apple's accessibility audit plus screenshots in light mode, dark mode and the largest text size - and a short checklist from the Human Interface Guidelines. Use when building or changing any screen, or to review an app's design with /appling:design.
argument-hint: [feature or screen, or empty for the whole app]
---

# Design that's proven, not hoped for

Read this whenever you build or change a screen in `/appling:feature`, and follow it in full when the user runs `/appling:design` (what to review: **$ARGUMENTS**, or the whole app if empty).

Tests can prove a screen is **usable**: everything has a label, can be tapped, can be read and still fits at the largest text size. Only the user can say it's **beautiful**, so show them the screenshots.

## 1. The tools (already in apps made by /appling:new 0.5.0 or later)

- `ApplingDesign.swift` in the UI test target:
  - `try applingAudit(app)` runs Apple's accessibility audit on the screen that's showing. It fails the test for missing labels, controls too small to tap, low contrast, text that's cut off or doesn't grow with the text size, and wrong traits.
  - `applingDesignShots("screen-name") { app in /* go to the screen */ }` saves the screen in light mode, dark mode and the largest text size, next to the try's other screenshots.
- `ApplingDesignOverrides.swift` in the app, applied once at the root: `ContentView().applingDesignOverrides()`. It reads the launch arguments those screenshots use (`-appling-appearance light|dark`, `-appling-text largest`) and does nothing in normal use.

If the project's `ApplingDesign.swift` has no `problems` list in `applingAudit` (made before 0.7.1, so a failure only says "Contrast failed" without naming the element), replace it with the plugin's copy. If the project doesn't have them (an older app, or one set up with `/appling:setup`), copy them from `${CLAUDE_PLUGIN_ROOT}/templates/new-app/__NAME__/ApplingDesignOverrides.swift` and `${CLAUDE_PLUGIN_ROOT}/templates/new-app/__NAME__UITests/ApplingDesign.swift` into the app and UI test folders, and add `.applingDesignOverrides()` to the root view in the `App` struct. Ask first: it changes the user's code. If the project doesn't use Xcode's synchronised folders, tell the user to add the two files to their targets in Xcode.

## 2. In every feature's UI test

After the test reaches the feature's screen and checks its behaviour:
```swift
try applingAudit(app)
applingDesignShots("<feature-screen>") { app in
    // the same taps the test used to reach the screen
}
```
Audit every new screen and every new state that looks different (an empty list, an error, a sheet). If the audit flags something the app doesn't control, such as a system sheet, pass `ignoring:` with the smallest set of audit types and a one-line comment saying why. Never ignore an issue just to make a test pass.

## 3. The checklist (from Apple's Human Interface Guidelines)

Build to this, and check the screenshots against it.

**Use the system.**
- Standard SwiftUI views and controls (`NavigationStack`, `TabView`, `List`, `Form`, `.sheet`, `Button`, `Toggle`, `Menu`, `.searchable`, toolbars) instead of custom look-alikes. They follow Apple's design, work with accessibility, and on iOS 26 they pick up Liquid Glass by themselves.
- Don't paint custom backgrounds behind navigation bars, tab bars or toolbars; let the system draw them.
- Icons: SF Symbols (`Image(systemName:)`), sized with the text around them. Custom images only for brand or content.

**Text.**
- Text styles (`.largeTitle`, `.headline`, `.body`, `.caption`...), never fixed point sizes, so Dynamic Type works.
- At the largest text size, layouts wrap or scroll; nothing is cut off. Long text isn't squeezed into one line.

**Colour and appearance.**
- Semantic colours (`.primary`, `.secondary`, `Color(.systemBackground)`, `.tint`), so dark mode works without extra code. One accent colour, set in the asset catalogue.
- Colour is never the only way something is shown (add a symbol or words).
- Grey text (`.secondary`, `.tertiary`) at small sizes can fail Apple's contrast audit ("Contrast nearly passed"), even though it's a system colour. Use it only for less important text, at `.body` size or larger, or use `.primary`. Learned on the first real Mac run of 0.5.
- Buttons fail it too. In the Squish test (13 Dec), `.bordered` buttons with the default blue text on grey, and the default `.borderedProminent` (white on system blue, about 3.8:1), both failed at body size; making the label bold didn't help. `.bordered` with `.foregroundStyle(.primary)`, plus a `.tint(...)` for colour, passed.
- At the largest text size, button rows must wrap or stack (for example `ViewThatFits` with an `HStack` and a `VStack`): labels breaking letter by letter is a failure, not cosmetic. The screenshot shows it even when the audit passes.
- Check the dark-mode screenshot as carefully as the light one.

**Touch and layout.**
- Everything tappable is at least 44 × 44 points.
- Respect the safe areas and standard margins. Content first; one main action per screen, easy to reach.
- Destructive actions use `role: .destructive` and ask to confirm. Alerts only for things that need an answer now.

**Accessibility.**
- Every control has a label people can understand; buttons that only show an icon get `.accessibilityLabel(...)`. Decorative images are hidden from VoiceOver.
- Group what belongs together (`.accessibilityElement(children: .combine)`), and keep VoiceOver's order the reading order.
- Respect Reduce Motion (`@Environment(\.accessibilityReduceMotion)`) for any custom animation.

**States and feedback.**
- Every screen has a loading state, an empty state and an error state, in plain words with a way forward.
- Haptics only for meaningful moments (success, a warning), not every tap.

**App icon.** Make it with Icon Composer (Apple's tool for the new layered icons), not a flat PNG, and check it in light, dark and tinted.

When a rule needs more detail, read the matching page of the Human Interface Guidelines (developer.apple.com/design/human-interface-guidelines) or Apple's WWDC design sessions, and follow Apple over this checklist.

## 4. /appling:design: review an app

1. Make sure the tools from step 1 are in place.
2. List the app's main screens (from the code and the UI tests) and show the list to the user.
3. Write or extend `DesignUITests` in the UI test target: one test per screen that goes there, runs `applingAudit` and `applingDesignShots`. Use fakes from `-appling-uitest` for system UI and data.
4. Run `appling-try design --only <UITestTarget>/DesignUITests` (or `appling-try design --only <UITestTarget>/DesignUITests --with-backend` for screens that need the local backend).
5. Read every screenshot in the try's `attachments/` folder, light, dark and largest text, against the checklist. Report what passes and a short list of fixes, worst first, each with the screen, what's wrong and the rule.
6. Fix what the user agrees to, one fix per try, with notes, until the audit passes and the screenshots look right. Ask the user to look at the final screenshots: they judge how it looks.
7. Put each design lesson into the skill it belongs to: when a library skill's screen had the problem, add it to that skill's "What went wrong before" with `/appling:save`, so the next app doesn't repeat it.

## What tests can't prove

Whether it's beautiful, whether it feels like the brand, and how it feels on a real iPhone in the hand. Say so, and show the screenshots.
