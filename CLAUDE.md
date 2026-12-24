# Termigate TD (Asciiverse packaging)

Sanekek's tower defense (Rust, only `libc`, MIT), packaged for the Asciiverse
catalog (id `termigate-td`, kind `game`, genre `tower defense`). A different game
from `termtd`. Not our code: keep our changes small and separate, and list
every one in PATCHES.md. Upstream's own guide for the code is `AGENTS.md`.

- `upstream` is github.com/Sanekek/Termigate_TD (branch `main`); ours is
  branch `asciiverse` (from the `v0.5` tag), `origin`
  github.com/theasciiverse/termigate-td. Never push upstream's tags.
- Build: `cargo build --release --locked`; test: `cargo test --locked`.
- Release: tag `v<upstream version>-av.<n>` and push it.
- The state is in `$XDG_STATE_HOME/termigate-td`; `TERMIGATE_TD_SAVE` names
  another save. Scripted runs set a scratch `HOME` and `XDG_STATE_HOME` in the
  same command.
- Preview: `asciiverse/record-preview.sh target/release/termigate-td`.
- Catalog drafts: `asciiverse/termigate-td.toml` and `.md`, copied to hub.
