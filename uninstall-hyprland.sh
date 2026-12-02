#!/usr/bin/env bash
# Remove Skaynex from Hyprland (without Omarchy) and put back what
# install-hyprland.sh replaced: Waybar, Rofi, mako, hyprlock, GTK, Starship and
# fastfetch files, the icon theme, and the lines it added to hyprland.lua and
# the terminal configs. Your settings in ~/.config/skaynex stay.
set -euo pipefail

STATE_DIR="$HOME/.local/share/skaynex-hypr"
BACKUP="$STATE_DIR/original"
CURRENT="$HOME/.config/skaynex/current"
BIN_PATH="$HOME/.local/bin/skaynex"
INCLUDE_MARK="skaynex/current"

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
say() { printf '\033[1m::\033[0m %s\n' "$(tr_ "$@")"; }

[[ -d $BACKUP ]] || { echo "No backup in $BACKUP; nothing to restore." >&2; exit 1; }

say "Removing the lines Skaynex added"
for file in .config/hypr/hyprland.lua .config/kitty/kitty.conf .config/foot/foot.ini \
  .config/ghostty/config .config/alacritty/alacritty.toml; do
  if [[ -f $HOME/$file ]] && grep -qF "$INCLUDE_MARK" "$HOME/$file"; then
    grep -vF "$INCLUDE_MARK" "$HOME/$file" >"$HOME/$file.skaynex" || true
    mv "$HOME/$file.skaynex" "$HOME/$file"
  fi
done

say "Restoring your files"
for path in .config/waybar/config.jsonc .config/waybar/style.css .config/waybar/config .config/mako/config \
  .config/hypr/hyprlock.conf .config/gtk-4.0/gtk.css .config/gtk-3.0/gtk.css .config/gtk-3.0/settings.ini \
  .config/starship.toml .config/fastfetch/config.jsonc .config/rofi/config.rasi; do
  target="$HOME/$path"
  # Only remove what Skaynex put there: links into it, and its own rofi/gtk-3 stubs.
  if [[ -L $target && $(readlink "$target") == *skaynex* ]] || { [[ -f $target ]] && grep -qF "$INCLUDE_MARK" "$target"; }; then
    rm -f "$target"
  fi
  if grep -qxF "$path" "$BACKUP/present" && [[ ! -e $target ]]; then
    mkdir -p "$(dirname "$target")"
    cp -a "$BACKUP/files/$path" "$target"
  fi
done

if command -v gsettings >/dev/null; then
  [[ -s $BACKUP/icon-theme ]] && gsettings set org.gnome.desktop.interface icon-theme "$(tr -d "'" <"$BACKUP/icon-theme")" 2>/dev/null
  [[ -s $BACKUP/cursor-theme ]] && gsettings set org.gnome.desktop.interface cursor-theme "$(tr -d "'" <"$BACKUP/cursor-theme")" 2>/dev/null
  [[ -s $BACKUP/sound-theme ]] && gsettings set org.gnome.desktop.sound theme-name "$(tr -d "'" <"$BACKUP/sound-theme")" 2>/dev/null
  true
fi

# Every Skaynex icon and cursor theme link (shipped lights, named lights, custom).
# The app tiles and the launcher entries pointing at them.
python3 "$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)/tools/skaynex_app_icons.py" remove >/dev/null 2>&1 || true
[[ -L $HOME/.local/share/sounds/Skaynex ]] && rm -f "$HOME/.local/share/sounds/Skaynex"
for link in "$HOME"/.local/share/icons/Skaynex "$HOME"/.local/share/icons/Skaynex-*; do
  [[ -L $link && $(readlink "$link") == *skaynex* ]] && rm -f "$link"
done
rm -f "$CURRENT" "$HOME/.local/share/applications/skaynex-settings.desktop"
[[ -L $HOME/.local/share/icons/hicolor/scalable/apps/skaynex.svg ]] && rm -f "$HOME/.local/share/icons/hicolor/scalable/apps/skaynex.svg"
[[ -L $BIN_PATH && $(readlink "$BIN_PATH") == *skaynex* ]] && rm -f "$BIN_PATH"
rm -rf "$HOME/.local/share/skaynex/themes" "$STATE_DIR"

command -v hyprctl >/dev/null && hyprctl reload >/dev/null 2>&1 || true
pkill -SIGUSR2 -x waybar 2>/dev/null || true
command -v makoctl >/dev/null && makoctl reload 2>/dev/null || true

say "Skaynex removed. Restart Waybar and mako if they look unchanged."
