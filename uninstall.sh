#!/bin/bash
# Remove Skaynex from Omarchy and go back to the theme you had before.
#
# Switches to your previous theme first (the hook then restores your own
# starship.toml), puts back a bar saved by `skaynex bar`, and removes the
# links install.sh made. Backups in ~/.local/share/skaynex/backup are kept.

set -euo pipefail

ACCENTS=(crimson ice emerald violet custom)
THEMES_DIR="$HOME/.config/omarchy/themes"
HOOK_PATH="$HOME/.config/omarchy/hooks/theme-set.d/skaynex.sh"
BIN_PATH="$HOME/.local/bin/skaynex"
STATE_DIR="$HOME/.local/share/skaynex"
CURRENT_THEME_NAME="$HOME/.local/state/omarchy/current/theme.name"
FALLBACK_THEME="tokyo-night"

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
say() { printf '\033[1m::\033[0m %s\n' "$(tr_ "$@")"; }

current=$(cat "$CURRENT_THEME_NAME" 2>/dev/null || true)
if [[ $current == skaynex-* ]] && command -v omarchy >/dev/null; then
  previous=$(cat "$STATE_DIR/previous-theme" 2>/dev/null || echo "$FALLBACK_THEME")
  say "Switching back to %s" "$previous"
  omarchy theme set "$previous" || omarchy theme set "$FALLBACK_THEME"
fi

if [[ -f $STATE_DIR/shell.json.before-skaynex-bar && -x $BIN_PATH ]]; then
  "$BIN_PATH" bar reset || true
fi

# Only remove links that point into a Skaynex checkout.
remove_link() {
  local path=$1
  if [[ -L $path && $(readlink "$path") == *skaynex* ]]; then
    rm -f "$path"
  fi
}

for accent in "${ACCENTS[@]}"; do
  remove_link "$THEMES_DIR/skaynex-$accent"
done
# Every Skaynex icon and cursor theme link (shipped lights, named lights, custom).
# The app tiles and the launcher entries pointing at them.
python3 "$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)/tools/skaynex_app_icons.py" remove >/dev/null 2>&1 || true
[[ -L $HOME/.local/share/sounds/Skaynex ]] && rm -f "$HOME/.local/share/sounds/Skaynex"
for link in "$HOME"/.local/share/icons/Skaynex "$HOME"/.local/share/icons/Skaynex-*; do
  [[ -L $link && $(readlink "$link") == *skaynex* ]] && rm -f "$link"
done
remove_link "$HOOK_PATH"
remove_link "$BIN_PATH"
rm -f "$STATE_DIR/previous-theme"
rm -rf "$STATE_DIR/themes"
rm -f "$HOME/.local/share/applications/skaynex-settings.desktop"
[[ -L $HOME/.local/share/icons/hicolor/scalable/apps/skaynex.svg ]] && rm -f "$HOME/.local/share/icons/hicolor/scalable/apps/skaynex.svg"   # generated; your settings in ~/.config/skaynex stay

say "Skaynex removed. Backups, if any, are in %s/backup" "${STATE_DIR/#$HOME/~}"
