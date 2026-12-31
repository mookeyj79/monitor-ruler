# Monitor-Ruler

The whole tool is one executable Python file, `monitor-ruler` (no `.py`, no
package, standard library plus PyGObject/GTK 3). Keep it that way: users run
it straight from the clone or through `./monitor-ruler install`, which copies it
to `~/.local/bin` (`docs/adr/0001-install-copies-the-script.md`).

## Commands

```sh
python3 -m unittest discover tests                                          # all tests
python3 -m unittest tests.test_warp.SeamWarp.test_layout_is_the_readme_one  # one test
./monitor-ruler status                                                      # read-only check on a real display
```

The commit hook (`.githooks/pre-commit`) and CI run the same tests. Turn the
hook on once per clone: `git config core.hooksPath .githooks`.

The tests need no X display: `tests/test_warp.py` loads `monitor-ruler` as a
module with `SourceFileLoader`, so module-level code must stay free of display
or GTK work. Import `gi` inside the functions that need it, as the script does now.

## How it fits together

- Monitors come from `xrandr` on X11 and from Mutter's D-Bus display service on
  Wayland (GNOME only); `is_wayland()` picks the path. Physical sizes come from
  xrandr or the kernel's EDID copy.
- The model is a tree: a root monitor and, for each other one, a parent, a side
  and an offset in mm (`derive_model`, `load_model`). `plan_layout` turns it into
  pixel rects for a mode; `seam_errors` measures what is left over.
- Modes: `offset` (works everywhere), `scale` and `warp` (X11 only). `warp` is
  the one that keeps running: `Warper`, with a pid lock and a login entry under
  `~/.config/autostart`. `reset` or switching mode must stop it and remove that entry.
- Every apply ends in the 15-second keep/revert countdown (`ask_keep`), except
  `apply --yes` (for login entries) and Wayland, where the desktop shows its own
  keep dialog. Don't add another path that changes the layout without it.
- Settings live in `~/.config/monitor-ruler/config.json` (honours `XDG_CONFIG_HOME`).

## Conventions

- The README images are rendered by the script's own drawing code
  (`draw_ruler`) for the layout in `readme_layout()` in the tests. There is no
  script to regenerate them; don't edit them by hand.
- Keep the in-script `GUIDE` text (`./monitor-ruler help`) and the README in
  step when commands, keys or modes change.
- Target Linux Mint, Debian and Ubuntu desktops with only what they install by
  default (`xrandr`, `python3-gi`, `python3-gi-cairo`, `gir1.2-gtk-3.0`).
- Record design decisions and their reasons in `docs/adr/` (create it when
  the first one is worth keeping), not in the README or the `GUIDE` text.
