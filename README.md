# monitor-ruler

**Line your monitors up by their real size, so the mouse crosses each bezel where you expect.**

[Usage](#usage) · [Modes](#modes) · [Tests](#tests) · [License](LICENSE)

A [LittleBigMouse](https://github.com/mgth/LittleBigMouse)-style helper for Linux Mint, Debian and Ubuntu. It shows
real-world rulers on every screen, you slide them until they line up across the
bezels, and it writes a matching layout into the display settings so the mouse
crosses between monitors where you expect. Nothing keeps running afterwards,
unless you choose warp mode.

Works on X11 desktops, and on GNOME under Wayland (offset mode only). One
Python file, no root needed. Mirrored monitors are not supported.

![Three monitors showing rulers in one shared physical coordinate system](docs/ruler-layout.png)

## Install

```sh
git clone https://github.com/mookeyj79/monitor-ruler.git
cd monitor-ruler
./monitor-ruler install    # optional: copy it to ~/.local/bin
```

`install` copies the script to `~/.local/bin`, so you can delete the clone
afterwards. To update, pull (or clone again) and run `./monitor-ruler install`
once more. `monitor-ruler uninstall` removes the copy and the login entries, and
keeps your measurement; run `monitor-ruler reset` first to forget that too. If
`~/.local/bin` is not on your `PATH` yet, log out and in again, or run
`./monitor-ruler` from the clone.

Try it:

```sh
monitor-ruler status       # lists your monitors, their DPI and the seam errors; changes nothing
```

Needs `xrandr`, `python3-gi`, `python3-gi-cairo` and `gir1.2-gtk-3.0`, which
Mint, Ubuntu and Debian desktops install by default. If they are missing:

```sh
sudo apt install x11-xserver-utils python3-gi python3-gi-cairo gir1.2-gtk-3.0
```

## Quick start

1. Put the monitors in the right order in the normal Display settings. Rough is fine.
2. Run `monitor-ruler ruler`.
3. Click a screen (or press `Tab`) and slide its ruler with the arrow keys or
   by dragging, until its numbers and blue lines carry straight on into the
   neighbouring screen.
4. Press `M` to pick a mode, then `Enter` to apply. You get 15 seconds to try
   the mouse; **Keep** saves it, otherwise it reverts by itself.

Every screen gets rulers in real centimeters, all measured from the same
origin. Select a monitor and slide its ruler until the numbers and the blue
5 cm lines carry straight on across the bezel:

![Close-up of two rulers lined up across a bezel](docs/ruler-seam.png)

Each screen also tells you what it is, how it sits relative to its neighbour,
and which keys do what:

![One screen with its ruler and information panel](docs/ruler-screen.png)

*The images are arranged by physical size and position. They show a 27" 1440p monitor between two 21.5"
1080p monitors, one of them in portrait.*

### Ruler keys

| key | does |
|---|---|
| `Tab` / click | select a monitor |
| arrows / drag | slide the selected ruler 1 mm (`Shift` 10 mm, `Ctrl` 0.1 mm) |
| `C` | center the monitor on its neighbour |
| `[` `]` | shrink / grow the ruler when it doesn't match a real ruler held to the screen (fixes a wrong EDID size) |
| `M` | switch mode: offset, scale, warp |
| `Enter` | apply, with the keep/revert countdown |
| `Esc` / `Q` | quit without changing anything |

## Usage

```sh
./monitor-ruler status     # what you have, and how far off the seams are (read-only)
./monitor-ruler            # the same, plus a hint at the next step
./monitor-ruler ruler      # the interactive rulers
./monitor-ruler help       # the full guide
./monitor-ruler warp       # the warp-mode helper, in the foreground
./monitor-ruler install    # optional: copy it to ~/.local/bin
```

More commands:

```sh
./monitor-ruler apply --dry-run              # print the layout the saved measurement gives, change nothing
./monitor-ruler apply --yes                  # re-apply the saved layout without the countdown
./monitor-ruler apply --yes --delay 5        # the same, after waiting 5 seconds (for login scripts)
./monitor-ruler set <name> --diagonal 27     # fix a monitor's size: --diagonal INCHES or --size WxH (mm)
./monitor-ruler set <name> --offset 12.5     # set the offset to its neighbour in mm
./monitor-ruler reset                        # undo scale mode, forget the measurement, stop the warp helper, remove login entries
```

`ruler` and `apply` also take `--mode offset|scale|warp` and, for scale mode,
`--reference <name>`: the monitor whose DPI the others take. `<name>` is the
output name `status` shows, such as `DP-1`.

## Modes

Three modes, switched with `M` in the ruler:

| mode | what it does | stored in |
|---|---|---|
| `offset` | only moves monitors; native resolution, fully sharp; exact at the middle of each seam | the desktop's own display settings (Cinnamon, GNOME); elsewhere a one-shot login entry |
| `scale` | also resamples every monitor to one common DPI (`xrandr --scale`), exact along the whole seam; X11 only | a one-shot login entry that runs and exits |
| `warp` | the `offset` layout, fully sharp, plus a background helper that moves the pointer to the matching physical spot whenever it crosses a seam, so the seam is exact along its whole length; X11 only | where `offset` stores it, plus a login entry that starts the helper |

Warp mode is the only one that keeps something running: a small process
that checks the pointer about 250 times a second while the mouse moves and
20 times while it rests. It pauses itself while the monitor arrangement
differs from the one you measured. Switching to another mode, or
`./monitor-ruler reset`, stops it and removes its login entry.

Every apply from the ruler, or `apply` without `--yes`, has a 15-second
keep/revert countdown. On Wayland the desktop shows its own keep dialog
instead.

Files it writes:

| file | when |
|---|---|
| `~/.local/bin/monitor-ruler` | `install` |
| `~/.config/monitor-ruler/config.json` | when you keep a layout or use `set`: the measurement and sizes |
| `~/.config/autostart/monitor-ruler.desktop` | scale mode, or offset and warp mode on desktops without their own display settings service |
| `~/.config/autostart/monitor-ruler-warp.desktop`, `~/.config/monitor-ruler/warp.pid` | warp mode |

If `XDG_CONFIG_HOME` is set, the last three rows go there instead of `~/.config`.

## Tests

```sh
python3 -m unittest discover tests
```

The tests need no display or GTK, and CI runs them on every pull request. To
run them before each commit too, turn on the hook once per clone with
`git config core.hooksPath .githooks`. To run one test:

```sh
python3 -m unittest tests.test_warp.SeamWarp.test_layout_is_the_readme_one
```

## License

MIT - see [LICENSE](LICENSE).
