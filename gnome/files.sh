#!/usr/bin/env bash
# Skaynex windows: Files (Nautilus) and every GTK 4 / libadwaita app.
#
#   skaynex files <style|list|next>
#
# Styles use libadwaita's own named colours (@accent_bg_color, @window_bg_color
# …), which Skaynex already sets for night and for Frost, so each style is right
# in both lights without being written twice. Written to
# ~/.local/share/omarchy-themes/files.css and imported by ~/.config/gtk-4.0/gtk.css.
# Apps read it when they start: close Files and open it again.
set -euo pipefail

THEMES_DIR="$HOME/.local/share/omarchy-themes"
STATE_DIR="$HOME/.config/skaynex"
OUT="$THEMES_DIR/files.css"
GTK4="$HOME/.config/gtk-4.0/gtk.css"
WM=/org/gnome/desktop/wm/preferences/button-layout

say()  { printf '\033[1;38;2;255;46;85m::\033[0m %s\n' "$*" >&2; }
fail() { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }

STYLES=(mac glass card island neon minimal compact roomy)
declare -A DESC=(
  [mac]="Apple style: traffic lights on the left, grey sidebar selection, soft tiles"
  [glass]="glass: accent-tinted sidebar, lit edge on the chosen place"
  [card]="content as a floating card beside the sidebar"
  [island]="sidebar as a floating island, rounded everywhere"
  [neon]="accent outlines and glow on what is chosen"
  [minimal]="flat and quiet, no borders, thin selection"
  [compact]="small rows and icons, more on screen"
  [roomy]="big rows, big tiles, lots of room"
)
# Window buttons for each style: Apple puts them left, the rest right.
declare -A LAYOUT=(
  [mac]="close,minimize,maximize:appmenu"
)

# Shared by every style: the base polish.
base_css() { cat <<'CSS'
/* rounded, calmer tiles and rows in every style */
.nautilus-window gridview > child { border-radius: 12px; transition: background-color 150ms ease-out; }
.nautilus-window .navigation-sidebar > row { transition: background-color 150ms ease-out, box-shadow 150ms ease-out; }
.nautilus-window .path-bar-box, .nautilus-window .path-bar { border-radius: 10px; }
CSS
}

