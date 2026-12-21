# Daily Red for Q2

## v1.0.7

Works from either app folder. On Q2 Pod 2.0.6 and later the App Store can keep Daily Red in `.q2/apps/dailyred/` instead of `.dailyred/` at the card's root (`relocatable=1`); saves and stats move with it. The launcher finds its folder from `Q2_APP_DIR`.

## v1.0.6

Hold Return for one second to exit to Q2 Pod. Tap Return for B or Back. Wheel navigation is slower in battle and menus, respects system sensitivity, and drops extra steps from fast spins.

These controls work with existing game data. To make Run exit directly to Q2 Pod, rebuild the game data with this version's `bash scripts/patch-rom-to-use-wheel.sh` or use a matching BPS patch. No updated BPS is bundled. Exiting an unfinished Daily battle counts as a loss. Practice leaves your record unchanged.

Keep your existing saves and stats when updating the launcher.

## v1.0.5

The release contains no game ROM or BIOS. Read the included `README.txt` inside `.dailyred/` for installation instructions.

Use the [browser patcher](https://lampsonlnguyen.github.io/q2-dailyred/) with your own unmodified English FireRed v1.0 ROM and a matching Daily Red BPS patch. If no published patch is available, follow the [User Guide](USER_GUIDE.md) to build the game data locally.

Copy the extensionless `dailyred` output into the hidden `.dailyred` folder, then copy the folder to the root of your SD card. Open Library → Games → Daily Red. No ROM or BIOS is included. Existing legacy `dailyred.gba` installations remain supported.

Daily Red is an unofficial fan project, not affiliated with or endorsed by Nintendo, Creatures Inc., GAME FREAK inc. or The Pokémon Company.
