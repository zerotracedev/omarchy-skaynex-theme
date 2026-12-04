#!/usr/bin/env bash
# Switch the GNOME desktop between installed Omarchy-style theme ports.
#
#   switch.sh               list installed themes
#   switch.sh <theme>       apply one (wallpaper, icons, GTK, terminal, prompt, top bar, dock)
#
# Themes live in ~/.local/share/omarchy-themes/<theme>/ with a theme.env. Every
# config file points at ~/.local/share/omarchy-themes/current, so switching is
# one symlink plus a handful of dconf keys.
#
# A Skaynex theme may carry its Frost (day) twin in <theme>/frost/. Which one is
# used follows `mode` in ~/.config/skaynex/config (or $SKAYNEX_MODE):
#   auto    Frost while GNOME is light, night while it is dark (the default)
#   night   always night, and GNOME is set dark
#   frost   always Frost, and GNOME is set light
# In auto, GNOME swaps the wallpaper and the top bar by itself the moment the
# system turns light or dark; `skaynex mode watch` re-runs this for the rest.
set -euo pipefail

THEMES_DIR="${THEMES_DIR:-$HOME/.local/share/omarchy-themes}"
CONFIG="${SKAYNEX_CONFIG:-$HOME/.config/skaynex/config}"

if [[ $# -eq 0 ]]; then
  for env_file in "$THEMES_DIR"/*/theme.env; do
    [[ -e $env_file ]] && basename "$(dirname "$env_file")"
  done
  exit 0
fi

theme_dir="$THEMES_DIR/$1"
[[ -f $theme_dir/theme.env ]] || { echo "Unknown theme: $1" >&2; exit 1; }

# --------------------------------------------------------------------------- #
# Night or Frost
# --------------------------------------------------------------------------- #
mode_setting() {
  local value=${SKAYNEX_MODE:-}
  if [[ -z $value && -f $CONFIG ]]; then
    value=$(sed -n 's/^[[:space:]]*mode[[:space:]]*=[[:space:]]*\([a-z]*\).*/\1/p' "$CONFIG" | tail -1)
  fi
  case $value in night | frost) echo "$value" ;; *) echo auto ;; esac
}

setting=$(mode_setting)
night_dir=$theme_dir
frost_dir=""
[[ -f $theme_dir/frost/theme.env ]] && frost_dir="$theme_dir/frost"

case $setting in
  night) mode=night ;;
  frost) mode=frost ;;
  *) [[ $(dconf read /org/gnome/desktop/interface/color-scheme) == "'prefer-dark'" ]] && mode=night || mode=frost ;;
esac
active=$night_dir
[[ $mode == frost && -n $frost_dir ]] && active=$frost_dir

# shellcheck source=/dev/null
source "$active/theme.env"
ln -sfn "$active" "$THEMES_DIR/current"

# --------------------------------------------------------------------------- #
# Wallpaper: GNOME keeps one for light and one for dark and swaps them itself.
# --------------------------------------------------------------------------- #
wallpaper_of() { (source "$1/theme.env"; echo "$WALLPAPER"); }
day_wallpaper=$WALLPAPER
night_wallpaper=$WALLPAPER
if [[ $setting == auto ]]; then
  night_wallpaper=$(wallpaper_of "$night_dir")
  [[ -n $frost_dir ]] && day_wallpaper=$(wallpaper_of "$frost_dir") || day_wallpaper=$night_wallpaper
fi
dconf write /org/gnome/desktop/background/picture-uri "'file://$day_wallpaper'"
dconf write /org/gnome/desktop/background/picture-uri-dark "'file://$night_wallpaper'"
dconf write /org/gnome/desktop/background/picture-options "'zoom'"
dconf write /org/gnome/desktop/screensaver/picture-uri "'file://${LOCKSCREEN:-$WALLPAPER}'"

# --------------------------------------------------------------------------- #
# Icons, cursor, sounds, GTK
# --------------------------------------------------------------------------- #
# Prefer the variant with the user's own apps on Skaynex tiles (skaynex icons).
[[ -d $HOME/.local/share/icons/${ICONS}-Apps ]] && ICONS="${ICONS}-Apps"
# A Frost icon theme that is not installed yet: the night icons still work.
if [[ ! -d $HOME/.local/share/icons/$ICONS && $ICONS == *-Frost* ]]; then
  ICONS=${ICONS/-Frost/}
  [[ -d $HOME/.local/share/icons/${ICONS}-Apps ]] && ICONS="${ICONS}-Apps"
