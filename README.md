# Croket! Yume no Banker Survival! — English Fan Translation

An unofficial English fan translation of the Game Boy Advance game
**Croket! Yume no Banker Survival!** (コロッケ！夢のバンカーサバイバル！), released in Japan in 2002 by Konami.
It's based on the manga and anime *Croket!* by Manavu Kashimoto (Shogakukan).

I played this game as a kid without understanding the story, so I translated it.

## What's translated (v1.2)

- All story dialogue, announcements, tutorials, battle quotes, the curry contest and system text (~1,950 lines)
- Title screen and logo, mode select menu and sub-menus
- Speaker name tags, HUD (LIFE / WALK / DASH), stage banners (HEAT START, CLEAR!!, ROUND 1/2)
- Status screen (SELECT) and the save/quit menu
- Versus and Gauntlet setup screens (character select, names, stats, stages, time, CPU level, rules)
- Fighter names before battles, ROUND 1–12 banners, link-cable check screen

Still Japanese: the author/publisher credit on the title screen (names only), and possibly some
picture-based text in later story chapters.

## How to play

This repo does **not** include the game. You need your own copy of the original Japanese ROM:

- `Croket! - Yume no Banker Survival! (Japan).gba`
- SHA-1: `f055eea6a8cf05b6b21555e0f12b44e64e7f058f`

Apply `patch/Croket - Yume no Banker Survival (English v1.2).ips` to it with
[Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/), Lunar IPS, or Floating IPS,
then play it in any GBA emulator (mGBA recommended).

## Repo layout

- `patch/` — the IPS patch (the actual release)
- `translation/en_*.txt` — the English script, one line per entry as `id|text` (`/` = new line)
- `translation/script_index.json` — where each line lives in the ROM (offsets and pointers, no game text)
- `tools/insert.py` — inserts the script into the ROM and repoints lines that don't fit in place
- `tools/gfx/*.py` — scripts that redraw each picture-based menu, banner and label in English
- `tools/build.sh` — rebuilds the patched ROM and IPS from your own ROM: `bash tools/build.sh path/to/rom.gba`

The graphics scripts also need a few helper files taken from your own ROM and emulator savestates
(the game font as `tools/gfx/font6.json` and some screen tilemaps). These are game data, so
they aren't in this repo. The text step (`tools/insert.py`) works on its own.

## Disclaimer

This is a non-commercial fan project. *Croket!* belongs to Manavu Kashimoto and Shogakukan,
and the game belongs to Konami. This repo has no ROMs or original game files, only a patch and
the tools used to make it. Please buy the original game.
