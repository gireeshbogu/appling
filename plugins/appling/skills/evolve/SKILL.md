---
name: evolve
description: Appling step 3 - write other versions of a working feature, run the same tests on each with recorded tries, and keep the best one.
argument-hint: <feature> [how many versions, default 2]
disable-model-invocation: true
---

# Evolve a feature

Arguments: **$ARGUMENTS**. The feature slug comes first, then optionally how many new versions to try (default 2, at most 3).

## 0. Check the starting point

- The feature must already pass. Run `appling-try <feature> --variant base --only <the same test>` and check it passes; that is the baseline to beat. If it fails, stop and suggest `/appling:feature` first.
- The project must be a git repository with no uncommitted changes to the feature's files. If there are changes, ask the user to commit or stash them first. Never discard their work.

## 1. Plan different versions

Each version must take a **different approach**, not rename variables. Examples:
- a different API or framework (e.g. `PKPaymentButton` in a `UIViewRepresentable` vs SwiftUI's `PayWithApplePayButton`)
- a simpler structure with less code or fewer types
- a different way of handling state, errors or loading

Tell the user the versions in one line each before writing them.

## 2. Build each version in its own worktree

For each version `vN`:
1. `git worktree add ../<repo-name>-appling-<feature>-vN -b appling/<feature>-vN`
2. Write the version there. Keep the test identical; that is what makes the comparison fair.
3. From inside the worktree, run `APPLING_DIR=<main project>/.appling appling-try <feature> --variant vN --only <the same test>`. Setting `APPLING_DIR` keeps every try in the main project's traces, so they survive when the worktree is removed, while xcodebuild builds the worktree's code. Give each version up to 3 tries to pass, with notes as usual.

Run the versions one after another, not at the same time, because they share the Simulator.

## 3. Score

Make a small table of baseline vs each version:
- passed (required)
- lines of feature code (`git diff --stat` against the starting commit)
- build warnings in the feature's files (`grep -c "warning:" build.log`)
- test time (`duration_s` in `result.json`)
- a screenshot comparison if the versions look different (`appling-shot`)

Pick the winner: it must pass. Then prefer less code and fewer warnings, and explain the choice in one sentence. If the baseline is still best, say so; that is a useful result too.

## 4. Keep the winner

- **Ask the user before changing their main branch.** With approval, merge or cherry-pick the winning branch.
- Run `appling-try <feature>` once more in the main project, so the latest try there is the winner and it passes.
- Suggest `/appling:save <feature> <skill-name>` to save it as the next version of the skill. The card should say why this version won.
- Remove the worktrees with `git worktree remove <path>` and delete branches only when the user agrees.

## 5. Report

The table, the winner and why, and what was learned from the losing versions. Keep losing approaches as one-line notes for the skill card, under "Approaches tried".
