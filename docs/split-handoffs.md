# Task: split the PAX handoff (do this before the Sapper pipe fix)

Written 2026-12-23 from chat, agreed with the owner. Best on Opus. Docs only, no code. Delete this file in the same PR that finishes it.

First pull Rhodes `main` and read "Handoffs on a bigger project" in Rhodes `docs/work-process.md`. Apply it here, **for Sapper and Pharos only**.

1. **Set handoffs.** Make `docs/sapper/handoff.md` and `docs/pharos/handoff.md`, about 20 lines each. Use what is true on this machine, including Sapper work that is not pushed. Link `docs/sapper/pipe-fix.md` as Sapper's next step.
2. **Main handoff.** Make the first line of `docs/handoff.md` read `Phase: Prototype`. Replace the Sapper and Pharos detail with one line and a link each, and remove the "Do first" line under "Start here". Leave the finished sets as they are; the reset cleans those up.
3. **Ids.** In `build/MAP.md`, reserve an id block for each of the two sets. First check both branches and any unpushed work for ids already in use.
4. **`CLAUDE.md`.** Change the line that says `docs/handoff.md` is the one handoff for all PAX work.

The Pharos branch (`feature/pharos-seed`) edits `docs/handoff.md` too, and already conflicts with `main` in `docs/roadmap.md`. Do not resolve the roadmap conflict here; it belongs to the reset.

**Show the owner the drafts and the id blocks before committing. If anything disagrees, stop and ask.**

Next after this: `docs/sapper/pipe-fix.md`, in a fresh session.
