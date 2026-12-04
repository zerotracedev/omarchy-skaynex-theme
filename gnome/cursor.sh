#!/usr/bin/env bash
# Skaynex cursors: skaynex cursor <style> [size]   ·   skaynex cursor list
#
# The plain set is the theme "Skaynex"; every other style is "Skaynex-<Style>-Cursors",
# a name no icon theme uses, so a cursor never takes the place of the icons.
set -euo pipefail
REPO_DIR=$(cd "$(dirname "$0")/.." && pwd)
state="$HOME/.config/skaynex/cursor"
if [[ ${1:-} == reapply ]]; then [[ -f $state ]] || exit 0; set -- "$(cat "$state")"; fi
case ${1:-list} in
  list)
    for d in "$REPO_DIR"/cursors/Skaynex*; do
      n=$(basename "$d"); s=${n#Skaynex}; s=${s#-}; s=${s%-Cursors}; s=${s:-glass}
      printf '  %-8s %s\n' "${s,,}" "$(sed -n 's/^Comment=Skaynex cursors: //p' "$d/index.theme")"
    done
    printf '  sizes: 24 (default), 32, 48, 64\n' ;;
  *)
    s=${1,,}; [[ $s == glass || $s == skaynex ]] && name=Skaynex || name="Skaynex-${s^}-Cursors"
    [[ -d $REPO_DIR/cursors/$name ]] || { echo "unknown cursor '$1' (skaynex cursor list)" >&2; exit 1; }
    # Mutter and Xwayland apps look in ~/.icons; GTK in ~/.local/share/icons.
    mkdir -p "$HOME/.icons/default"
    ln -sfn "$REPO_DIR/cursors/$name" "$HOME/.local/share/icons/$name"
    ln -sfn "$REPO_DIR/cursors/$name" "$HOME/.icons/$name"
    printf '[Icon Theme]\nInherits=%s\n' "$name" >"$HOME/.icons/default/index.theme"
    dconf write /org/gnome/desktop/interface/cursor-theme "'Adwaita'"   # force a reload; dconf: see wallpapers.sh
    dconf write /org/gnome/desktop/interface/cursor-theme "'$name'"
    mkdir -p "${state%/*}"; printf '%s\n' "$s" >"$state"
    [[ -n ${2:-} ]] && dconf write /org/gnome/desktop/interface/cursor-size "$2"
    echo "Cursor: $name ($(v=$(dconf read /org/gnome/desktop/interface/cursor-size); echo "${v:-24}") px). Reopen apps that were already open." ;;
esac
