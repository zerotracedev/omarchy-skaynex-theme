#!/bin/bash
# Skaynex theme-set hook, run by Omarchy after every theme switch:
#   ~/.config/omarchy/hooks/theme-set.d/skaynex.sh <theme-name>
#
# While a Skaynex theme is active, ~/.config/starship.toml points at the active
# theme's Skaynex prompt and GTK uses the matching Skaynex icon theme. Switching
# to any other theme puts the user's own starship.toml back exactly as it was
# (or removes ours if there was none); Omarchy itself resets the icons then.

set -euo pipefail

theme_name="${1:-}"
state_dir="$HOME/.local/share/skaynex"
saved_prompt="$state_dir/starship.user.toml"
no_user_prompt="$state_dir/starship.user.none"
prompt="$HOME/.config/starship.toml"
skaynex_prompt="$HOME/.local/state/omarchy/current/theme/starship.toml"

is_skaynex_prompt() {
  [[ -L $prompt && $(readlink "$prompt") == "$skaynex_prompt" ]]
}

use_skaynex_prompt() {
  [[ -f $skaynex_prompt ]] || return 0
  is_skaynex_prompt && return 0

  mkdir -p "$state_dir" "$(dirname "$prompt")"
  if [[ -e $prompt || -L $prompt ]]; then
    mv "$prompt" "$saved_prompt"
    rm -f "$no_user_prompt"
  else
    : >"$no_user_prompt"
  fi
  ln -s "$skaynex_prompt" "$prompt"
}

restore_user_prompt() {
  is_skaynex_prompt || return 0

  rm -f "$prompt"
  if [[ -e $saved_prompt || -L $saved_prompt ]]; then
    mv "$saved_prompt" "$prompt"
  fi
  rm -f "$no_user_prompt"
}

# Omarchy sets the Adwaita icons on every switch (omarchy-theme-set-gnome) and
# runs this hook after that, so the Skaynex icons win while Skaynex is active.
use_skaynex_icons() {
  local accent=${theme_name#skaynex-} icons
  if [[ $accent == custom ]]; then
    # Skaynex-Custom, or Skaynex-<Light> for a named light such as amber.
    icons=$(basename "$(find "$HOME/.local/share/skaynex/custom/icons" -mindepth 1 -maxdepth 1 -type d ! -name "*-Frost" 2>/dev/null | head -1)")
  else
    icons="Skaynex-${accent^}"
  fi
  [[ -d $HOME/.local/share/icons/$icons ]] || return 0
  command -v gsettings >/dev/null || return 0
  [[ -d $HOME/.local/share/icons/${icons}-Apps ]] && icons="${icons}-Apps"
  gsettings set org.gnome.desktop.interface icon-theme "$icons" 2>/dev/null || true
  if [[ -d $HOME/.local/share/sounds/Skaynex ]]; then
    gsettings set org.gnome.desktop.sound theme-name Skaynex 2>/dev/null || true
  fi
  if [[ -d $HOME/.local/share/icons/Skaynex/cursors ]]; then
    gsettings set org.gnome.desktop.interface cursor-theme Skaynex 2>/dev/null || true
    command -v hyprctl >/dev/null && hyprctl setcursor Skaynex 24 >/dev/null 2>&1 || true
  fi
}

# Leaving Skaynex: give the cursor back to the desktop's default.
restore_cursor() {
  command -v gsettings >/dev/null || return 0
  if [[ $(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null) == "'Skaynex'" ]]; then
    gsettings reset org.gnome.desktop.interface cursor-theme 2>/dev/null || true
  fi
  if [[ $(gsettings get org.gnome.desktop.sound theme-name 2>/dev/null) == "'Skaynex'" ]]; then
    gsettings reset org.gnome.desktop.sound theme-name 2>/dev/null || true
  fi
}

if [[ $theme_name == skaynex-* ]]; then
  use_skaynex_prompt
  use_skaynex_icons
else
  restore_user_prompt
  restore_cursor
fi
