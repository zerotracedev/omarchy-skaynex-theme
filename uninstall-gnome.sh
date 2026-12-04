#!/usr/bin/env bash
# Remove Skaynex from GNOME and put back the look you had before the first
# install-gnome.sh: settings, GTK and fastfetch files, the previously active
# theme, and ~/.zshrc lines added by Skaynex. Downloaded fonts are kept.
set -euo pipefail

ACCENTS=(crimson ice emerald violet custom)
THEMES_DIR="$HOME/.local/share/omarchy-themes"
STATE_DIR="$HOME/.local/share/skaynex-gnome"
BACKUP="$STATE_DIR/original"
BIN_PATH="$HOME/.local/bin/skaynex"
MARK="# skaynex-theme"

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
say() { printf '\033[1m::\033[0m %s\n' "$(tr_ "$@")"; }

[[ -d $BACKUP ]] || { echo "No backup in $BACKUP; nothing to restore." >&2; exit 1; }

# The day/night watcher first, so restoring the settings below does not wake it.
if [[ -f $HOME/.config/systemd/user/skaynex-mode.service ]]; then
  command -v systemctl >/dev/null && systemctl --user disable --now skaynex-mode.service >/dev/null 2>&1 || true
  rm -f "$HOME/.config/systemd/user/skaynex-mode.service"
  command -v systemctl >/dev/null && systemctl --user daemon-reload >/dev/null 2>&1 || true
fi

say "Restoring GNOME settings"
while IFS= read -r path; do
  [[ -n $path ]] || continue
  name=$(echo "$path" | tr '/' '_')
  dconf reset -f "$path"
  dconf load "$path" <"$BACKUP/dconf/$name.ini"
done <"$BACKUP/dconf/paths"

say "Restoring GTK and fastfetch files"
for path in .config/gtk-4.0/gtk.css .config/gtk-4.0/gtk-dark.css .config/gtk-4.0/assets \
  .config/gtk-3.0/gtk.css .config/fastfetch/config.jsonc; do
  rm -rf "${HOME:?}/$path"
  if grep -qxF "$path" "$BACKUP/files/present"; then
    mkdir -p "$HOME/$(dirname "$path")"
    cp -a "$BACKUP/files/$path" "$HOME/$path"
  fi
done

if [[ -f $BACKUP/current-theme ]]; then
  ln -sfn "$(cat "$BACKUP/current-theme")" "$THEMES_DIR/current"
elif [[ $(readlink "$THEMES_DIR/current" 2>/dev/null) == "$THEMES_DIR"/skaynex-* ]]; then
  rm -f "$THEMES_DIR/current"
fi

if [[ -f $HOME/.zshrc ]] && grep -qF "$MARK" "$HOME/.zshrc"; then
  cp "$HOME/.zshrc" "$STATE_DIR/zshrc.before-uninstall"
  sed -i "/$MARK\$/d" "$HOME/.zshrc"
fi

for accent in "${ACCENTS[@]}"; do
  rm -rf "${THEMES_DIR:?}/skaynex-$accent"
done
# Every Skaynex icon and cursor theme link (shipped lights, named lights, custom).
# The app tiles and the launcher entries pointing at them.
"$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)/bin/skaynex" icons remove >/dev/null 2>&1 || true
[[ -L $HOME/.local/share/sounds/Skaynex ]] && rm -f "$HOME/.local/share/sounds/Skaynex"
for link in "$HOME"/.local/share/icons/Skaynex "$HOME"/.local/share/icons/Skaynex-* "$HOME"/.icons/Skaynex "$HOME"/.icons/Skaynex-*; do
  [[ -L $link && $(readlink "$link") == *skaynex* ]] && rm -f "$link"
done
# The default cursor skaynex cursor chose.
[[ -f $HOME/.icons/default/index.theme ]] && grep -q '^Inherits=Skaynex' "$HOME/.icons/default/index.theme" && rm -f "$HOME/.icons/default/index.theme"
[[ -L $BIN_PATH && $(readlink "$BIN_PATH") == *skaynex* ]] && rm -f "$BIN_PATH"
rm -rf "$BACKUP"
rm -rf "$HOME/.local/share/skaynex/themes"
rm -f "$HOME/.local/share/applications/skaynex-settings.desktop"
[[ -L $HOME/.local/share/icons/hicolor/scalable/apps/skaynex.svg ]] && rm -f "$HOME/.local/share/icons/hicolor/scalable/apps/skaynex.svg"   # generated; your settings in ~/.config/skaynex stay

say "Skaynex removed. Close all GNOME Terminal windows and reopen apps to see your old look."
