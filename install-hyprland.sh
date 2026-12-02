#!/usr/bin/env bash
# Install Skaynex on Hyprland without Omarchy (Arch, Fedora, openSUSE, Ubuntu,
# NixOS... any distribution with Hyprland 0.55 or newer, which uses Lua config).
#
#   ./install-hyprland.sh                    install, start in Crimson
#   ./install-hyprland.sh --accent ice       start in another accent
#   ./install-hyprland.sh --no-waybar        leave your Waybar alone
#                         --no-rofi --no-mako --no-hyprlock --no-terminals --no-prompt
#
# What it touches, all in your home directory, never with sudo:
#   ~/.config/hypr/hyprland.lua      one guarded line that loads Skaynex
#   ~/.config/waybar, rofi, mako,    replaced by links to Skaynex files
#   hypr/hyprlock.conf, gtk-3.0/4.0,
#   starship.toml, fastfetch
#   kitty, foot, ghostty, alacritty  one include line each
# Everything replaced is saved to ~/.local/share/skaynex-hypr/original first,
# and ./uninstall-hyprland.sh puts it back.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ACCENTS=(crimson ice emerald violet)
STATE_DIR="$HOME/.local/share/skaynex-hypr"
BACKUP="$STATE_DIR/original"
CURRENT="$HOME/.config/skaynex/current"
LIVE="$CURRENT/hyprland"
BUILT_THEMES="$HOME/.local/share/skaynex/themes"
BIN_PATH="$HOME/.local/bin/skaynex"
INCLUDE_MARK="skaynex/current"
MIN_HYPRLAND="0.55"

accent="crimson"
declare -A want=([waybar]=1 [rofi]=1 [mako]=1 [hyprlock]=1 [terminals]=1 [prompt]=1)

# Files Skaynex replaces with links: path -> file in the active package.
declare -A LINKED=(
  [".config/waybar/config.jsonc"]="waybar.jsonc"
  [".config/waybar/style.css"]="waybar.css"
  [".config/mako/config"]="mako"
  [".config/hypr/hyprlock.conf"]="hyprlock.conf"
  [".config/gtk-4.0/gtk.css"]="gtk.css"
  [".config/starship.toml"]="starship.toml"
  [".config/fastfetch/config.jsonc"]="fastfetch.jsonc"
)
# Which --no-<component> flag leaves each linked file alone.
declare -A COMPONENT_OF=(
  [".config/waybar/config.jsonc"]=waybar [".config/waybar/style.css"]=waybar
  [".config/mako/config"]=mako [".config/hypr/hyprlock.conf"]=hyprlock
  [".config/starship.toml"]=prompt
)
# Backed up but not linked: a Waybar "config" without extension would shadow ours.
EXTRA_BACKUP=(".config/waybar/config" ".config/rofi/config.rasi" ".config/gtk-3.0/gtk.css" ".config/gtk-3.0/settings.ini")

# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
say()  { printf '\033[1;38;2;255;46;85m::\033[0m %s\n' "$(tr_ "$@")" >&2; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$(tr_ "$@")" >&2; }
fail() { printf '\033[1;31mxx\033[0m %s\n' "$(tr_ "$@")" >&2; exit 1; }

parse_args() {
  while (($#)); do
    case $1 in
      --accent) accent=${2:-}; shift ;;
      --no-waybar) want[waybar]=0 ;;
      --no-rofi) want[rofi]=0 ;;
      --no-mako) want[mako]=0 ;;
      --no-hyprlock) want[hyprlock]=0 ;;
      --no-terminals) want[terminals]=0 ;;
      --no-prompt) want[prompt]=0 ;;
      -h | --help) sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
      *) fail "unknown option: $1 (see --help)" ;;
    esac
    shift
  done
  local known
  for known in "${ACCENTS[@]}"; do [[ $accent == "$known" ]] && return; done
  fail "unknown accent '%s' (choose: %s)" "$accent" "${ACCENTS[*]}"
}

version_at_least() {
  [[ $(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1) == "$2" ]]
}

