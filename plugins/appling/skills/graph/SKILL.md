---
name: graph
description: Show what Appling has learned as an interactive graph - apps, the skills they saved, every try, and features not saved yet. Use when the user asks what Appling has learned, to see their skill library, or for a picture of their progress.
---

# Show what Appling has learned

1. Run `appling-graph`. It reads the shared library (`~/.appling/library`) and this project's traces, writes `~/.appling/graph.html`, and opens it in the browser.
   - The page shows apps as dark hubs and skills as circles around the apps that use them; skills shared by more apps are larger.
   - Every recorded try is a small dot: green passed, red failed.
   - Features in this project that aren't saved as skills yet are dashed.
   - Clicking a skill shows its versions, apps, tries, lessons and folder. The search box finds a skill by name.
2. Tell the user in a few lines what the command printed:
   - how many skills, apps and tries
   - the most shared skills
   - which skills still need a real-iPhone check
   - any feature not saved yet whose latest try passed, with the `/appling:save` command for it
3. If the library is empty, say so and suggest `/appling:feature` followed by `/appling:save`.

The page loads its graph library from cdnjs.cloudflare.com, so it needs an internet connection; without one it still shows the list. Run `appling-graph --no-open` to only write the file.
