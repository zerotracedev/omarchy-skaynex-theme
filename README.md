# Skaynex

**A glass desktop for Linux. One design, any light.**

![Skaynex in Crimson, Ice, Emerald and Violet](docs/board.png)

Skaynex makes your desktop look like it is built from glass. Windows, the bar,
menus, the launcher and notifications are frosted panes over a night sky; their
rims catch the light from above; they rise into place when they open. Every
wallpaper is built around a coloured light, so what shows through the glass is
colour, never clutter.

It runs on **Omarchy**, on **Hyprland** on any distribution (Arch, CachyOS,
Fedora, openSUSE, NixOS, Ubuntu…), and on **GNOME** (Ubuntu, Fedora, Debian…).

> The pictures in this README are renders made by [`tools/`](tools/), not
> screenshots of a running desktop.

## Install

```bash
git clone https://github.com/zerotracedev/omarchy-skaynex-theme.git ~/.local/share/skaynex-theme
cd ~/.local/share/skaynex-theme
./setup.sh --check     # what this system has and still needs, with the install command
./setup.sh             # installs for the desktop you are running
```

`setup.sh` picks the right installer; you can also run it yourself:

| Desktop | Installer | What you get |
|---|---|---|
| **Omarchy** | `./install.sh` | Everything: window glass, motion, the Omarchy bar, menus, launcher and lock screen as glass, sunrise intro and living aurora wallpaper |
| **Hyprland 0.55+**, any distro | `./install-hyprland.sh` | Window glass and motion, plus a glass Waybar, Rofi launcher, mako notifications and hyprlock lock screen |
| **GNOME** | `./install-gnome.sh` | Colours, wallpapers, icons, GTK apps, a glass top bar (Open Bar) and a glass terminal. GNOME cannot blur behind ordinary windows, so app windows stay solid |

Every installer works inside your home directory, never needs `sudo`, saves
whatever it replaces first, and has an uninstaller that puts it all back
(`uninstall.sh`, `uninstall-hyprland.sh`, `uninstall-gnome.sh`). On Hyprland,
your own `hyprland.lua` gets exactly one guarded line, so a problem in Skaynex
can never take your configuration down with it.

`skaynex doctor` knows the package names on Arch, Debian/Ubuntu, Fedora and
openSUSE and prints the one command that installs what is missing.

## Lights

Four lights ship with hand-tuned wallpapers, a sunrise intro and an aurora loop:

| | | |
|---|---|---|
| **Crimson** | `#ff2e55` | a red signal through the night |
| **Ice** | `#7cc4ff` | moonlight on frozen glass |
| **Emerald** | `#2ee6a6` | aurora over a quiet horizon |
| **Violet** | `#9b7bff` | electric dusk |

Six more are built for you on demand: **Amber, Rose, Ocean, Lime, Coral, Mono**.

![The on-demand lights](docs/lights.png)

And any colour at all:

```bash
skaynex accent "#ff8800"
```

Skaynex keeps your colour's hue and character, then moves its lightness until
it meets measured contrast targets on the glass (WCAG 4.5:1 for focus and
selection, 8:1 for accent text), and builds the soft, deep and companion tones
around it. A navy becomes a readable blue; a grey stays grey. Wallpapers,
icons, rims, the bar, the terminal and the prompt are all made in it.

## Settings

Open **Skaynex Settings** from your launcher (or run `skaynex app`):

![Skaynex Settings](docs/settings.png)

Or use the command, or edit `~/.config/skaynex/config`:

```bash
skaynex set glass strong     # off, soft, balanced, strong
skaynex set motion calm      # lively, calm, off
skaynex set gaps wide        # compact, normal, wide
skaynex set corners 18       # 0 - 24
skaynex settings             # show them
```

Each word stands for a set of values that belong together: a stronger glass
comes with a wider blur *and* more see-through bar, cards and terminals, so no
combination looks half-finished. Your settings survive updates.

## Wallpapers without limit

Horizon, Aurora, Drift and Refraction, in your light, at any size. Every new
variation is one nobody has seen before:

```bash
skaynex wallpaper new                    # a new variation of every scene
skaynex wallpaper new aurora --size 5120x1440
```

![The four scenes in the four shipped lights](docs/wallpapers.png)

## Icons

369 icons per light: glass folders, file types, drives, trash, and apps by what
they do (terminal, files, settings, browser, editor, calendar, music…), with
simplified drawings for 16 and 24 px. Brand logos are not redrawn; anything not
drawn is inherited from Adwaita.

![Skaynex icons](docs/icons.png)

## Cursors, sounds and the boot splash

A full glass cursor set (83 cursor names, animated busy light) and a sound
theme of struck glass in one pentatonic scale, both installed with the theme.
The boot splash is optional, needs `sudo`, and is not needed on Omarchy (which
draws its own from the theme colours):

```bash
./install-plymouth.sh ice        # then: ./install-plymouth.sh --preview, before rebooting
./install-plymouth.sh --remove
```

![Skaynex cursors](docs/cursors.png)

## Editors