# The running Hyprland's version, else the installed one's; empty if neither.
# (hyprctl prints an error, not a version, when no Hyprland is running.)
hyprland_version() {
  local source text version
  for source in "hyprctl version" "Hyprland --version"; do
    command -v "${source%% *}" >/dev/null || continue
    text=$($source 2>/dev/null || true)
    version=$(grep -m1 -oE 'Hyprland [0-9]+\.[0-9]+(\.[0-9]+)?' <<<"$text" | grep -oE '[0-9][0-9.]*' || true)
    if [[ -n $version ]]; then
      echo "$version"
      return 0
    fi
  done
  return 0
}

preflight() {
  [[ $EUID -ne 0 ]] || fail "run this as your user, not root"
  command -v python3 >/dev/null || fail "Python 3 is needed (see: skaynex doctor)"
  [[ -f $REPO_DIR/templates/hyprland/skaynex.lua.tpl ]] || fail "run this from a Skaynex checkout"
  local version
  version=$(hyprland_version)
  if [[ -z $version ]]; then
    warn "Hyprland not found; installing anyway (it needs Hyprland %s+ to take effect)" "$MIN_HYPRLAND"
  elif ! version_at_least "$version" "$MIN_HYPRLAND"; then
    fail "Hyprland %s found; Skaynex needs %s or newer (Lua config). Update Hyprland first." "$version" "$MIN_HYPRLAND"
  fi
  [[ -f $HOME/.config/hypr/hyprland.lua ]] ||
    fail "~/.config/hypr/hyprland.lua not found: Hyprland %s+ reads its config from there" "$MIN_HYPRLAND"
  local tool
  for tool in waybar rofi mako hyprlock; do
    if [[ ${want[$tool]} == 1 ]] && ! command -v "$tool" >/dev/null; then
      warn "%s is not installed; its Skaynex config is installed for when it is (see: skaynex doctor)" "$tool"
    fi
  done
}

# --------------------------------------------------------------------------- #

backup_original() {
  [[ -d $BACKUP ]] && return 0
  say "Saving your current setup to %s" "${BACKUP/#$HOME/~}"
  mkdir -p "$BACKUP/files"
  : >"$BACKUP/present"
  local path
  for path in "${!LINKED[@]}" "${EXTRA_BACKUP[@]}"; do
    if [[ -e $HOME/$path || -L $HOME/$path ]]; then
      mkdir -p "$BACKUP/files/$(dirname "$path")"
      cp -a "$HOME/$path" "$BACKUP/files/$path"
      echo "$path" >>"$BACKUP/present"
    fi
  done
  if command -v gsettings >/dev/null; then
    gsettings get org.gnome.desktop.interface icon-theme 2>/dev/null >"$BACKUP/icon-theme" || true
    gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null >"$BACKUP/cursor-theme" || true
    gsettings get org.gnome.desktop.sound theme-name 2>/dev/null >"$BACKUP/sound-theme" || true
  fi
  return 0
}

link_file() {
  local path=$1 name=$2
  mkdir -p "$(dirname "$HOME/$path")"
  rm -rf "${HOME:?}/$path"
  ln -s "$LIVE/$name" "$HOME/$path"
}

# Append one line to a config file unless it is already there.
add_line() {
  local file=$1 line=$2 position=${3:-end}
  mkdir -p "$(dirname "$file")"
  touch "$file"
  grep -qF "$INCLUDE_MARK" "$file" && return 0
  if [[ $position == start ]]; then
    printf '%s\n%s' "$line" "$(cat "$file")" >"$file.skaynex" && mv "$file.skaynex" "$file"
  else
    printf '\n%s\n' "$line" >>"$file"
  fi
}

wire_hyprland() {
  add_line "$HOME/.config/hypr/hyprland.lua" \
    'pcall(dofile, os.getenv("HOME") .. "/.config/skaynex/current/hyprland/skaynex.lua") -- skaynex/current'
}

wire_files() {
  local path
  for path in "${!LINKED[@]}"; do
    local component=${COMPONENT_OF[$path]:-}
    [[ -n $component && ${want[$component]} == 0 ]] && continue
    link_file "$path" "${LINKED[$path]}"
  done
  if [[ ${want[waybar]} == 1 ]]; then
    rm -f "$HOME/.config/waybar/config"   # would shadow config.jsonc (it is in the backup)
  fi
  if [[ ${want[rofi]} == 1 ]]; then
    mkdir -p "$HOME/.config/rofi"
    printf '/* Skaynex: the theme follows ~/.config/skaynex/current */\n@theme "%s/rofi.rasi"\n' "$LIVE" \
      >"$HOME/.config/rofi/config.rasi"
  fi
  mkdir -p "$HOME/.config/gtk-3.0"
  printf '@import url("file://%s/gtk.css");\n' "$LIVE" >"$HOME/.config/gtk-3.0/gtk.css"
}