fi
dconf write /org/gnome/desktop/interface/icon-theme "'$ICONS'"
[[ -n ${CURSOR:-} ]] && dconf write /org/gnome/desktop/interface/cursor-theme "'$CURSOR'"
[[ -n ${SOUNDS:-} ]] && dconf write /org/gnome/desktop/sound/theme-name "'$SOUNDS'"
dconf write /org/gnome/desktop/interface/gtk-theme "'${GTK_THEME:-Adwaita-dark}'"
# Only a fixed mode sets the system's light/dark; auto follows it.
if [[ $setting != auto ]]; then
  dconf write /org/gnome/desktop/interface/color-scheme "'${COLOR_SCHEME:-prefer-dark}'"
fi

# Desktop icons: their names must stay readable on a Frost wallpaper.
if gsettings list-keys org.gnome.shell.extensions.ding 2>/dev/null | grep -qx dark-text-in-labels; then
  dconf write /org/gnome/shell/extensions/ding/dark-text-in-labels "$([[ $mode == frost && -n $frost_dir ]] && echo true || echo false)"
fi

# --------------------------------------------------------------------------- #
# GNOME Terminal: one profile per light, recoloured in place, so open
# terminals turn light or dark with the desktop.
# --------------------------------------------------------------------------- #
if [[ -n ${TERMINAL_PROFILE:-} ]]; then
  profiles=/org/gnome/terminal/legacy/profiles:
  dconf write $profiles/default "'$TERMINAL_PROFILE'"
  if [[ -n ${TERMINAL_BACKGROUND:-} ]]; then
    p="$profiles/:$TERMINAL_PROFILE"
    dconf write "$p/background-color" "'$TERMINAL_BACKGROUND'"
    dconf write "$p/foreground-color" "'$TERMINAL_FOREGROUND'"
    dconf write "$p/cursor-background-color" "'$TERMINAL_CURSOR'"
    dconf write "$p/cursor-foreground-color" "'$TERMINAL_BACKGROUND'"
    dconf write "$p/highlight-background-color" "'$TERMINAL_SELECTION'"
    dconf write "$p/highlight-foreground-color" "'${TERMINAL_SELECTION_FG:-#ffffff}'"
    dconf write "$p/palette" "$TERMINAL_PALETTE"
  fi
  dconf write /org/gnome/terminal/legacy/theme-variant "'${TERMINAL_VARIANT:-dark}'"
fi

# --------------------------------------------------------------------------- #
# Open Bar: the bar, every shell menu, notifications and the overview. It keeps
# a dark- and a light- copy of each colour and swaps them on its own when the
# system turns light or dark, so both are written.
# --------------------------------------------------------------------------- #
bar=/org/gnome/shell/extensions/openbar
bar_colours() {   # bar_colours <key prefix> <theme dir>
  local prefix=$1
  (
    # shellcheck source=/dev/null
    source "$2/theme.env"
    write() { [[ -n ${2:-} ]] && dconf write "$bar/$prefix$1" "$2"; return 0; }
    write bgcolor "${BAR_BG:-}"
    write bgcolor-wmax "${BAR_BG:-}"
    write mbgcolor "${BAR_MENU_BG:-}"
    write smbgcolor "${BAR_SUBMENU_BG:-}"
    write fgcolor "${BAR_FG:-}"
    write bcolor "${BAR_BORDER:-}"
    write bgcolor2 "${BAR_BORDER:-}"
    write accent-color "${BAR_ACCENT:-}"
    write hcolor "${BAR_ACCENT:-}"
    write mfgcolor "${MENU_FG:-}"
    write mscolor "${MENU_SELECTED:-}"
    write mhcolor "${MENU_HOVER:-}"
    write mbcolor "${MENU_BORDER:-}"
    write mshcolor "${SHADOW:-}"
    write shcolor "${SHADOW:-}"
    write hscd-color "${HIGHLIGHT:-}"
    write vw-color "${HIGHLIGHT:-}"
    write winbcolor "${HIGHLIGHT:-}"
  )
}
has_openbar=false
[[ -d $HOME/.local/share/gnome-shell/extensions/openbar@neuromorph ||
   -d /usr/share/gnome-shell/extensions/openbar@neuromorph ]] && has_openbar=true
