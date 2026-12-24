# Changes from upstream

This is the Asciiverse packaging of
[Termigate TD](https://github.com/Sanekek/Termigate_TD) by Sanekek, a tower
defense game in pixel art for the terminal, in Rust (MIT, `LICENSE`). Upstream
is the `upstream` remote; this build is upstream's `v0.5` tag. The
`asciiverse` branch carries the changes below, one small commit each, so that
updates merge easily.

## The game

Rules, maps, waves, art and texts are upstream's.

## Code

- **State folder** (`src/save.rs`, `src/session.rs`,
  `src/game/benchmark/report.rs`): progress was in
  `~/.local/share/termigate-td`, exported saves and benchmark reports wherever
  the game was started. All are now in `$XDG_STATE_HOME/termigate-td` (default
  `~/.local/state/termigate-td`), unless a full path is typed. Old progress is
  moved across once. Importing without a name takes the last export's name.
- **Session logging** (`src/log.rs`): off unless `LOG_LEVEL` is set, then to
  stderr. `LOG_LEVEL=info termigate-td 2>td.log` has what the game says and
  where the player is; `debug` adds every key and click.

## Packaging

- Upstream's workflows are removed on this branch: they fire on every `v*` tag
  and publish the browser version.
- `.github/workflows/asciiverse-release.yml` (new): av archives for Linux
  (static) and macOS, on x86-64 and ARM64, plus SHA256SUMS, on a `*-av.*` tag.
- **No Windows yet.** The game talks to the terminal through `libc` itself
  (`src/native.rs`); Windows needs the same few functions (raw mode, size,
  input with a timeout) on the console API, with VT input and output on.
  Planned as a second release.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py` (new):
  hub's smoke test against this repo's own release, for the time before the
  title is in the public catalog.
- `asciiverse/record-preview.sh`, `asciiverse/drive.py` (new): the catalog
  preview.
- `asciiverse/termigate-td.toml`, `.md`, `.cast` (new): the catalog manifest,
  store page and preview.
- `CLAUDE.md`, `PATCHES.md`, `UPSTREAM.md` (new): notes.
