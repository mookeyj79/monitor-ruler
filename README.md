# monitor-ruler

A LittleBigMouse-style helper for Linux Mint, Debian and Ubuntu. It shows
real-world rulers on every screen, you slide them until they line up across the
bezels, and it writes a matching layout into the display settings so the mouse
crosses between monitors where you expect. Nothing keeps running afterwards,
unless you choose warp mode.

![Three monitors showing rulers in one shared physical coordinate system](docs/ruler-layout.png)

Every screen gets rulers in real centimetres, all measured from the same
origin. Select a monitor and slide its ruler until the numbers and the blue
5 cm lines carry straight on across the bezel:

![Close-up of two rulers lined up across a bezel](docs/ruler-seam.png)

Each screen also tells you what it is, how it sits relative to its neighbour,
and which keys do what:

![One screen with its ruler and information panel](docs/ruler-screen.png)

*The images are rendered by the script's own drawing code and arranged by
physical size and position; they show a 27" 1440p monitor between two 21.5"
1080p monitors, one of them in portrait.*

## Usage

```sh
./monitor-ruler status     # what you have, and how far off the seams are (read-only)
./monitor-ruler ruler      # the interactive rulers
./monitor-ruler help       # the full guide
./monitor-ruler warp       # the warp-mode helper, in the foreground
./monitor-ruler install    # optional: link into ~/.local/bin
```

Three modes, switched with `M` in the ruler:

| mode | what it does | stored in |
|---|---|---|
| `offset` | only moves monitors; native resolution, fully sharp; exact at the middle of each seam | the desktop's own display settings (Cinnamon, GNOME) |
| `scale` | also resamples every monitor to one common DPI (`xrandr --scale`), exact along the whole seam; X11 only | a one-shot login entry that runs and exits |
| `warp` | the `offset` layout, fully sharp, plus a background helper that moves the pointer to the matching physical spot whenever it crosses a seam, so the seam is exact along its whole length; X11 only | the desktop's display settings, plus a login entry that starts the helper |

Warp mode is the only one that keeps something running: a small process
that checks the pointer about 250 times a second while the mouse moves and
20 times while it rests. It pauses itself while the monitor arrangement
differs from the one you measured. Switching to another mode, or
`./monitor-ruler reset`, stops it and removes its login entry.

Every apply has a 15-second keep/revert countdown.

Needs `xrandr`, `python3-gi`, `python3-gi-cairo` and `gir1.2-gtk-3.0`, which
Mint, Ubuntu and Debian desktops install by default.

## Tests

```sh
python3 -m unittest discover tests
```

## License

MIT - see [LICENSE](LICENSE).
