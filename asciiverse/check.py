"""Plays the start of level 1: keys, mouse, a new window size, saving, quitting.

    python3 check.py PATH/TO/termigate-td

The saves go to a scratch folder. Needs what play.py needs.
"""
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import WINDOWS, Play

home = tempfile.mkdtemp()
env = {"HOME": home, "LOCALAPPDATA": home, "XDG_STATE_HOME": "" if WINDOWS else home}
g = Play([os.path.abspath(sys.argv[1]), "--level", "1"], env=env)
g.wait(r"Gold 200")
g.wait(r"\d+ fps")
g.send("\x1b[C")
g.send("\r")
g.wait(r"Gold 130")                      # arrow and Enter built an archer tower
g.send("\x1b[<0;30;2M\x1b[<0;30;2m", 1)  # a click on the wave bar
if "PREPARE" in g.text():
    g.fail("the click did not call the wave")
print("ok: mouse")
g.resize(120, 34)
if len(g.text().splitlines()[0]) < 115 or not g.text().splitlines()[33].strip():
    g.fail("the new size is not in use")
print("ok: size;", g.wait(r"\d+ fps")[0])
g.send("q")
g.wait(r"Quit the game\?")
g.send("\x1b", 0.6)                      # Escape alone
if "Quit the game?" in g.text():
    g.fail("Escape did not close the question")
g.send("q")
g.wait(r"Quit the game\?")
g.send("y")
if code := g.exit():
    g.fail(f"exit code {code}")
if not (pathlib.Path(home) / "termigate-td" / "progress.txt").is_file():
    g.fail("no progress.txt")
print("ok: saved, quit", flush=True)
os._exit(0)
