# q2-dailyred

[**Open the Daily Red ROM Patcher →**](https://lampsonlnguyen.github.io/q2-dailyred/)

**Q2 patcher:** https://lampsonlnguyen.github.io/q2-dailyred/

[**Play the original Daily Red online →**](https://daily-red.com/)

Full credit for the original game and daily battle concept goes to [amoi-builds / Daily Red](https://github.com/amoi-builds/dailyred). This repository is an unofficial Shanling Q2 port, not the original web game.

Battle RED with 100 levels Pokémon every day. A port of
[Daily Red](https://github.com/amoi-builds/dailyred) to Q2 Pod: one battle
per day against RED on a snowy summit, with the day's six random level-100
Gen 1–3 Pokémon — the same team for everyone that day, like Wordle.

Every battle runs on the real FireRed engine: the game is the
[pret/pokefirered](https://github.com/pret/pokefirered) decompilation with
Daily Red's source patch, built into a GBA ROM and played on the Q2 through
the gpSP core (the q2-boy GBA core). Nothing about battles is reimplemented
in the launcher.

> **Fan project.** Daily Red is a free, unofficial fan project, not
> affiliated with or endorsed by Nintendo, Creatures Inc., GAME FREAK inc.
> or The Pokémon Company. Pokémon and all related names, characters and
> game content are © Nintendo, Creatures Inc. and GAME FREAK inc.

## Quick start

1. Open the [Daily Red web patcher](https://lampsonlnguyen.github.io/q2-dailyred/).
2. Select your own unmodified English FireRed v1.0 ROM and apply the matching Daily Red BPS patch in your browser. If the published patch is unavailable, select a matching local BPS patch or follow the source-build instructions below.
3. Download the extensionless `dailyred` game data, or create a complete Q2 package on the website.
4. If downloading game data separately, get the ROM-free app from [GitHub Releases](https://github.com/lampsonlnguyen/q2-dailyred/releases/latest) and place `dailyred` in `.dailyred/`.
5. Copy `.dailyred/` to your SD card root and open Library → Games → Daily Red.

No ROM is uploaded to the server or included in the current release.

See the [User Guide](USER_GUIDE.md) for installation, controls and troubleshooting.

## How it works

```
pret/pokefirered @ 037335f + Daily Red patch + Q2 ROM patches
  ── make MODERN=1 ──▶ dailyred.gba (16 MB, built locally)
Q2 launcher ──▶ today's local date → FNV-1a seed → patch a RAM copy of the ROM
  ──▶ gpSP boots it → the game generates today's team → RED battle starts automatically
  ──▶ launcher polls the game's RAM status block → records win/loss in stats.json
```

- **One battle per day.** The seed is a hash of the local date, so everyone
  gets the same team on the same day. Once you finish (or quit mid-battle),
  the day is done: the launcher shows the result and a countdown to local
  midnight.
- **Quitting mid-battle counts as a loss.** The day counts as played from
  the moment RED's battle starts — same as the website.
- **Your record lives on the SD card** (`/mnt/mmc/dailyred/stats.json`):
  wins, losses, win streak, day streak. The game itself never saves.
- **Practice mode:** select Practice Run at any time, even after completing the daily battle. Each launch generates a new seed internally; practice boots with `daily=0` and records nothing.

See [DESIGN.md](DESIGN.md) for the full design (seed, stats state machine,
controls, screen, audio, and the list of unknowns).

## Build

The Q2-specific launcher changes are integrated into the application source. The fetch script applies the upstream Daily Red patch followed by the direct-battle and wheel-navigation ROM patches. For a one-command local build after installing both toolchains, run `bash scripts/patch-rom-to-use-wheel.sh`. It also supports an existing Daily Red source checkout and packages the locally built ROM in `dist/.dailyred/`. No Windows-specific paths are required.

You need git, a Linux host, and (for the card app) a Q2 sysroot. No ROM is
downloaded or used anywhere in this process — the ROM is built from source.

```sh
# 1. ARM toolchain for the ROM — pick ONE:
scripts/setup-linux.sh              # xPack GCC 14.2.1, project-local, no sudo
#   ... or: sudo apt install gcc-arm-none-eabi   (system GCC 13.2, simpler)

# 2. Fetch the decompilation and apply Daily Red and Q2 ROM patches (local scratch only)
scripts/fetch-pokefirered.sh        # pret/pokefirered @ 037335f → .build/pokefirered

# 3. Build the ROM (16 MB, verified to contain the DAILYRED-CONF-V2 magic)
scripts/build-rom-linux.sh          # → .build/rom/dailyred.gba

# 4. MIPS toolchain for the card app (one time; see DESIGN.md §8):
#    clang + ld.lld, and a Q2 sysroot at ~/.cache/q2/sysroot
sh src/build-q2.sh                  # → dist/.dailyred/ (q2app + run + q2-dailyred)

# 5. Copy locally built game data into the ROM-free app
cp .build/rom/dailyred.gba dist/.dailyred/dailyred
```

Host logic tests (seed, stats, ROM patch, status scan) need only a host `cc`:

```sh
sh tests/run_tests.sh
```

## Install

Copy `dist/.dailyred/` to the SD card root as `/.dailyred/` (so the card
holds `/.dailyred/q2app`, `/.dailyred/run`, `/.dailyred/q2-dailyred` and
`/.dailyred/dailyred`). Then open Library → Games → **Daily Red** on
the Q2 (Q2 Pod 1.9.0+).

The first launch creates `/mnt/mmc/dailyred/` (stats, saves, log). If the
ROM is missing, the launcher says so instead of failing.

## Title screen

Daily Red opens directly on the illustrated title menu. Daily Battle,
Practice Run and Exit are interactive rows over the top-center of the
summit artwork, below the logo. The selected row is red; other rows
are navy. The bottom panel displays the live date, record, win/day
streaks, daily status and countdown. Use the wheel to select, Centre
to confirm, or tap a visible row. Return exits; battles return to the
same title menu. Practice remains available after the daily battle.

The build generates `dist/.dailyred/title-menu.rgb565` from the bundled
32-color background using Python 3's standard library. It does not contain
static menu text or example statistics. To use higher-resolution or
custom artwork, prepare a background without baked-in controls, then run:

```sh
python3 -m pip install Pillow
python3 scripts/make-title-art.py daily-red.png
```

The converter writes a 375×320 little-endian RGB565 image (240,000 bytes).
Copy it alongside the card app; subsequent builds preserve valid artwork.
The menu overlays x=104–271, y=64–133; the stats panel starts at y=252.
No device-side image decoder or network connection is required. Missing
or invalid assets fall back to the original procedural mountain screen.
Only distribute artwork you have permission to redistribute.

## Play

| Q2 button | In battle | In menus |
|---|---|---|
| Tap Return | B / Back | Back |
| Hold Return for 1 second | Exit Daily Red | Exit Daily Red |
| Play/Pause | Not mapped to GBA | — |
| Previous / Next | Not mapped to GBA | — |
| Centre | A / Confirm | Confirm |
| Wheel | Cycle battle choices | Move one row |

Select **Run** and press **Centre** to exit straight to Q2 Pod, just like holding Return. Leaving a Daily battle counts as a loss. Practice leaves your record unchanged.

For Run to exit, update both the launcher and the game data. Rebuild with `bash scripts/patch-rom-to-use-wheel.sh` and copy the updated `dist/.dailyred/` folder to the card. Older game data still supports holding Return with the new launcher.

Menus and battles use Q2 Pod’s wheel sensitivity. At 50%, each step takes 56 raw wheel units. Rapid spins are limited to one step every 120 ms.

Swipe inward from either screen edge to open Pause (Resume / Picture / Exit to launcher). Original GBA music and sound effects play by default. On audio2-capable firmware, the pause menu can switch between game sound and Q2 music. On the first launch after updating, exit and re-enter Games if prompted to refresh the manifest.

- The battle starts automatically on entering the summit. Losing does not white you out.
- After the closing messages the game fades to black; the launcher returns
  to the launcher after a second.
- The launcher shows the local date; seeds are generated internally.

## Daily rules

- One battle per day, per the Q2's local date.
- The day counts as played the moment RED's battle starts. Leaving
  mid-battle — quitting, powering off, or the game restarting — is a loss.
- Win and day streaks break when a day is missed. Totals never reset.
- Practice runs are never recorded and never lock
  the daily battle.

## Licences

This repo's own code is AGPL-3.0 (`LICENSE`). It builds on Daily Red
(upstream), pret/pokefirered, libretro/gpsp, q2-boy and Q2 Pod — see
[ATTRIBUTION.md](ATTRIBUTION.md) for the full list, including the
GPL-2.0-or-later files copied from q2-boy and the GPL version 2 terms for
the combined gpSP binary.

Releases contain no ROM. Generate game data locally or use the browser patcher. See [patcher maintenance](docs/MAINTAINER.md). Only publish patches you have permission to distribute; do not commit full ROMs, BIOS files or saves.
