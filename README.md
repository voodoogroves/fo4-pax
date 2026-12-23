# Pax

Personal project repo.

## Build and install

On the Steam Deck, with the game, Nuka-World, the handmade shotgun Creation Club content and the Creation Kit installed:

```
build/build.sh
build/install-mo2.sh
```

`build.sh` extracts what it needs, writes the models of every set, `PAX.esp` and the scripts into `~/Games/pax-build/PAX`, outside git. `install-mo2.sh` copies that into the MO2 mod "PAX"; nothing is written to the game folder.

Changed only words in a `docs/<set>/text.md`? `build/text-quick.sh` rebuilds and installs in seconds.

| Folder | Holds |
|---|---|
| `build/` | The build, the plugin builder (`build_plugin.py`) and the script compiler |
| `models/` | The model writer (`writeleg.py`), the placement and file code it uses, and mockups (`mockup_hat.py`) |
| `papyrus/` | Script sources |
| `docs/` | The handoff (`handoff.md`, start here), the rules for every suit (`production-spec.md`), one sheet per suit (`<set>/sheet.md`), the roadmap, `common.md`, `compatibility.md` (what the mod touches) and the area notes (`docs/<area>/notes.md`) |
| `work/` | Git-ignored: renders (`work/renders/`), plugin and model backups (`work/backups/`), listening copies (`work/audio/`). Pictures go here, not `~/Downloads` |
