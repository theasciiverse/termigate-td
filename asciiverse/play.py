"""Plays a game in a pseudo-terminal and reads its screen, on Linux, macOS and
Windows (a real console there). Needs pyte, and pywinpty on Windows.
"""
import codecs
import os
import re
import subprocess
import sys
import threading
import time

import pyte

WINDOWS = sys.platform == "win32"


class Play:
    def __init__(self, cmd, cols=100, rows=30, env=None):
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.raw, self.lock, self.code = "", threading.Lock(), None
        env = dict(os.environ, COLORTERM="truecolor", **(env or {}))
        if WINDOWS:
            from winpty import PtyProcess
            self.p = PtyProcess.spawn(subprocess.list2cmdline(cmd), env=env,
                                      dimensions=(rows, cols))
        else:
            import fcntl, pty, struct, termios
            pid, self.fd = pty.fork()
            if pid == 0:
                fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
                os.execvpe(cmd[0], cmd, dict(env, TERM="xterm-256color"))
            self.pid = pid
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        decoder = codecs.getincrementaldecoder("utf-8")("replace")
        while True:
            try:
                data = self.p.read(65536) if WINDOWS else \
                    decoder.decode(os.read(self.fd, 65536))
            except (EOFError, OSError):
                return
            with self.lock:
                self.raw += data
                # pyte knows no private-parameter SGR and the like: leave them out
                self.stream.feed(re.sub(r"\x1b\[[<>=][0-9;]*[a-zA-Z]", "", data))
            if "\x1b[6n" in data:
                self.send(f"\x1b[{self.screen.cursor.y + 1};{self.screen.cursor.x + 1}R", 0)

    def send(self, keys, wait=0.4):
        if WINDOWS:
            self.p.write(keys)
        else:
            os.write(self.fd, keys.encode())
        time.sleep(wait)

    def resize(self, cols, rows, wait=1.5):
        with self.lock:
            self.screen.resize(rows, cols)
        if WINDOWS:
            self.p.setwinsize(rows, cols)
        else:
            import fcntl, struct, termios
            fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        time.sleep(wait)

    def text(self):
        with self.lock:
            return "\n".join(line.rstrip() for line in self.screen.display)

    def wait(self, pattern, seconds=15):
        """The match, once the screen shows the pattern."""
        end = time.time() + seconds
        while time.time() < end:
            if m := re.search(pattern, self.text()):
                print("ok:", pattern, flush=True)
                return m
            time.sleep(0.1)
        self.fail(f"never saw {pattern!r}")

    def exit(self, seconds=10):
        """The exit code, once the game has ended."""
        end = time.time() + seconds
        while time.time() < end:
            if WINDOWS:
                if not self.p.isalive():
                    return self.p.exitstatus
            else:
                done, status = os.waitpid(self.pid, os.WNOHANG)
                if done:
                    return os.waitstatus_to_exitcode(status)
            time.sleep(0.1)
        self.fail("still running")

    def fail(self, why):
        print(self.text())
        print("FAILED:", why, flush=True)
        if WINDOWS:
            self.p.terminate(force=True)
        else:
            os.kill(self.pid, 9)
        os._exit(1)
