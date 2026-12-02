#!/usr/bin/env bash
# Switch the GNOME desktop between installed Omarchy-style theme ports.
#
#   switch.sh               list installed themes
#   switch.sh <theme>       apply one (wallpaper, icons, GTK, terminal, prompt, top bar)
#
# Themes live in ~/.local/share/omarchy-themes/<theme>/ with a theme.env. Every
# config file points at ~/.local/share/omarchy-themes/current, so switching is
# one symlink plus a handful of dconf keys.
set -euo pipefail

THEMES_DIR="${THEMES_DIR:-$HOME/.local/share/omarchy-themes}"

if [[ $# -eq 0 ]]; then
  for env_file in "$THEMES_DIR"/*/theme.env; do
    [[ -e $env_file ]] && basename "$(dirname "$env_file")"
  done
  exit 0
fi

theme_dir="$THEMES_DIR/$1"
[[ -f $theme_dir/theme.env ]] || { echo "Unknown theme: $1" >&2; exit 1; }
# shellcheck source=/dev/null
source "$theme_dir/theme.env"

ln -sfn "$theme_dir" "$THEMES_DIR/current"

wallpaper_uri="'file://$WALLPAPER'"
lock_uri="'file://${LOCKSCREEN:-$WALLPAPER}'"
dconf write /org/gnome/desktop/background/picture-uri "$wallpaper_uri"
dconf write /org/gnome/desktop/background/picture-uri-dark "$wallpaper_uri"
dconf write /org/gnome/desktop/background/picture-options "'zoom'"
dconf write /org/gnome/desktop/screensaver/picture-uri "$lock_uri"
dconf write /org/gnome/desktop/interface/icon-theme "'$ICONS'"
if [[ -n ${CURSOR:-} ]]; then
  dconf write /org/gnome/desktop/interface/cursor-theme "'$CURSOR'"
fi
if [[ -n ${SOUNDS:-} ]]; then
  dconf write /org/gnome/desktop/sound/theme-name "'$SOUNDS'"
fi
dconf write /org/gnome/desktop/interface/gtk-theme "'Adwaita-dark'"
dconf write /org/gnome/desktop/interface/color-scheme "'prefer-dark'"

if [[ -n ${TERMINAL_PROFILE:-} ]]; then
  dconf write /org/gnome/terminal/legacy/profiles:/default "'$TERMINAL_PROFILE'"
fi

# Open Bar (only when the extension is installed).
if [[ -d $HOME/.local/share/gnome-shell/extensions/openbar@neuromorph ||
      -d /usr/share/gnome-shell/extensions/openbar@neuromorph ]]; then
  bar=/org/gnome/shell/extensions/openbar
  write_bar() { [[ -n ${2:-} ]] && dconf write "$bar/$1" "$2"; return 0; }
  write_bar bgcolor "${BAR_BG:-}"
  write_bar bgcolor-wmax "${BAR_BG:-}"
  write_bar mbgcolor "${BAR_MENU_BG:-}"
  write_bar smbgcolor "${BAR_SUBMENU_BG:-}"
  write_bar fgcolor "${BAR_FG:-}"
  write_bar bcolor "${BAR_BORDER:-}"
  write_bar bgcolor2 "${BAR_BORDER:-}"
  write_bar accent-color "${BAR_ACCENT:-}"
  write_bar hcolor "${BAR_ACCENT:-}"
  write_bar mfgcolor "${MENU_FG:-}"
  write_bar mscolor "${MENU_SELECTED:-}"
  write_bar mhcolor "${MENU_HOVER:-}"
  write_bar mbcolor "${MENU_BORDER:-}"
  write_bar hscd-color "${HIGHLIGHT:-}"
  write_bar bgalpha "${BAR_ALPHA:-}"
  write_bar bradius "${BAR_RADIUS:+$BAR_RADIUS.0}"
  write_bar vw-color "${HIGHLIGHT:-}"
  write_bar winbcolor "${HIGHLIGHT:-}"
  # Open Bar regenerates its stylesheet whenever this flag flips.
  if [[ $(dconf read "$bar/trigger-reload") == true ]]; then
    dconf write "$bar/trigger-reload" false
  else
    dconf write "$bar/trigger-reload" true
  fi
fi

echo "Theme set: $NAME. Reopen apps and terminals to see it."