VS Code, Neovim and btop themes in all ten lights:

```bash
skaynex editors     # Neovim :colorscheme skaynex-ice · btop theme skaynex-ice · VS Code "Skaynex Ice"
```

## Frost: Skaynex by day

![Frost](docs/frost-board.png)

The same glass on frosted white: light glass icons, a light bar and menus,
light terminals, and four day wallpapers (Daybreak, Glacier, Silk, Prism) in
every light. On GNOME, Skaynex follows the system: switch GNOME to light
(Settings > Appearance, or the quick settings) and the wallpaper, top bar,
every menu, dock, icons, GTK apps and open terminals turn Frost; switch back
and night returns.

```bash
skaynex mode auto     # follow the system (default)
skaynex mode night    # always night
skaynex mode frost    # always Frost
```

Frost is on GNOME for now; Omarchy and Hyprland stay night.

## Time of day

```bash
skaynex auto on     # 06-11 Ice · 11-17 Emerald · 17-21 Crimson · 21-06 Violet
skaynex set schedule 7-19:ice,19-7:violet
```

## All commands

```bash
skaynex                       # the active light
skaynex accent ice            # crimson ice emerald violet | amber rose ocean lime coral mono | "#rrggbb"
skaynex accent next           # cycle the shipped lights
skaynex set <key> <value>     # glass motion gaps corners
skaynex mode auto|night|frost # GNOME: Frost by day, night after dark
skaynex wallpaper new [scene] [--size WxH]
skaynex app                   # Skaynex Settings
skaynex doctor                # what is missing, and how to install it
skaynex auto on | off         # follow the time of day
skaynex editors               # VS Code, Neovim, btop themes
skaynex bar | bar reset       # Omarchy: glass bar preset
skaynex update                # pull the latest Skaynex and re-apply it
```

## Why the Omarchy installer links instead of `omarchy theme install`

`omarchy theme install` of this repository gives you Skaynex's colours,
wallpapers and glass shell surfaces. But Omarchy treats a theme cloned that way
as untrusted and drops its Lua and terminal configs, which is where the window
glass, rims, shadows, motion and see-through terminals live. `install.sh` builds
the themes into your home directory and links them, which makes them yours, so
Omarchy loads all of it.

## How it is built

One palette drives every file on every desktop, so the lights can never drift
apart, and every theme file is generated from your settings into
`~/.local/share/skaynex/themes`, never into the checkout.

```
templates/                 theme files with @{name} placeholders
  *.tpl                      Omarchy: hyprland.lua, shell.toml, colors.toml, terminals, Starship
  hyprland/*.tpl             Hyprland: skaynex.lua, Waybar, Rofi, mako, hyprlock
  gnome/*.tpl                GNOME: GTK, GNOME Terminal, prompt, greeting
variants/<light>/          the shipped lights as Omarchy themes, with wallpapers and motion
icons/Skaynex-<Light>/     icon themes
tools/
  skaynex_art/               palette and colour derivation, wallpapers, motion, mockups, terminal logo
  skaynex_icons/             icon painter and catalogue
  skaynex_theme/             template builder and settings
  skaynex_make.py            what the skaynex command calls: themes, lights, wallpapers, config
  skaynex_settings.py        Skaynex Settings (GTK 4 / libadwaita)
  skaynex_doctor.py          skaynex doctor
  render.py, build.py, icons.py   rebuild the shipped artwork and files
bin/skaynex                the command
hooks/theme-set.sh         Omarchy: swaps the Skaynex prompt and icons in and out
tests/                     Lua check, and install/switch/uninstall tests for all three desktops
```

```bash
python3 tools/build.py                 # theme files for the shipped lights
python3 tools/render.py all            # wallpapers and mockups (Pillow)
python3 tools/render.py motion         # intros and loops (Pillow + ffmpeg; slow)
python3 tools/icons.py --preview       # icon themes (preview needs cairosvg)
python3 tests/check_hyprland_lua.py    # runs every generated Lua file (needs lupa)
bash tests/test_install.sh             # Omarchy, in a throwaway HOME
bash tests/test_hyprland_install.sh    # Hyprland, with stubbed hyprctl and friends
bash tests/test_gnome_install.sh       # GNOME, in its own D-Bus session
```

## Packages

Arch: `packaging/arch/PKGBUILD` builds `skaynex-git` (files in
`/usr/share/skaynex`, the command in `/usr/bin`); then `skaynex setup`.

## Tested how

Every push runs the install, switch and uninstall tests for all three
desktops, runs every generated Hyprland file in a Lua VM, and checks the
generated files with the real programs in an Arch container:
`Hyprland --verify-config` (0.57), `foot --check-config`, `alacritty migrate`,
`rofi -dump-theme`, and a Starship prompt actually rendered. The VS Code
extension was installed with VS Code's own installer and the Neovim schemes
loaded in Neovim 0.12. What has not been checked on real hardware yet: the
look of the glass and motion on a running Hyprland, and the boot splash.

## License

[MIT](LICENSE) © zerotracedev
