#!/bin/sh
# Records the 100x30 catalog preview, asciiverse/termigate-td.cast
# (hub/RECORDING.md): level 3 of the campaign, with some upgrades bought,
# played by asciiverse/drive.py. asciinema records a tmux pane (own socket,
# no status line, no user config) that drive.py reads and plays into. 12
# frames a second keep the file small. Needs asciinema 3 and tmux.
#   asciiverse/record-preview.sh target/release/termigate-td [out.cast] [seconds]
set -eu
binary=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
here=$(cd "$(dirname "$0")" && pwd)
out=${2:-$here/termigate-td.cast}
seconds=${3:-50}
home=$(mktemp -d)
sock=avrec$$
trap 'tmux -L $sock kill-server 2>/dev/null; rm -rf "$home"' EXIT
mkdir "$home/bin" && cp "$binary" "$home/bin/termigate-td"
cd "$home"  # nothing in the recording names a local path
export HOME="$home" XDG_STATE_HOME="$home/state" PATH="$home/bin:$PATH" \
  USER=player LOGNAME=player TERM=xterm-256color COLORTERM=truecolor LANG=C.UTF-8
mkdir -p state/termigate-td
printf 'version=2\ntutorial_seen=1\ncurrency=12\nnext_level=2\ncleared=3\nupgrade_masks=7,3,1,3\nkingdom_masks=7,3,1\n' \
  > state/termigate-td/progress.txt
TERMIGATE_TD_FPS=12 tmux -L "$sock" -f /dev/null new-session -d -s rec -x 100 -y 30 \
  "termigate-td --level 3" \; set -g status off \; set -ga terminal-overrides ",*:Tc"
sleep 0.5
python3 -I "$here/drive.py" "$sock" rec "$seconds" &
drive=$!
asciinema rec --headless --overwrite -q --window-size 100x30 --idle-time-limit 2 \
  --capture-env "TERM,COLORTERM,LANG" --title "Termigate TD" \
  --command "tmux -L $sock attach -t rec" "$out" || true
wait "$drive"
