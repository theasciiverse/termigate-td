"""Defends a crossroads for the preview (asciiverse/record-preview.sh).

    python3 -I drive.py <tmux socket> <session> [seconds]

Level 3 at 100x30 with the camera in the middle of the map: builds from a
list as the gold comes in, calls the waves early, and turns the lights out
halfway.
"""
import re
import subprocess
import sys
import time

SOCK, SESS = sys.argv[1:3]
LENGTH = float(sys.argv[3]) if len(sys.argv) > 3 else 50
#        tower, x, y      (1 archers, 2 catapult, 3 barracks, 4 chapel)
PLAN = [("1", 20, 9), ("1", 18, 9), ("2", 19, 10), ("1", 22, 9), ("4", 23, 9),
        ("3", 21, 9), ("1", 18, 7), ("2", 20, 10), ("1", 24, 10), ("2", 16, 9),
        ("1", 25, 10), ("4", 18, 11)]
COST = {"1": 70, "2": 110, "3": 90, "4": 120}
at = [19, 9]


def tmux(*args):
    return subprocess.run(["tmux", "-L", SOCK, *args], capture_output=True,
                          text=True).stdout


def key(k, wait=0.12):
    tmux("send-keys", "-t", SESS, k)
    time.sleep(wait)


def build(tower, x, y):
    if tower != build.held:
        key(tower, 0.3)
        build.held = tower
    for name, d, i in (("Right", x - at[0], 0), ("Down", y - at[1], 1)):
        if d < 0:
            name = {"Right": "Left", "Down": "Up"}[name]
        for _ in range(abs(d)):
            key(name)
        at[i] += d
    key("Enter", 0.3)


build.held = "1"  # the game starts with the archers in hand
begin = time.time()
dark = started = False
while time.time() - begin < LENGTH:
    text = tmux("capture-pane", "-p", "-t", SESS)
    if not text.strip():
        break
    m = re.search(r"Gold (\d+)", text)
    gold = int(m[1]) if m else 0
    if PLAN and gold >= COST[PLAN[0][0]]:
        build(*PLAN.pop(0))
        continue
    if not started:
        key("e", 0.5)
        started = True
    elif "next wave in" in text and "to skip" in text:
        key("e", 0.5)
    if not dark and time.time() - begin > LENGTH * 0.72:
        key("n", 0.3)
        dark = True
    time.sleep(0.2)
print(re.search(r"Gold.*", text)[0] if "Gold" in text else text[:200], file=sys.stderr)
key("C-c", 0.5)
