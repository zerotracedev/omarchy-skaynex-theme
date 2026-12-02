#!/bin/bash
# Install Skaynex on Omarchy.
#
#   ./install.sh                 install, then switch to Skaynex Crimson
#   ./install.sh --accent ice    install, then switch to another accent
#   ./install.sh --bar           also apply the Skaynex bar (your bar is backed up)
#   ./install.sh --no-switch     install without changing the current theme
#
# What it does, all inside your home directory and without sudo:
#   - builds each accent's theme files from your settings
#     (~/.config/skaynex/config) into ~/.local/share/skaynex/themes and links
#     them as ~/.config/omarchy/themes/skaynex-<accent> (a linked theme is your
#     own, so Omarchy honours its glass hyprland.lua and terminal configs; a
#     theme cloned by `omarchy theme install` may not)
#   - links the Skaynex icon themes into ~/.local/share/icons
#   - links the theme-set hook that swaps in the Skaynex prompt and icons
#   - links the `skaynex` command into ~/.local/bin
# Anything already at those paths is moved to ~/.local/share/skaynex/backup.
# ./uninstall.sh undoes all of it.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ACCENTS=(crimson ice emerald violet)
THEMES_DIR="$HOME/.config/omarchy/themes"
HOOK_PATH="$HOME/.config/omarchy/hooks/theme-set.d/skaynex.sh"
ICONS_DIR="$HOME/.local/share/icons"
BIN_PATH="$HOME/.local/bin/skaynex"
STATE_DIR="$HOME/.local/share/skaynex"
BACKUP_DIR="$STATE_DIR/backup/$(date +%Y%m%d-%H%M%S)"
CURRENT_THEME_NAME="$HOME/.local/state/omarchy/current/theme.name"

accent="crimson"
apply_bar=false
switch_theme=true

# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
say() { printf '\033[1;38;2;255;46;85m::\033[0m %s\n' "$(tr_ "$@")"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$(tr_ "$@")" >&2; }
fail() { printf '\033[1;31mxx\033[0m %s\n' "$(tr_ "$@")" >&2; exit 1; }

parse_args() {
  while (($#)); do
    case $1 in
      --accent) accent=${2:-}; shift ;;
      --bar) apply_bar=true ;;
      --no-switch) switch_theme=false ;;
      -h | --help) sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
      *) fail "unknown option: $1 (see --help)" ;;
    esac
    shift
  done
  local known
  for known in "${ACCENTS[@]}"; do
    [[ $accent == "$known" ]] && return
  done
  fail "unknown accent '%s' (choose: %s)" "$accent" "${ACCENTS[*]}"
}

preflight() {
  [[ $EUID -ne 0 ]] || fail "run this as your user, not root"
  command -v omarchy >/dev/null || fail "Omarchy not found. Skaynex is an Omarchy theme: https://omarchy.org"
  [[ -f $REPO_DIR/variants/crimson/colors.toml ]] || fail "run this from a Skaynex checkout"
}

# Move whatever is at a path aside, unless it already points at the target.
make_room() {
  local path=$1 target=$2
  if [[ -L $path && $(readlink "$path") == "$target" ]]; then
    return 0
  fi
  if [[ -e $path || -L $path ]]; then
    mkdir -p "$BACKUP_DIR"
    mv "$path" "$BACKUP_DIR/"
    warn "moved existing %s to %s" "${path/#$HOME/~}" "${BACKUP_DIR/#$HOME/~}"
  fi
}

link() {
  local target=$1 path=$2
  make_room "$path" "$target"
  mkdir -p "$(dirname "$path")"
  ln -sfn "$target" "$path"
}

remember_previous_theme() {
  local previous
  previous=$(cat "$CURRENT_THEME_NAME" 2>/dev/null || true)
  mkdir -p "$STATE_DIR"
  if [[ -n $previous && $previous != skaynex-* && ! -f $STATE_DIR/previous-theme ]]; then
    echo "$previous" >"$STATE_DIR/previous-theme"
  fi
}

install_links() {
  local name
  chmod +x "$REPO_DIR/hooks/theme-set.sh" "$REPO_DIR/bin/skaynex"
  if command -v python3 >/dev/null; then
    "$REPO_DIR/bin/skaynex" rebuild >/dev/null
    for name in "${ACCENTS[@]}"; do
      link "$STATE_DIR/themes/skaynex-$name/omarchy" "$THEMES_DIR/skaynex-$name"
    done
    say "Built the four Skaynex themes from your settings and linked them into %s" "${THEMES_DIR/#$HOME/~}"
  else
    # Without Python the themes use the default settings shipped in the checkout.
    for name in "${ACCENTS[@]}"; do
      link "$REPO_DIR/variants/$name" "$THEMES_DIR/skaynex-$name"
    done
    warn "Python 3 not found: installed with default settings (skaynex set needs Python)"
  fi

  for name in "${ACCENTS[@]}"; do
    link "$REPO_DIR/icons/Skaynex-${name^}" "$ICONS_DIR/Skaynex-${name^}"
  done
  link "$REPO_DIR/cursors/Skaynex" "$ICONS_DIR/Skaynex"
  link "$REPO_DIR/sounds/Skaynex" "$HOME/.local/share/sounds/Skaynex"
  say "Linked the Skaynex icon and cursor themes into %s" "${ICONS_DIR/#$HOME/~}"

  link "$REPO_DIR/hooks/theme-set.sh" "$HOOK_PATH"
  link "$REPO_DIR/bin/skaynex" "$BIN_PATH"
  chmod +x "$REPO_DIR/hooks/theme-set.sh" "$REPO_DIR/bin/skaynex"
  "$REPO_DIR/bin/skaynex" install-app-entry
  "$REPO_DIR/bin/skaynex" icons tiles >/dev/null 2>&1 ||
    warn "could not put your apps on Skaynex tiles (needs PyGObject); later: skaynex icons"
  say "Installed the skaynex command, Skaynex Settings and the prompt hook"
}

main() {
  parse_args "$@"
  preflight
  remember_previous_theme
  install_links

  if [[ $switch_theme == true ]]; then
    say "Switching to Skaynex %s" "${accent^}"
    omarchy theme set "skaynex-$accent"
  fi
  if [[ $apply_bar == true ]]; then
    "$BIN_PATH" bar
  fi

  local row_format="    %-26s %s\n"
  printf "\n  %s\n\n" "$(tr_ "Skaynex is installed.")"
  printf "$row_format" 'skaynex accent ice' "$(tr_ "switch accent (crimson, ice, emerald, violet)")"
  printf "$row_format" 'skaynex accent next' "$(tr_ "cycle accents")"
  printf "$row_format" 'skaynex bar' "$(tr_ "glass bar and Skaynex clock")"
  printf "$row_format" 'Super+Ctrl+Space' "$(tr_ "next wallpaper (Omarchy)")"
  printf "$row_format" './uninstall.sh' "$(tr_ "remove Skaynex and go back to your previous theme")"
  printf "\n"
  if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    warn "~/.local/bin is not on your PATH; open a new terminal or add it to use 'skaynex'."
  fi
}

main "$@"
