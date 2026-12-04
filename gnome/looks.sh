#!/usr/bin/env bash
# Skaynex looks: the shape of the desktop, separate from its colour.
#
#   looks.sh look <name>          a ready-made set: bar + dock + menu
#   looks.sh bar  <name>          only the top bar      (20 styles)
#   looks.sh dock <name>          only the dock         (20 styles)
#   looks.sh menu <name>          only right-click menus (20 styles)
#   looks.sh <part> list | next | current
#   looks.sh reapply              apply the saved choices again (after an
#                                 accent change, which resets bar colours)
#
# Colours always come from the current accent; parts only decide shape, depth,
# light and motion. Works inside $HOME only, no sudo.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
THEMES_DIR="$HOME/.local/share/omarchy-themes"
STATE_DIR="$HOME/.config/skaynex"
CSS_OUT="$THEMES_DIR/look.css"
BAR=/org/gnome/shell/extensions/openbar
DOCK=/org/gnome/shell/extensions/dash-to-dock
# shellcheck source=parts.sh
source "$HERE/parts.sh"

# Ready-made sets: bar dock menu.
LOOKS=(glass neon pill aurora retro islands ghost bottom)
declare -A LOOK_SET=(
  [glass]="glass glass glass"       [neon]="neon-islands neon neon"
  [pill]="pill pill pill"           [aurora]="aurora glass aurora"
  [retro]="retro left-strip retro"  [islands]="islands left card"
  [ghost]="ghost ghost ghost"       [bottom]="bottom right roomy"
)

say()  { printf '\033[1;38;2;255;46;85m::\033[0m %s\n' "$*" >&2; }
fail() { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }
have_ext() { [[ -d $HOME/.local/share/gnome-shell/extensions/$1 || -d /usr/share/gnome-shell/extensions/$1 ]]; }
saved() { cat "$STATE_DIR/$1" 2>/dev/null || echo "${2:-glass}"; }

# Night or Frost (day): the same rule switch.sh follows.
is_day() {
  local setting
  setting=$(sed -n 's/^[[:space:]]*mode[[:space:]]*=[[:space:]]*\([a-z]*\).*/\1/p' "$STATE_DIR/config" 2>/dev/null | tail -1)
  setting=${SKAYNEX_MODE:-${setting:-auto}}
  case $setting in
    night) return 1 ;; frost) return 0 ;;
    *) [[ $(dconf read /org/gnome/desktop/interface/color-scheme) != "'prefer-dark'" ]] ;;
  esac
}

env_get() { (source "$1"; eval "printf '%s' \"\${$2:-}\""); }   # env_get <theme.env> <VAR>

load_colours() {
  local night="$THEMES_DIR/current/theme.env" day="$THEMES_DIR/current/frost/theme.env" env
  [[ -f $night ]] || fail "no Skaynex theme is set; run install-gnome.sh first"
  [[ -f $day ]] || day=$night
  # Both lights for Open Bar, which keeps a dark- and a light- copy of each colour.
  N_BG=$(env_get "$night" BAR_BG);     F_BG=$(env_get "$day" BAR_BG)
  N_RAISED=$(env_get "$night" BAR_SUBMENU_BG); F_RAISED=$(env_get "$day" BAR_SUBMENU_BG)
  N_ACC=$(env_get "$night" BAR_ACCENT); F_ACC=$(env_get "$day" BAR_ACCENT)
  N_SOFT=$(env_get "$night" BAR_BORDER); F_SOFT=$(env_get "$day" BAR_BORDER)
  # GTK CSS has no light/dark switch of its own: write the light in use now
  # (switch.sh runs `looks.sh reapply` whenever GNOME turns light or dark).
  if is_day; then DAY=1; env=$day; else DAY=0; env=$night; fi
  PRIMARY=$(env_get "$env" TERMINAL_CURSOR); SOFT=$(env_get "$env" DOCK_DOTS)
  BASE=$(env_get "$env" TERMINAL_BACKGROUND); TEXT=$(env_get "$env" TERMINAL_FOREGROUND)
  if ((DAY)); then
    TINT_TEXT=$TEXT; DEEP="#ffffff"; RAISED_HEX="#e3e7ef"; LINE="#d3d8e2"
  else
    TINT_TEXT="#ffffff"; DEEP="#030305"; RAISED_HEX="#151925"; LINE="#1c2030"
  fi
  ON_ACCENT=$(on_colour "$PRIMARY")
}

# Black or white, whichever reads on <hex> (WCAG relative luminance).
on_colour() {
  python3 -c '
import sys
h = sys.argv[1].lstrip("#")
def ch(v):
    v = int(v, 16) / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
r, g, b = (ch(h[i:i + 2]) for i in (0, 2, 4))
print("#0a0c12" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.32 else "#ffffff")' "$1"
}

selection_css() { cat <<'CSS'
.view:selected, .view:selected:focus, iconview:selected, flowboxchild:selected { background-color: @P; color: @H; }
.desktop-icons-selected { background-color: alpha(@P, 0.45); border-radius: 10px; box-shadow: inset 0 0 0 1px alpha(@S, 0.8); }
.file-item { border-radius: 10px; }
.file-item-hover { background-color: alpha(@T, 0.1); }
CSS
}