wire_terminals() {
  [[ ${want[terminals]} == 1 ]] || return 0
  local config="$HOME/.config"
  if [[ -f $config/kitty/kitty.conf ]] || command -v kitty >/dev/null; then
    add_line "$config/kitty/kitty.conf" "include $LIVE/kitty.conf"
  fi
  if [[ -f $config/foot/foot.ini ]] || command -v foot >/dev/null; then
    add_line "$config/foot/foot.ini" "include=$LIVE/foot.ini" start
  fi
  if [[ -f $config/ghostty/config ]] || command -v ghostty >/dev/null; then
    add_line "$config/ghostty/config" "config-file = ?$LIVE/ghostty.conf"
  fi
  if [[ -f $config/alacritty/alacritty.toml ]] || command -v alacritty >/dev/null; then
    if [[ -f $config/alacritty/alacritty.toml ]] && grep -qE '^\[general\]|^import|general\.import' "$config/alacritty/alacritty.toml" \
      && ! grep -qF "$INCLUDE_MARK" "$config/alacritty/alacritty.toml"; then
      warn "alacritty.toml already imports files; add \"%s/alacritty.toml\" to general.import yourself" "$LIVE"
    else
      add_line "$config/alacritty/alacritty.toml" "general.import = [\"$LIVE/alacritty.toml\"]" start
    fi
  fi
}

main() {
  parse_args "$@"
  preflight
  backup_original
  mkdir -p "$STATE_DIR"
  chmod +x "$REPO_DIR/bin/skaynex"
  mkdir -p "$(dirname "$BIN_PATH")"
  ln -sfn "$REPO_DIR/bin/skaynex" "$BIN_PATH"

  say "Building the four Skaynex accents from your settings"
  "$REPO_DIR/bin/skaynex" rebuild >/dev/null
  local key
  mkdir -p "$HOME/.local/share/icons"
  for key in "${ACCENTS[@]}"; do
    ln -sfn "$REPO_DIR/icons/Skaynex-${key^}" "$HOME/.local/share/icons/Skaynex-${key^}"
  done
  ln -sfn "$REPO_DIR/cursors/Skaynex" "$HOME/.local/share/icons/Skaynex"   # the cursor theme
  mkdir -p "$HOME/.local/share/sounds"
  ln -sfn "$REPO_DIR/sounds/Skaynex" "$HOME/.local/share/sounds/Skaynex"
  mkdir -p "$(dirname "$CURRENT")"
  ln -sfn "$BUILT_THEMES/skaynex-$accent" "$CURRENT"

  say "Wiring Hyprland, the bar, launcher, notifications, lock screen and terminals"
  wire_hyprland
  wire_files
  wire_terminals
  "$REPO_DIR/bin/skaynex" install-app-entry
  "$REPO_DIR/bin/skaynex" icons tiles >/dev/null 2>&1 ||
    warn "could not put your apps on Skaynex tiles (needs PyGObject); later: skaynex icons"
  touch "$STATE_DIR/installed"
  "$REPO_DIR/bin/skaynex" hypr-switch "skaynex-$accent"

  local row_format="    %-26s %s\n"
  printf "\n  %s\n\n" "$(tr_ "Skaynex is installed for Hyprland.")"
  printf "$row_format" 'skaynex accent ice' "$(tr_ "switch accent, or any colour: skaynex accent \"#ff8800\"")"
  printf "$row_format" 'skaynex set glass strong' "$(tr_ "glass, motion, gaps, corners (or: skaynex app)")"
  printf "$row_format" 'skaynex wallpaper new' "$(tr_ "a never-seen wallpaper")"
  printf "$row_format" 'skaynex doctor' "$(tr_ "check what is missing on this system")"
  printf "$row_format" './uninstall-hyprland.sh' "$(tr_ "put your previous setup back")"
  printf "\n"
  printf "  %s\n" "$(tr_ "Restart Waybar and mako (or log out and in) if they were not running.")"
  printf "\n"
}

main "$@"
