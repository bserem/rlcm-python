# RLCM for Linux: Rayman Legends challenge controls in Python

Live controls for **Rayman Legends** challenges on Linux: see and change the
current challenge's seed, mode, goal and limit from a terminal. A Python rewrite
of the live controls in [RLCM by loriswit](https://github.com/loriswit/rlcm),
which needs .NET on Windows. This one needs no .NET or Wine setup and runs
alongside Rayman Legends on Steam/Proton.

Only want the challenges back, without the controls? Use
[Rayman Legends training room for Linux](https://github.com/bserem/rlcm-training-room),
which is just the mod file and install steps.

## Requirements

- Linux, with Rayman Legends running through Steam/Proton
- Python 3 (standard library only, nothing to `pip install`)
- `sudo`, because the script reads and writes the game's memory

## Install

The official Rayman Legends challenge server is dead, so you need the
[training room mod](https://github.com/bserem/rlcm-training-room) to get into a
challenge. It is included here as `patch_PC.ipk` (from RLCM 3.1.3,
MD5 `25c62f1f938b61c3915768e1255d7b17`).

1. Quit Rayman Legends.
2. If the game folder already has a `patch_PC.ipk` with a different MD5, rename
   it to `patch_PC.ipk.bak`.
3. From a terminal, inside this folder:

       cp -i patch_PC.ipk ~/.local/share/Steam/steamapps/common/"Rayman Legends"/

The script itself needs no installation. To remove the mod, delete
`patch_PC.ipk` from the game folder and restore your `.bak` if you made one.

## Use

1. Start Rayman Legends, jump into the **Training** painting and start a challenge.
2. In a terminal, inside this folder:

       sudo python3 -I rlcm.py

3. Type a command at the `rlcm>` prompt:

| Command            | Effect                                 |
|--------------------|----------------------------------------|
| (Enter)            | Show the current challenge             |
| `seed AA BB CC DD` | Set a seed, to replay a layout         |
| `random`           | Set a random seed                      |
| `mode N`           | Change mode (see below)                |
| `goal X`           | Change the goal                        |
| `limit X`          | Change the limit                       |
| `quit`             | Exit                                   |

Modes: 0 as far as you can, 1 grab them quickly, 2 get there quickly,
3 against the clock, 4 as many as you can, 5 as many as you can (time limit).

After changing the seed, restart the challenge in-game.
Online challenges are read only, as in the original.

## Troubleshooting

- "Rayman Legends is not running": start the game first, then the script.
- "Not in a challenge": enter a challenge, then press Enter.
- Wrong values: the memory addresses come from RLCM and depend on the game version.

## Related

- [rlcm-training-room](https://github.com/bserem/rlcm-training-room): the Rayman
  Legends training room mod on its own, for Linux and Steam.
- [RLCM](https://github.com/loriswit/rlcm): the original Rayman Legends
  challenges tool for Windows, by loriswit.