reload_bar() {
  have_ext openbar@neuromorph || return 0
  if [[ $(dconf read "$BAR/trigger-reload") == true ]]; then w trigger-reload false; else w trigger-reload true; fi
}

# The bar and the dock share Open Bar keys, so both are always written, in order.
apply_shell() {
  bar_reset; "bar_$1"
  dock_reset; "dock_$2"
  # A bottom bar and a bottom dock sit on each other: the dock goes to the top.
  if [[ $1 == bottom* && $(dconf read /org/gnome/shell/extensions/dash-to-dock/dock-position) == "'BOTTOM'" ]]; then
    d dock-position "'TOP'"
  # And the other way: a top dock covers a top bar, so the bar goes down.
  elif [[ $1 != bottom* && $(dconf read /org/gnome/shell/extensions/dash-to-dock/dock-position) == "'TOP'" ]]; then
    w position "'Bottom'"
  fi
  reload_bar
}

apply_menu() {
  local css
  css=$("menu_$1")$'\n'$(selection_css)
  css=${css//@P/$PRIMARY}; css=${css//@S/$SOFT}; css=${css//@B/$BASE}; css=${css//@T/$TEXT}
  css=${css//@H/$ON_ACCENT}; css=${css//@X/$TINT_TEXT}; css=${css//@K/$DEEP}
  css=${css//@R/$RAISED_HEX}; css=${css//@L/$LINE}
  local light=night; [[ $DAY == 1 ]] && light=frost
  printf '/* Skaynex menu: %s (%s). Written by gnome/looks.sh; do not edit. */\n%s\n' "$1" "$light" "$css" >"$CSS_OUT"
  if gnome-extensions list --enabled 2>/dev/null | grep -qx 'ding@rastersoft.com'; then
    gnome-extensions disable ding@rastersoft.com && gnome-extensions enable ding@rastersoft.com
  fi
}

check() {   # check <array-name> <value>
  local -n list=$1
  [[ " ${list[*]} " == *" $2 "* ]] || fail "unknown style '$2' (choose: ${list[*]})"
}

save() { mkdir -p "$STATE_DIR"; printf '%s\n' "$2" >"$STATE_DIR/$1"; }

set_part() {   # set_part bar|dock|menu <name>
  local part=$1 name=$2
  check "${part^^}S" "$name"
  load_colours
  save "$part" "$name"
  rm -f "$STATE_DIR/look"   # a mix of parts is no longer a ready-made look
  case $part in
    bar | dock) apply_shell "$(saved bar)" "$(saved dock)" ;;
    menu) apply_menu "$name" ;;
  esac
}

list_part() {
  local -n names=${1^^}S desc=${1^^}_DESC
  local cur n; cur=$(saved "$1")
  for n in "${names[@]}"; do
    printf '  %s %-13s %s\n' "$([[ $n == "$cur" ]] && echo '●' || echo ' ')" "$n" "${desc[$n]}"
  done
}

next_in() {   # next_in <array-name> <current>
  local -n arr=$1; local i
  for i in "${!arr[@]}"; do [[ ${arr[$i]} == "$2" ]] && { echo "${arr[$(( (i + 1) % ${#arr[@]} ))]}"; return; }; done
  echo "${arr[0]}"
}

apply_look() {
  check LOOKS "$1"
  local bar dock menu; read -r bar dock menu <<<"${LOOK_SET[$1]}"
  save look "$1"; save bar "$bar"; save dock "$dock"; save menu "$menu"
  load_colours; apply_shell "$bar" "$dock"; apply_menu "$menu"
  say "Look: $1 (bar $bar · dock $dock · menu $menu)"
}

part=${1:-}; arg=${2:-list}
case $part in
  bar | dock | menu)
    case $arg in
      list) list_part "$part" ;;
      current) saved "$part" ;;
      next) n=$(next_in "${part^^}S" "$(saved "$part")"); set_part "$part" "$n"; say "${part^}: $n" ;;
      *) set_part "$part" "$arg"; say "${part^}: $arg" ;;
    esac ;;
  look)
    case $arg in
      list) for l in "${LOOKS[@]}"; do read -r b k m <<<"${LOOK_SET[$l]}"; printf '  %-8s bar %-16s dock %-11s menu %s\n' "$l" "$b" "$k" "$m"; done ;;
      current) saved look ;;
      next) apply_look "$(next_in LOOKS "$(saved look)")" ;;
      *) apply_look "$arg" ;;
    esac ;;
  reapply)
    [[ -f $STATE_DIR/bar || -f $STATE_DIR/look ]] || exit 0
    if [[ ! -f $STATE_DIR/bar ]]; then apply_look "$(saved look)"; exit; fi
    load_colours; apply_shell "$(saved bar)" "$(saved dock)"; apply_menu "$(saved menu)" ;;
  glass | neon | pill | aurora | retro | islands | ghost | bottom) apply_look "$part" ;;   # short form
  list) exec "$0" look list ;;
  *) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
