<div align="center">

# Skaynex

**A glass desktop for Linux. Night and day, in any light.**

[![test](https://github.com/zerotracedev/omarchy-skaynex-theme/actions/workflows/test.yml/badge.svg)](https://github.com/zerotracedev/omarchy-skaynex-theme/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-ff2e55.svg)](LICENSE)
![Omarchy](https://img.shields.io/badge/Omarchy-ready-7cc4ff.svg)
![Hyprland](https://img.shields.io/badge/Hyprland-0.55%2B-2ee6a6.svg)
![GNOME](https://img.shields.io/badge/GNOME-45%2B-9b7bff.svg)

<img src="docs/hero.png" alt="Skaynex Crimson by night and as Frost by day" width="100%">

[Install](#install) · [Lights](#lights) · [Night and Frost](#night-and-frost) · [What you get](#what-you-get) · [Settings](#settings) · [Commands](#commands) · [How it is built](#how-it-is-built)

</div>

---

Skaynex makes your desktop look like it is built from glass. Windows, the bar,
menus, the launcher and notifications are frosted panes; their rims catch the
light from above; they rise into place when they open. Every wallpaper is built
around one coloured light, so what shows through the glass is colour, never
clutter.

It is a complete theme, not a colour scheme: wallpapers and living motion,
369 icons per light, a cursor set, a sound theme, terminal and editor themes,
a boot splash, a settings app, and a day version called **Frost**. Every file
is generated from one palette, so nothing ever drifts out of tune.

> The pictures in this README are renders made by [`tools/`](tools/), not
> screenshots. They show exactly the colours, sizes and spacing the theme
> files use.

## Install

### Omarchy: the quick way

```bash
omarchy-theme-install https://github.com/zerotracedev/omarchy-skaynex-theme
# on Omarchy 4 also: omarchy theme install https://github.com/zerotracedev/omarchy-skaynex-theme
```

Or from the Omarchy menu: **Install › Style › Theme**, then paste the URL. This
gives you the colours, wallpapers and glass shell. For the full theme (window
glass, motion, see-through terminals, icons, cursors, sounds and all four
lights), use the installer below. [Why there are two ways.](#why-omarchy-gets-an-installer)

### Every desktop: the full theme

```bash
git clone https://github.com/zerotracedev/omarchy-skaynex-theme.git ~/.local/share/skaynex-theme
cd ~/.local/share/skaynex-theme
./setup.sh --check     # what this system has and still needs
./setup.sh             # installs for the desktop you are running
```

| Desktop | Installer | What you get |
|---|---|---|
| **Omarchy** | `./install.sh` | Everything: window glass and motion, the Omarchy bar, menus, launcher and lock screen as glass, a sunrise intro and living wallpapers |
| **Hyprland 0.55+**, any distro | `./install-hyprland.sh` | Window glass and motion, a glass Waybar, Rofi launcher, mako notifications and hyprlock lock screen |
| **GNOME 45+** (Ubuntu, Fedora, Debian…) | `./install-gnome.sh` | Night and Frost that follow GNOME's light and dark switch, a glass top bar and dock, every shell menu, GTK apps, icons and a glass terminal |

**Safe by design.** Every installer works only inside your home directory and
never needs `sudo`. It saves what it replaces before it changes anything, and
the matching uninstaller (`uninstall.sh`, `uninstall-hyprland.sh`,
`uninstall-gnome.sh`) puts it all back. On Hyprland, your own `hyprland.lua`
gets exactly one guarded line, so a problem in Skaynex can never take your
configuration down with it.

Missing something? `skaynex doctor` knows the package names on Arch,
Debian/Ubuntu, Fedora and openSUSE and prints the one command to install it.
Arch users can also build `skaynex-git` from [`packaging/arch/PKGBUILD`](packaging/arch/PKGBUILD).

## Lights

Four lights ship with hand-tuned wallpapers, a sunrise intro and living loops:

| | Light | | |
|:-:|---|---|---|
| ![](https://img.shields.io/badge/-%20%20%20-ff2e55.svg) | **Crimson** | `#ff2e55` | a red signal through the night |
| ![](https://img.shields.io/badge/-%20%20%20-7cc4ff.svg) | **Ice** | `#7cc4ff` | moonlight on frozen glass |
| ![](https://img.shields.io/badge/-%20%20%20-2ee6a6.svg) | **Emerald** | `#2ee6a6` | aurora over a quiet horizon |
| ![](https://img.shields.io/badge/-%20%20%20-9b7bff.svg) | **Violet** | `#9b7bff` | electric dusk |

![Skaynex in Crimson, Ice, Emerald and Violet](docs/board.png)

Six more are built on demand: **Amber, Rose, Ocean, Lime, Coral and Mono**.

![The on-demand lights](docs/lights.png)

And any colour at all:

```bash
skaynex accent "#ff8800"
```

Skaynex keeps your colour's hue and character, then moves its lightness until
it meets measured contrast on the glass: WCAG 4.5:1 for focus and selection,
8:1 for accent text. It builds the soft, deep and companion tones around it. A
navy becomes a readable blue; a grey stays grey. Wallpapers, icons, rims, the
bar, the terminal and the prompt are all made in your colour.

## Night and Frost

![Frost: Skaynex by day](docs/frost-board.png)

**Frost** is Skaynex by day: the same glass on frosted white. It has white
glass icons with a thin lit rim, light menus that float above the bar, ink-dark
text at measured contrast, and four day wallpapers in every light.

On GNOME, Skaynex follows the system. Switch GNOME to light (in Settings ›
Appearance or the quick settings) and the wallpaper, top bar, every menu, the
dock, the icons, GTK apps and open terminals turn Frost. Switch back and night
returns.

```bash
skaynex mode auto     # follow the system (the default)
skaynex mode night    # always night
skaynex mode frost    # always Frost
```

![Frost wallpapers: Daybreak, Glacier, Silk and Prism](docs/frost-wallpapers.png)

Frost is on GNOME today; Omarchy and Hyprland stay night for now.

## What you get

<table>
<tr>
<td width="50%" valign="top">

**Glass and motion**
Blurred, see-through windows with lit rims and soft shadows; windows,
menus and workspaces rise and settle with tuned curves. *(Omarchy, Hyprland)*

**Wallpapers without limit**
Horizon, Aurora, Drift and Refraction by night, plus Daybreak, Glacier, Silk
and Prism by day. Each new variation is one nobody has seen before, at any
size. On Omarchy they come with a sunrise intro and living loops.

**369 icons per light**
Glass folders, file types, drives, trash, and apps by what they do, with
simplified drawings at 16 and 24 px. Your own apps keep their logos, set on a
Skaynex glass tile in your light.

</td>
<td width="50%" valign="top">

**Top bar, dock and every menu** *(GNOME)*
A floating glass bar, a glass dock with lit running dots, and the same colours
in quick settings, the calendar, notifications, context menus and the overview.

**Cursors, sounds, boot splash**
83 glass cursors with an animated busy light; a sound theme of struck glass in
one pentatonic scale; an optional Plymouth splash.

**Terminals and editors**
Alacritty, Kitty, Ghostty, Foot and GNOME Terminal, a Starship or
powerlevel10k prompt, a fastfetch greeting, and VS Code, Neovim and btop
themes in all ten lights.

</td>
</tr>
</table>

![Skaynex icons](docs/icons.png)
![Skaynex cursors](docs/cursors.png)

## Styles *(GNOME)*

Every part of the desktop has its own list of styles, drawn for both night and
Frost and coloured by your light. Pick each part on its own; the rest stays as
it is. See them all side by side in the
[style preview](https://zerotracedev.github.io/omarchy-skaynex-theme/preview.html)
([Frost](https://zerotracedev.github.io/omarchy-skaynex-theme/preview-frost.html)),
where clicking cards builds the command for you.

| Part | Styles | Command |
|---|---|---|
| Top bar | 20 · glass, glass-thick, thin, tall, sharp, neon, neon-islands, pill, outline-islands, aurora, aurora-vertical, islands, three-islands, retro, strip, line, ghost, candy, bottom, bottom-strip | `skaynex bar <style>` |
| Dock | 20 · glass, pill, square, neon, outline, ghost, mini, giant, fixed, strip, left, left-strip, right, right-strip, top, line, segment, metro, box, shadow | `skaynex dock <style>` |
| Right-click menu | 20 · glass, neon, pill, aurora, retro, card, ghost, roomy, compact, paper, underline, filled, outline, bubble, sharp, double, glow, frosted, muted, terminal | `skaynex menu <style>` |
| Quick settings | 14 · glass, pill, square, card, neon, outline, aurora, ios, material, minimal, filled, compact, large, underline | `skaynex shell <style>` |
| Files and GTK 4 apps | 8 · mac, glass, card, island, neon, minimal, compact, roomy | `skaynex files <style>` |
| Prompt | 18 · skaynex, capsule, powerline, frame, pure, minimal, lambda, neon, hacker, retro, ghost, arrow, island, two-line, dot, developer, clock, thin | `skaynex term prompt <style>` |
| Cursors | 7 · glass, night, neon, aurora, ice, emerald, violet | `skaynex cursor <style> [size]` |
| Ready-made sets | 8 · glass, neon, pill, aurora, retro, islands, ghost, bottom | `skaynex look <set>` |

Every command also takes `list`, `next` and `current`. A bottom bar sends the
dock to the top and a top dock sends the bar down, so the two never overlap.

![Top bar styles](docs/style-bar.jpg)

### Wallpapers to download

Sixteen scenes in 4K, each as a night and a Frost pair, are on the
[project page](https://zerotracedev.github.io/omarchy-skaynex-theme/#downloads)
and in [`docs/wallpapers/`](docs/wallpapers/). On GNOME, `skaynex bg next`
steps through the pairs and `skaynex bg gallery` renders the twelve gallery
scenes in your own light.

## Settings

Open **Skaynex Settings** from your launcher, or run `skaynex app`:

<p align="center"><img src="docs/settings.png" alt="Skaynex Settings" width="360"></p>

Or set them from the terminal, or edit `~/.config/skaynex/config`:

```bash
skaynex set glass strong     # off · soft · balanced · strong
skaynex set motion calm      # lively · calm · off
skaynex set gaps wide        # compact · normal · wide
skaynex set corners 18       # 0 – 24
skaynex mode auto            # auto · night · frost
```

Each word stands for a set of values that belong together. A stronger glass
brings a wider blur *and* a more see-through bar, cards and terminals, so no
combination looks half-finished. Your settings survive updates.

## Languages

Skaynex Settings, the `skaynex` command, the installers and `skaynex doctor`
speak your language. They follow your system language (`LANGUAGE`, `LANG`), so
there is nothing to set, and anything not yet translated stays English.

العربية · বাংলা · Čeština · Deutsch · Ελληνικά · English · Español · فارسی ·
Français · עברית · हिन्दी · Magyar · Bahasa Indonesia · Italiano · 日本語 · 한국어 ·
Nederlands · Polski · Português · Português (Brasil) · Română · Русский ·
Svenska · ไทย · Türkçe · Українська · Tiếng Việt · 简体中文 · 繁體中文

Translations live in [`po/`](po/) as standard gettext files. To add or improve
one, edit `po/<lang>.po` (or copy `po/skaynex.pot` to start a new language),
then run `python3 tools/i18n.py all`. No gettext tools are needed.

## Commands

```bash
skaynex                          # the active light
skaynex accent ice               # crimson ice emerald violet · amber rose ocean lime coral mono · "#rrggbb"
skaynex accent next              # cycle the shipped lights
skaynex mode auto|night|frost    # GNOME: Frost by day, night after dark
skaynex set <key> <value>        # glass · motion · gaps · corners
skaynex wallpaper new [scene]    # a new variation (--size 5120x1440 for any size)
skaynex bg next|<n>|gallery      # GNOME: night + Frost wallpaper pairs
skaynex look <set>               # GNOME: bar, dock and menu together
skaynex bar|dock|menu <style>    # GNOME: one part at a time (list · next · current)
skaynex shell <style>            # GNOME: quick settings panel
skaynex files <style>            # GNOME: Files and GTK 4 apps
skaynex term prompt <style>      # the prompt · term greeting on|off · term logo <style>
skaynex cursor <style> [size]    # cursor set and size
skaynex auto on|off              # change light with the time of day
skaynex icons                    # put newly installed apps on Skaynex tiles
skaynex editors                  # VS Code, Neovim and btop themes
skaynex app                      # Skaynex Settings
skaynex doctor                   # what is missing, and how to install it
skaynex update                   # pull the latest Skaynex and re-apply it
```

The optional boot splash needs `sudo`, so it is never installed for you. It is
also not needed on Omarchy, which draws its own splash from the theme colours:

```bash
./install-plymouth.sh ice        # then ./install-plymouth.sh --preview before rebooting
./install-plymouth.sh --remove
```

## Compatibility

| | Omarchy | Hyprland | GNOME |
|---|:-:|:-:|:-:|
| Colours, wallpapers, icons, cursors, sounds | ✓ | ✓ | ✓ |
| Blur behind windows | ✓ | ✓ | terminal only |
| Motion | ✓ | ✓ | GNOME's own |
| Glass bar, launcher, notifications, lock screen | ✓ | ✓ | bar, menus, dock |
| Frost (day) | planned | planned | ✓ follows the system |
| Settings app, any colour, time of day | ✓ | ✓ | ✓ |

## Why Omarchy gets an installer

`omarchy-theme-install` gives you Skaynex's colours, wallpapers and glass shell.
But Omarchy treats a theme installed from a URL as untrusted and drops its Lua
and terminal configs, and those hold the window glass, rims, shadows, motion
and see-through terminals. `install.sh` builds the themes in your home
directory and links them in, which makes them yours, so Omarchy loads all of
it.

## How it is built

One palette drives every file on every desktop. Every theme file is generated
from your settings into `~/.local/share/skaynex/themes`, never into the
checkout.

```
templates/                 theme files with @{name} placeholders
  *.tpl                      Omarchy: hyprland.lua, shell.toml, colors.toml, terminals, Starship
  hyprland/*.tpl             Hyprland: skaynex.lua, Waybar, Rofi, mako, hyprlock
  gnome/*.tpl                GNOME: GTK, GNOME Terminal, prompt, greeting (night and Frost)
variants/<light>/          the shipped lights as Omarchy themes, with wallpapers and motion
icons/Skaynex-<Light>[-Frost]/   icon themes
tools/
  skaynex_art/               palette, colour derivation, Frost, wallpapers, motion, mockups
  skaynex_icons/             icon painter and catalogue
  skaynex_theme/             template builder and settings
  skaynex_app_icons.py       your installed apps on Skaynex tiles
  skaynex_settings.py        Skaynex Settings (GTK 4 / libadwaita)
bin/skaynex                the command
po/, locale/               translations (gettext) and their compiled catalogues
lib/i18n.sh                translated messages for the shell scripts
tests/                     install, switch and uninstall tests for all three desktops
```

```bash
python3 tools/build.py                 # theme files for the shipped lights
python3 tools/render.py all            # wallpapers and mockups (Pillow)
python3 tools/render.py frost          # Frost wallpapers and design board
python3 tools/render.py motion         # intros and loops (Pillow + ffmpeg; slow)
python3 tools/icons.py --preview       # icon themes (preview needs cairosvg)
```

## Tested how

Every push runs the install, switch and uninstall tests for all three desktops:

- **Isolation:** each test runs in a throwaway home directory. The GNOME test
  also gets its own D-Bus session, so it never touches a real desktop.
- **Lua VM:** every generated Hyprland file is run in a Lua VM.
- **Real programs:** the generated files are checked by the real programs in
  an Arch container: `Hyprland --verify-config` (0.57), `foot --check-config`,
  `alacritty migrate`, `rofi -dump-theme`, and a Starship prompt actually
  rendered.
- **Editors:** the VS Code extension was installed with VS Code's own
  installer, and the Neovim schemes were loaded in Neovim 0.12.
- **Daily use:** the GNOME port runs on Ubuntu 24.04.

Not yet checked on real hardware: the look of the glass and motion on a running
Hyprland, and the boot splash.

```bash
bash tests/test_install.sh             # Omarchy
bash tests/test_hyprland_install.sh    # Hyprland
bash tests/test_gnome_install.sh       # GNOME
bash tests/test_i18n.sh                # every language complete, placeholders kept
python3 tests/check_hyprland_lua.py    # every generated Lua file (needs lupa)
```

## Contributing

Issues and pull requests are welcome. Change the templates or the painters in
`tools/`, never the generated files, then run `python3 tools/build.py` and the
tests above. New lights, scenes and icons are especially welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md) for the details and
[CHANGELOG.md](CHANGELOG.md) for what changed.

## License

[MIT](LICENSE) © zerotracedev. Brand logos shown on app tiles stay their
owners' and are never shipped. Skaynex only frames the icons already installed
on your machine.
