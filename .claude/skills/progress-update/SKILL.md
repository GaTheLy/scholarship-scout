---
name: progress-update
description: Update docs/learning/progress.md whenever a piece changes status (started, built, committed) or Abel finishes alongside work (decision records, labeling, learning notes). Use before ending any turn that changed code, tests, or a piece's status.
---

# Update progress.md

`docs/learning/progress.md` is how Abel sees "piece N of ~38". Keep it true after every change.

## Statuses

- ⬜ not started
- 🔨 in progress or built, not yet committed
- ✅ committed (and pushed)

## Steps

1. **Status section:** set "Current piece: **N of ~38**, <name>" to the lowest piece that isn't ✅.
   Keep the batched-learning line accurate (which notes are still waiting on Abel).
2. **Roadmap table:** set each touched piece's status emoji. If pieces were merged or split,
   renumber and update the "~38" total everywhere.
3. **Work alongside the code:** add new items (e.g. a decision record a piece created) and tick
   finished ones (`- [x]`).
4. **Decisions made:** add any decision Abel made this turn, with the date.
5. **Built:** one bullet per piece: its files, and its test state (`N passed`). Say "(not yet committed)" until ✅.
6. **Schedule:** one line only (see the timeline-light-touch memory). Don't lecture.
7. **Never write** "What I understand (in my own words)". That section is Abel's.
   You may add his open questions verbatim under "Open questions".

Edit the file in place; don't rewrite sections you didn't need to touch.