style_mac() { cat <<'CSS'
/* traffic lights */
windowcontrols > button { min-width: 14px; min-height: 14px; padding: 0; margin: 0 4px; border-radius: 99px; box-shadow: inset 0 0 0 1px alpha(black, 0.12); }
windowcontrols > button > image { opacity: 0; -gtk-icon-size: 9px; color: alpha(black, 0.55); transition: opacity 120ms; }
windowcontrols:hover > button > image { opacity: 1; }
windowcontrols > button.close { background-color: #ff5f57; }
windowcontrols > button.minimize { background-color: #febc2e; }
windowcontrols > button.maximize { background-color: #28c840; }
windowcontrols > button:backdrop { background-color: alpha(@window_fg_color, 0.18); }
/* Finder sidebar: tinted, grey selection, accent icons */
.nautilus-window .sidebar-pane, .nautilus-window placessidebar, .nautilus-window .navigation-sidebar { background-color: alpha(@sidebar_bg_color, 0.9); }
.nautilus-window .navigation-sidebar > row { border-radius: 6px; margin: 1px 8px; min-height: 28px; }
.nautilus-window .navigation-sidebar > row image { color: @accent_color; }
.nautilus-window .navigation-sidebar > row:selected { background-color: alpha(@window_fg_color, 0.1); color: @window_fg_color; box-shadow: none; }
.nautilus-window .navigation-sidebar > row:hover:not(:selected) { background-color: alpha(@window_fg_color, 0.05); }
/* tiles: the icon gets a soft grey card, the name a pill in the accent */
.nautilus-window gridview > child { padding: 6px; }
.nautilus-window gridview > child:hover { background-color: alpha(@window_fg_color, 0.05); }
.nautilus-window gridview > child:selected { background-color: alpha(@window_fg_color, 0.1); }
.nautilus-window gridview > child:selected label { background-color: @accent_bg_color; color: @accent_fg_color; border-radius: 5px; padding: 0 5px; }
.nautilus-window headerbar { box-shadow: inset 0 -1px alpha(@window_fg_color, 0.06); }
CSS
}

style_glass() { cat <<'CSS'
.nautilus-window .sidebar-pane, .nautilus-window .navigation-sidebar { background-image: linear-gradient(180deg, alpha(@accent_bg_color, 0.10), transparent 60%); }
.nautilus-window .navigation-sidebar > row { border-radius: 10px; margin: 2px 8px; }
.nautilus-window .navigation-sidebar > row:selected { background-color: alpha(@accent_bg_color, 0.18); box-shadow: inset 3px 0 @accent_bg_color; }
.nautilus-window gridview > child:selected { background-color: alpha(@accent_bg_color, 0.22); box-shadow: inset 0 0 0 1px alpha(@accent_bg_color, 0.5); }
.nautilus-window gridview > child:hover:not(:selected) { background-color: alpha(@window_fg_color, 0.05); }
CSS
}

style_card() { cat <<'CSS'
.nautilus-window .content-pane, .nautilus-window .nautilus-grid-view, .nautilus-window .nautilus-list-view { background-color: @view_bg_color; border-radius: 16px; margin: 0 8px 8px 0; box-shadow: 0 2px 10px alpha(black, 0.18), inset 0 0 0 1px alpha(@window_fg_color, 0.06); }
.nautilus-window .sidebar-pane { background-color: @window_bg_color; }
.nautilus-window .navigation-sidebar > row { border-radius: 10px; margin: 2px 8px; }
.nautilus-window .navigation-sidebar > row:selected { background-color: @accent_bg_color; color: @accent_fg_color; }
.nautilus-window gridview > child:selected { background-color: alpha(@accent_bg_color, 0.25); }
CSS
}

style_island() { cat <<'CSS'
.nautilus-window .sidebar-pane { background-color: transparent; }
.nautilus-window .sidebar-pane > toolbarview, .nautilus-window placessidebar > scrolledwindow { background-color: @sidebar_bg_color; border-radius: 18px; margin: 8px; box-shadow: 0 4px 16px alpha(black, 0.2); }
.nautilus-window .navigation-sidebar { background-color: transparent; }
.nautilus-window .navigation-sidebar > row { border-radius: 99px; margin: 2px 8px; padding-left: 10px; }
.nautilus-window .navigation-sidebar > row:selected { background-color: @accent_bg_color; color: @accent_fg_color; }
.nautilus-window gridview > child { border-radius: 18px; }
.nautilus-window gridview > child:selected { background-color: alpha(@accent_bg_color, 0.22); }
CSS
}

style_neon() { cat <<'CSS'
.nautilus-window .navigation-sidebar > row { border-radius: 6px; margin: 2px 8px; }
.nautilus-window .navigation-sidebar > row:selected { background-color: transparent; color: @accent_color; box-shadow: inset 0 0 0 1px @accent_bg_color, 0 0 10px alpha(@accent_bg_color, 0.45); }
.nautilus-window gridview > child:selected { background-color: alpha(@accent_bg_color, 0.08); box-shadow: inset 0 0 0 1px @accent_bg_color, 0 0 12px alpha(@accent_bg_color, 0.5); }
.nautilus-window gridview > child:hover:not(:selected) { box-shadow: inset 0 0 0 1px alpha(@accent_bg_color, 0.35); }
.nautilus-window headerbar { box-shadow: inset 0 -1px alpha(@accent_bg_color, 0.5); }
CSS
}

style_minimal() { cat <<'CSS'
.nautilus-window .sidebar-pane, .nautilus-window .navigation-sidebar { background-color: @window_bg_color; }
.nautilus-window .navigation-sidebar > row { border-radius: 4px; margin: 0 8px; }
.nautilus-window .navigation-sidebar > row:selected { background-color: transparent; color: @accent_color; font-weight: bold; }
.nautilus-window gridview > child:selected { background-color: alpha(@window_fg_color, 0.06); }
.nautilus-window gridview > child:selected label { color: @accent_color; }
.nautilus-window headerbar { box-shadow: none; }
CSS
}

style_compact() { cat <<'CSS'
.nautilus-window .navigation-sidebar > row { min-height: 26px; padding: 0 6px; margin: 0 6px; border-radius: 6px; font-size: 0.92em; }
.nautilus-window .navigation-sidebar > row:selected { background-color: alpha(@accent_bg_color, 0.25); }
.nautilus-window gridview > child { padding: 2px; border-radius: 8px; font-size: 0.9em; }
.nautilus-window gridview > child:selected { background-color: alpha(@accent_bg_color, 0.25); }
.nautilus-window headerbar { min-height: 40px; }
CSS
}

style_roomy() { cat <<'CSS'
.nautilus-window .navigation-sidebar > row { min-height: 42px; margin: 3px 10px; border-radius: 12px; font-size: 1.05em; }
.nautilus-window .navigation-sidebar > row:selected { background-color: @accent_bg_color; color: @accent_fg_color; }
.nautilus-window gridview { padding: 12px; }
.nautilus-window gridview > child { padding: 12px; margin: 4px; border-radius: 18px; }
.nautilus-window gridview > child:selected { background-color: alpha(@accent_bg_color, 0.22); }
.nautilus-window headerbar { min-height: 54px; }
CSS
}

# ~/.config/gtk-4.0/gtk.css was a link to the theme's CSS; make it a file that
# imports the theme and the style, so both apply.
ensure_import() {
  local theme="$THEMES_DIR/current/gnome-gtk.css"
  if [[ -L $GTK4 || ! -f $GTK4 ]] || ! grep -q 'files.css' "$GTK4"; then
    rm -f "$GTK4"; mkdir -p "${GTK4%/*}"
    printf '@import url("file://%s");\n@import url("file://%s");\n' "$theme" "$OUT" >"$GTK4"
  fi
}

apply() {
  local s=$1
  [[ " ${STYLES[*]} " == *" $s "* ]] || fail "unknown style '$s' (skaynex files list)"
  ensure_import
  { echo "/* Skaynex windows: $s. Written by gnome/files.sh; do not edit. */"; base_css; "style_$s"; } >"$OUT"
  # Window buttons: Apple style on the left; the rest as GNOME had them.
  local cur; cur=$(dconf read "$WM" | tr -d "'")
  if [[ -n ${LAYOUT[$s]:-} ]]; then
    [[ -f $STATE_DIR/button-layout ]] || { mkdir -p "$STATE_DIR"; echo "${cur:-appmenu:minimize,maximize,close}" >"$STATE_DIR/button-layout"; }
    dconf write "$WM" "'${LAYOUT[$s]}'"
  elif [[ -f $STATE_DIR/button-layout ]]; then
    dconf write "$WM" "'$(cat "$STATE_DIR/button-layout")'"; rm -f "$STATE_DIR/button-layout"
  fi
  mkdir -p "$STATE_DIR"; echo "$s" >"$STATE_DIR/files"
}

cur=$(cat "$STATE_DIR/files" 2>/dev/null || echo "")
case ${1:-list} in
  list) for s in "${STYLES[@]}"; do printf '  %s %-8s %s\n' "$([[ $s == "$cur" ]] && echo '●' || echo ' ')" "$s" "${DESC[$s]}"; done ;;
  next) i=0; for n in "${!STYLES[@]}"; do [[ ${STYLES[$n]} == "$cur" ]] && i=$n; done
        s=${STYLES[$(( (i + 1) % ${#STYLES[@]} ))]}; apply "$s"; say "Files: $s. Close Files and open it again." ;;
  reapply) [[ -n $cur ]] && { ensure_import; apply "$cur"; } || true ;;
  *) apply "$1"; say "Files: $1. Close Files and open it again." ;;
esac