has_dock=false
{ compgen -G "/usr/share/glib-2.0/schemas/*dash-to-dock*.xml" >/dev/null ||
  compgen -G "/usr/share/gnome-shell/extensions/ubuntu-dock*" >/dev/null ||
  compgen -G "$HOME/.local/share/gnome-shell/extensions/dash-to-dock*" >/dev/null; } && has_dock=true
dock=/org/gnome/shell/extensions/dash-to-dock

if [[ $has_openbar == true ]]; then
  bar_colours dark- "$night_dir"
  bar_colours light- "${frost_dir:-$night_dir}"
  if [[ $setting != auto ]]; then   # a fixed mode looks the same in both
    bar_colours dark- "$active"
    bar_colours light- "$active"
  fi
  bar_colours "" "$active"
  [[ -n ${BAR_ALPHA:-} ]] && dconf write "$bar/bgalpha" "$BAR_ALPHA"
  [[ -n ${BAR_RADIUS:-} ]] && dconf write "$bar/bradius" "$BAR_RADIUS.0"
  dconf write "$bar/dark-bguri" "'file://$night_wallpaper'"
  dconf write "$bar/light-bguri" "'file://$day_wallpaper'"
  # The dock is drawn as the same glass as the bar: same colours, rim and
  # highlight, and it turns light or dark together with the bar.
  if [[ $has_dock == true ]]; then
    dconf write "$bar/dashdock-style" "'Bar'"
    dconf write "$bar/dbradius" "$(( ${BAR_RADIUS:-12} + 8 )).0"
    dconf write "$bar/dborder" true
    dconf write "$bar/dshadow" true
    icon_size=$(dconf read $dock/dash-max-icon-size)
    dconf write "$bar/disize" "${icon_size:-40}.0"
  fi
  # Open Bar regenerates its stylesheet whenever this flag flips.
  if [[ $(dconf read "$bar/trigger-reload") == true ]]; then
    dconf write "$bar/trigger-reload" false
  else
    dconf write "$bar/trigger-reload" true
  fi
fi

# --------------------------------------------------------------------------- #
# Dock (only when Ubuntu Dock or Dash to Dock is installed).
# --------------------------------------------------------------------------- #
if [[ -n ${DOCK_BG:-} && $has_dock == true ]]; then
  dconf write $dock/background-color "'$DOCK_BG'"
  [[ -n ${DOCK_ALPHA:-} ]] && dconf write $dock/background-opacity "$DOCK_ALPHA"
  if [[ $has_openbar == true ]]; then
    # Open Bar paints the dock (above); the dock's own colour would cover it.
    dconf write $dock/transparency-mode "'DEFAULT'"
    dconf write $dock/custom-background-color false
  else
    dconf write $dock/transparency-mode "'FIXED'"
    dconf write $dock/custom-background-color true
  fi
  dconf write $dock/apply-custom-theme false
  dconf write $dock/custom-theme-shrink true
  dconf write $dock/running-indicator-style "'DOTS'"
  dconf write $dock/custom-theme-customize-running-dots true
  dconf write $dock/custom-theme-running-dots-color "'$DOCK_DOTS'"
  dconf write $dock/custom-theme-running-dots-border-color "'$DOCK_DOTS'"
  dconf write $dock/custom-theme-running-dots-border-width 0
fi

# Keep the chosen look (shape) over the new colours.
"$(dirname "$0")/looks.sh" reapply 2>/dev/null || true
"$(dirname "$0")/wallpapers.sh" reapply 2>/dev/null || true
"$(dirname "$0")/terminal.sh" reapply >/dev/null 2>&1 || true
[[ $(dconf read /org/gnome/shell/extensions/user-theme/name) == "'Skaynex'" ]] && "$(dirname "$0")/shell.sh" reapply >/dev/null 2>&1 || true
"$(dirname "$0")/files.sh" reapply >/dev/null 2>&1 || true

echo "Theme set: $NAME. Reopen apps and terminals to see it."
