#!/usr/bin/env bash
# Skaynex shell theme: quick settings, the calendar, notifications and the
# power/OSD popups, in the accent with readable text on it.
#
#   shell.sh apply      write ~/.local/share/themes/Skaynex and select it
#   shell.sh restore    the shell theme you had before
#
# It imports Ubuntu's Yaru shell theme (dark or light, following night/Frost)
# and only overrides. Selectors carry an extra class so they win over Open
# Bar's own !important rules whichever loads last.
set -euo pipefail

THEMES_DIR="$HOME/.local/share/omarchy-themes"
STATE_DIR="$HOME/.config/skaynex"
OUT_DIR="$HOME/.local/share/themes/Skaynex/gnome-shell"
UT=/org/gnome/shell/extensions/user-theme/name

is_day() {
  local m; m=$(sed -n 's/^[[:space:]]*mode[[:space:]]*=[[:space:]]*\([a-z]*\).*/\1/p' "$STATE_DIR/config" 2>/dev/null | tail -1)
  case ${SKAYNEX_MODE:-${m:-auto}} in
    night) return 1 ;; frost) return 0 ;;
    *) [[ $(dconf read /org/gnome/desktop/interface/color-scheme) != "'prefer-dark'" ]] ;;
  esac
}

rgba() {   # rgba <#hex> <alpha>
  local h=${1#\#}; printf 'rgba(%d, %d, %d, %s)' "0x${h:0:2}" "0x${h:2:2}" "0x${h:4:2}" "$2"
}

on_colour() {
  python3 -c '
import sys
h = sys.argv[1].lstrip("#")
f = lambda v: (lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4)(int(v, 16) / 255)
print("#0a0c12" if .2126 * f(h[0:2]) + .7152 * f(h[2:4]) + .0722 * f(h[4:6]) > .32 else "#ffffff")' "$1"
}

# ------------------------------------------------------------ quick styles ---
# Each style: `quick_<name> vars` sets shape numbers, `quick_<name> css` prints
# extra rules (they come after the base ones and win).
QUICK=(glass pill square card neon outline aurora ios material minimal filled compact large underline)
declare -A QUICK_DESC=(
  [glass]="glass panel, rounded tiles, the accent on what is on"
  [pill]="every tile a pill, round buttons"
  [square]="square corners, a sharp panel"
  [card]="tiles as raised cards with their own shadow"
  [neon]="dark tiles, what is on glows with an accent outline"
  [outline]="outlined tiles, nothing filled"
  [aurora]="what is on is a gradient from the accent"
  [ios]="Apple-style control centre: very round, big circles"
  [material]="tonal tiles, pill-shaped switches"
  [minimal]="no tile backgrounds, only the accent on what is on"
  [filled]="every tile tinted with the accent"
  [compact]="small tiles, tight panel"
  [large]="big tiles and big buttons"
  [underline]="what is on gets an accent line underneath"
)
quick_style_css() { "quick_$STYLE" css; }
quick_glass()      { :; }
quick_pill()      { [[ $1 == vars ]] && { TR=99; PR=30; } || true; }
quick_square()     { [[ $1 == vars ]] && { TR=4; PR=6; IR=4; GAP=6; } || true; }
quick_card()     { if [[ $1 == vars ]]; then TR=14; else cat <<CSS
.quick-settings .quick-toggle { box-shadow: 0 3px 8px $SHADOW !important; border: 1px solid $LINE !important; }
CSS
fi; }
quick_neon()     { if [[ $1 == vars ]]; then TR=8; PR=12; else cat <<CSS
.quick-settings.popup-menu-content { border: 1px solid $(rgba "$P" 0.6) !important; box-shadow: 0 0 24px $(rgba "$P" 0.3) !important; }
.quick-settings .quick-toggle:checked, .quick-settings .quick-menu-toggle .quick-toggle:checked {
  background-color: $(rgba "$P" 0.12) !important; color: $P !important; border: 1px solid $P !important; box-shadow: 0 0 12px $GLOW !important; }
.quick-settings .quick-toggle:checked .quick-toggle-title, .quick-settings .quick-toggle:checked .quick-toggle-subtitle,
.quick-settings .quick-toggle:checked StIcon { color: $P !important; }
CSS
fi; }
quick_outline()  { if [[ $1 == vars ]]; then TR=14; else cat <<CSS
.quick-settings .quick-toggle, .quick-settings .icon-button { background-color: transparent !important; border: 1px solid $LINE !important; }
.quick-settings .quick-toggle:checked { background-color: transparent !important; color: $P !important; border: 2px solid $P !important; box-shadow: none !important; }
.quick-settings .quick-toggle:checked .quick-toggle-title, .quick-settings .quick-toggle:checked StIcon { color: $P !important; }
CSS
fi; }
quick_aurora()   { if [[ $1 == vars ]]; then TR=18; PR=28; else cat <<CSS
.quick-settings .quick-toggle:checked, .quick-settings .quick-menu-toggle .quick-toggle:checked {
  background-gradient-start: $P; background-gradient-end: $(rgba "$P" 0.55); background-gradient-direction: horizontal; }
.quick-settings.popup-menu-content { background-gradient-start: $PANEL; background-gradient-end: $(rgba "$P" 0.18); background-gradient-direction: vertical; }
CSS
fi; }
quick_ios()      { if [[ $1 == vars ]]; then PR=34; TR=24; TH=60; IR=99; GAP=12; PAD=18; else cat <<CSS
.quick-settings .icon-button { padding: 14px !important; min-width: 44px; min-height: 44px; }
.quick-settings .quick-toggle:checked { box-shadow: none !important; }
CSS
fi; }
quick_material() { if [[ $1 == vars ]]; then TR=99; PR=28; TH=56; else cat <<CSS
.quick-settings .quick-toggle { background-color: $(rgba "$P" 0.10) !important; }
.quick-settings .quick-toggle:checked { box-shadow: none !important; }
CSS
fi; }
quick_minimal()  { if [[ $1 == vars ]]; then TR=12; else cat <<CSS
.quick-settings .quick-toggle, .quick-settings .icon-button { background-color: transparent !important; }
.quick-settings .quick-toggle:hover { background-color: $TILE !important; }
.quick-settings .quick-toggle:checked { background-color: transparent !important; color: $P !important; box-shadow: none !important; }
.quick-settings .quick-toggle:checked .quick-toggle-title, .quick-settings .quick-toggle:checked StIcon { color: $P !important; }
CSS
fi; }
quick_filled()    { if [[ $1 == vars ]]; then TR=16; else cat <<CSS
.quick-settings .quick-toggle, .quick-settings .icon-button { background-color: $(rgba "$P" 0.16) !important; }
.quick-settings.popup-menu-content { background-color: $(rgba "$P" 0.08) !important; }
CSS
fi; }
quick_compact()  { [[ $1 == vars ]] && { TR=10; TH=40; PAD=10; GAP=6; PR=18; } || true; }
quick_large()    { if [[ $1 == vars ]]; then TR=20; TH=66; PAD=20; GAP=14; PR=32; else cat <<CSS
.quick-settings .quick-toggle .quick-toggle-title { font-size: 1.1em; }
.quick-settings .icon-button { padding: 16px !important; }
CSS
fi; }
quick_underline()    { if [[ $1 == vars ]]; then TR=10; else cat <<CSS
.quick-settings .quick-toggle:checked, .quick-settings .quick-menu-toggle .quick-toggle:checked {
  background-color: $TILE_H !important; color: $FG !important; box-shadow: inset 0 -3px 0 $P !important; }
.quick-settings .quick-toggle:checked .quick-toggle-title, .quick-settings .quick-toggle:checked StIcon { color: $FG !important; }
CSS
fi; }

apply() {
  local env="$THEMES_DIR/current/theme.env" base=/usr/share/gnome-shell/theme/Yaru-dark/gnome-shell.css day=0
  if is_day && [[ -f $THEMES_DIR/current/frost/theme.env ]]; then
    env="$THEMES_DIR/current/frost/theme.env"; base=/usr/share/gnome-shell/theme/Yaru/gnome-shell.css; day=1
  fi
  [[ -f $base ]] || base=/usr/share/gnome-shell/theme/Yaru/gnome-shell.css
  # shellcheck disable=SC1090
  source "$env"
  local P=$TERMINAL_CURSOR BG=$TERMINAL_BACKGROUND FG=$TERMINAL_FOREGROUND ON
  ON=$(on_colour "$P")
  local PANEL TILE TILE_H LINE SHADOW
  if ((day)); then
    PANEL=$(rgba "#ffffff" 0.94); TILE=$(rgba "#151922" 0.06); TILE_H=$(rgba "#151922" 0.11)
    LINE=$(rgba "#151922" 0.08); SHADOW="rgba(20, 30, 50, 0.18)"
  else
    PANEL=$(rgba "$BG" 0.94); TILE=$(rgba "#ffffff" 0.06); TILE_H=$(rgba "#ffffff" 0.11)
    LINE=$(rgba "#ffffff" 0.08); SHADOW="rgba(0, 0, 0, 0.5)"
  fi
  local GLOW; GLOW=$(rgba "$P" 0.35)
  local STYLE; STYLE=$(cat "$STATE_DIR/quick" 2>/dev/null || echo glass)
  [[ " ${QUICK[*]} " == *" $STYLE "* ]] || STYLE=glass
  PR=26 PAD=16 GAP=10 TR=16 TH=52 IR=99
  "quick_$STYLE" vars

  mkdir -p "$OUT_DIR"
  cat >"$OUT_DIR/gnome-shell.css" <<CSS
/* Skaynex shell ($( ((day)) && echo frost || echo night )). Written by gnome/shell.sh; do not edit. */
@import url("file://$base");

/* ---------- quick settings: a glass panel of rounded tiles ---------- */
.quick-settings.popup-menu-content, .panel-menu.quick-settings .popup-menu-content {
  background-color: $PANEL !important; border-radius: ${PR}px !important; padding: ${PAD}px !important;
  border: 1px solid $LINE !important; box-shadow: 0 12px 36px $SHADOW !important; }
.quick-settings-grid { spacing-rows: ${GAP}px; spacing-columns: ${GAP}px; }
.quick-settings .quick-toggle, .quick-settings .quick-menu-toggle .quick-toggle {
  background-color: $TILE !important; color: $FG !important; border-radius: ${TR}px !important;
  min-height: ${TH}px; transition-duration: 150ms; }
.quick-settings .quick-toggle:hover { background-color: $TILE_H !important; }
.quick-settings .quick-toggle:checked, .quick-settings .quick-menu-toggle .quick-toggle:checked,
.quick-settings .quick-toggle:checked:hover {
  background-color: $P !important; color: $ON !important; box-shadow: 0 4px 14px $GLOW; }
.quick-settings .quick-toggle:checked .quick-toggle-title,
.quick-settings .quick-toggle:checked .quick-toggle-subtitle,
.quick-settings .quick-toggle:checked StIcon { color: $ON !important; }
.quick-settings .quick-menu-toggle .quick-toggle-arrow {
  background-color: $TILE_H !important; color: $FG !important; border-radius: 0 ${TR}px ${TR}px 0 !important; }
.quick-settings .quick-menu-toggle .quick-toggle-arrow:checked {
  background-color: $(rgba "$P" 0.85) !important; color: $ON !important; }
.quick-settings .quick-menu-toggle .quick-toggle:checked { border-radius: ${TR}px 0 0 ${TR}px !important; }
.quick-settings .icon-button, .quick-settings-system-item .icon-button {
  background-color: $TILE !important; color: $FG !important; border-radius: ${IR}px !important; padding: 12px !important; }
.quick-settings .icon-button:hover { background-color: $TILE_H !important; }
.quick-settings .slider, .quick-settings .slider:hover {
  -barlevel-height: 6px; -barlevel-active-background-color: $P !important;
  -barlevel-background-color: $TILE_H !important; -slider-handle-radius: 9px;
  -slider-handle-border-color: $P !important; }
.quick-settings .quick-toggle-menu { background-color: $TILE !important; border-radius: ${PR}px !important; }
$(quick_style_css)

/* ---------- calendar and notifications ---------- */
.datemenu-popover .popup-menu-content, #calendarArea { border-radius: 26px !important; }
.datemenu-popover .calendar-day.calendar-today, .datemenu-popover .calendar-today {
  background-color: $P !important; color: $ON !important; border-radius: 99px !important; }
.datemenu-popover .calendar-day:hover { background-color: $TILE_H !important; }
.datemenu-popover .message, .datemenu-popover .events-button, .datemenu-popover .world-clocks-button, .datemenu-popover .weather-button {
  background-color: $TILE !important; border-radius: 16px !important; }
.notification-banner, .notification-banner .message { border-radius: 18px !important; }

/* ---------- popups, switches, focus ---------- */
.popup-menu .popup-menu-item:checked, .popup-menu .popup-menu-item:selected:checked { background-color: $(rgba "$P" 0.25) !important; }
.popup-menu .toggle-switch:checked { background-color: $P !important; }
.osd-window { border-radius: 99px !important; }
.osd-window .level-bar { background-color: $P !important; }
CSS
  # Open Bar and Blur my Shell style the same tiles with !important and their
  # sheets load after ours, so equal weight loses: make every quick settings
  # rule heavier (.quick-settings -> .quick-settings.popup-menu-content,
  # .quick-toggle -> .quick-toggle.button) so the chosen style always shows.
  sed -i -E 's/\.quick-settings([ .])/.quick-settings.popup-menu-content\1/g; s/\.quick-toggle([:, .{])/.quick-toggle.button\1/g; s/\.popup-menu-content\.popup-menu-content/.popup-menu-content/g' "$OUT_DIR/gnome-shell.css"

  local cur; cur=$(dconf read "$UT" | tr -d "'")
  if [[ $cur != Skaynex ]]; then
    mkdir -p "$STATE_DIR"; [[ -f $STATE_DIR/shell-theme-before ]] || echo "$cur" >"$STATE_DIR/shell-theme-before"
    dconf write "$UT" "'Skaynex'"
  else
    # Same name: the shell reloads the theme only when the name changes.
    dconf write "$UT" "''"; sleep 0.3; dconf write "$UT" "'Skaynex'"
  fi
}

case ${1:-apply} in
  apply | reapply) apply ;;
  list) cur=$(cat "$STATE_DIR/quick" 2>/dev/null || echo glass)
        for q in "${QUICK[@]}"; do printf '  %s %-9s %s\n' "$([[ $q == "$cur" ]] && echo '●' || echo ' ')" "$q" "${QUICK_DESC[$q]}"; done ;;
  next) cur=$(cat "$STATE_DIR/quick" 2>/dev/null || echo glass); i=0
        for n in "${!QUICK[@]}"; do [[ ${QUICK[$n]} == "$cur" ]] && i=$n; done
        q=${QUICK[$(( (i + 1) % ${#QUICK[@]} ))]}; mkdir -p "$STATE_DIR"; echo "$q" >"$STATE_DIR/quick"; apply; echo "Quick settings: $q" ;;
  glass|pill|square|card|neon|outline|aurora|ios|material|minimal|filled|compact|large|underline)
    mkdir -p "$STATE_DIR"; echo "$1" >"$STATE_DIR/quick"; apply; echo "Quick settings: $1" ;;
  restore)
    before=$(cat "$STATE_DIR/shell-theme-before" 2>/dev/null || echo "")
    dconf write "$UT" "'$before'"; rm -f "$STATE_DIR/shell-theme-before"; echo "Shell theme: ${before:-default}" ;;
  *) sed -n '2,11p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
