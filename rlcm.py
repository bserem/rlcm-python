#!/usr/bin/env python3
"""Linux port of RLCM's live challenge controls (https://github.com/loriswit/rlcm).

Reads and writes the running game's memory through /proc, so run it with sudo:
    sudo python3 -I rlcm.py
"""
import glob
import os
import random
import struct
import sys

BASE = 0x400000
CHALLENGE_PTR = 0xAE7868
SEED_PTRS = (0xAE483C, 0xC)

ONLINE, CHALLENGE_SEED, TYPE, GOAL, LIMIT, ISG = 0x268, 0x294, 0x298, 0x2A0, 0x2A4, 0x2C8
GENERATOR_SEED, DOJO_SEED = 0x714, 0x248

LEVELS = {"spikyroad": "The Neverending Pit", "run": "Land of the Livid Dead",
          "goingup": "The Infinite Tower", "drc": "Murfy's Dungeon", "shaolin": "The Dojo"}
# mode number: (name, goal unit or None, limit unit)
MODES = {0: ("As far as you can", None, "meters"),
         1: ("Grab them quickly", "lums", "sec"),
         2: ("Get there quickly", "meters", "sec"),
         3: ("Against the clock", "sec", "meters"),
         4: ("As many as you can", None, "lums"),
         5: ("As many as you can (time limit)", "sec", "lums")}


class Game:
    def __init__(self, mem_path):
        self.fd = os.open(mem_path, os.O_RDWR)

    def read(self, address, size):
        data = os.pread(self.fd, size, address)
        if len(data) != size:
            raise OSError("short read")
        return data

    def get(self, address, fmt="<i"):
        return struct.unpack(fmt, self.read(address, 4))[0]

    def put(self, address, value, fmt="<i"):
        os.pwrite(self.fd, struct.pack(fmt, value), address)

    def challenge(self):
        """Return the current challenge, or None when not inside one."""
        try:
            address = self.get(BASE + CHALLENGE_PTR, "<I")
            isg = self.read(address + ISG, 100).split(b"\0")[0].decode("ascii", "replace")
            if not isg.startswith("challenge_"):
                return None
            seeds = BASE
            for offset in SEED_PTRS:
                seeds = self.get(seeds + offset, "<I")
            level = isg.split("_")[1]
            generator = seeds + (DOJO_SEED if level == "shaolin" else GENERATOR_SEED)
            return {"address": address, "generator": generator, "level": level,
                    "difficulty": isg.split("_")[-1].split(".")[0],
                    "online": self.get(address + ONLINE) > 0,
                    "seed": self.get(address + CHALLENGE_SEED),
                    "ready": self.get(address + CHALLENGE_SEED) == self.get(generator),
                    "mode": self.get(address + TYPE),
                    "goal": self.get(address + GOAL, "<f"),
                    "limit": self.get(address + LIMIT, "<f")}
        except OSError:
            return None


def format_seed(seed):
    return struct.pack("<i", seed).hex(" ").upper()


def parse_seed(text):
    raw = bytes.fromhex(text)
    if len(raw) != 4:
        raise ValueError("a seed is 4 bytes, e.g. 1A 2B 3C 4D")
    return struct.unpack("<i", raw)[0]


def show(c):
    if c is None:
        print("Not in a challenge.")
        return
    name, goal_unit, limit_unit = MODES.get(c["mode"], ("Unknown", "", ""))
    print(f"{LEVELS.get(c['level'], 'Unknown level')} | {c['difficulty']} | "
          f"{'ONLINE (read only)' if c['online'] else 'training'}")
    print(f"  seed   {format_seed(c['seed'])}{'' if c['ready'] else '  (still loading)'}")
    print(f"  mode   {c['mode']}  {name}")
    goal = "n/a" if goal_unit is None else f"{c['goal']:g} {goal_unit}"
    print(f"  goal   {goal}")
    print(f"  limit  {c['limit']:g} {limit_unit}")


def command(game, words):
    c = game.challenge()
    if not words:
        return show(c)
    action, argument = words[0].lower(), " ".join(words[1:])
    if action not in ("seed", "random", "mode", "goal", "limit"):
        return print(HELP)
    if c is None:
        return print("Not in a challenge.")
    if c["online"]:
        return print("Online challenges are read only.")
    if action in ("seed", "random"):
        if not c["ready"]:
            return print("Challenge is still loading, try again.")
        seed = parse_seed(argument) if action == "seed" else random.randrange(2**31)
        game.put(c["generator"], seed)
        game.put(c["address"] + CHALLENGE_SEED, seed)
        print("Seed set. Restart the challenge in-game to apply it.")
    elif action == "mode":
        mode = int(argument)
        if mode not in MODES:
            raise ValueError("mode must be 0-5")
        game.put(c["address"] + TYPE, mode)
    else:
        game.put(c["address"] + (GOAL if action == "goal" else LIMIT), float(argument), "<f")
    show(game.challenge())


def find_game():
    for maps in glob.glob("/proc/[0-9]*/maps"):
        try:
            with open(maps, errors="replace") as f:
                for line in f:
                    if line.startswith(f"{BASE:08x}-") and line.rstrip().endswith("/Rayman Legends.exe"):
                        return maps.split("/")[2]
        except OSError:
            continue
    return None


HELP = """Commands:
  (Enter)          show the current challenge
  seed AA BB CC DD replay a seed (restart the challenge afterwards)
  random           new random seed
  mode N           """ + ", ".join(f"{n}={m[0]}" for n, m in MODES.items()) + """
  goal X           set the goal
  limit X          set the limit
  quit"""


def main():
    if os.geteuid() != 0:
        sys.exit("Run with sudo: sudo python3 -I " + os.path.abspath(__file__))
    pid = find_game()
    if pid is None:
        sys.exit("Rayman Legends is not running. Start it, then run this again.")
    game = Game(f"/proc/{pid}/mem")
    print(HELP)
    show(game.challenge())
    while True:
        try:
            words = input("rlcm> ").split()
            if words[:1] == ["quit"]:
                break
            command(game, words)
        except (EOFError, KeyboardInterrupt):
            break
        except (ValueError, OverflowError, struct.error, OSError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
