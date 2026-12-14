# fo4-pax

PAX ("Power Armor eXpansion"), a Fallout 4 mod.

types: [fo4-mod]

Before acting here, run context prep (once per session):

`python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`

Read each "Read now" doc and `docs/decisions.md` whole, read lookups only when the task matches it, then start with `README.md`. Rules: Rhodes `docs/memory-system.md`.

All of this project's work lives here: `docs/handoff.md` (the one handoff for all PAX work; start there, rewrite it at the end of a session), area notes in `docs/<area>/notes.md`, the build in `build/`, models in `models/`, scripts in `papyrus/`. `work/` is git-ignored; renders, backups and listening copies go there, never `~/Downloads`. Rhodes holds only cross-project things (decisions, shared scripts, the memory system); this repo's `nifpreview.py` and `esp.py` are copies of the shared ones there. Game assets and built plugins are never committed.
