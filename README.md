# Pax

Personal project repo.

## Scripts

Papyrus sources are in `papyrus/`. On the Steam Deck, with the Creation Kit installed:

```
build/compile.sh PAX:Hello PAX:BlockWatch
build/install-mo2.sh
```

The game's base sources and all compiled output stay in `~/Games/papyrus/`, outside git. `install-mo2.sh` fills the MO2 mod "PAX Script Spike"; nothing is written to the game folder.
