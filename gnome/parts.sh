#!/usr/bin/env bash
# Skaynex parts: the top bar, the dock and the right-click menu, each chosen on
# its own and mixed freely. Sourced by looks.sh; not run directly.
#
#   bar_<name>    writes Open Bar keys            (skaynex bar <name>)
#   dock_<name>   writes Dash to Dock + Open Bar  (skaynex dock <name>)
#   menu_<name>   prints GTK 3 CSS                (skaynex menu <name>)
#
# Colours come from the accent, for night and for Frost (day):
#   CSS   @P primary  @S soft  @B base  @T text  @H text on the accent
#         @X text on a tint  @K deepest surface  @R raised  @L line
#   dconf $N_*/$F_* night/day RGB (BG RAISED ACC SOFT), written with pw.
# Every part starts from a reset, so no part inherits another's leftovers.

w() { dconf write "$BAR/$1" "$2"; }
d() { dconf write "$DOCK/$1" "$2"; }
# A colour for both lights: pw <key> <night> <day>. Open Bar swaps dark-/light-
# copies itself when GNOME turns light or dark; the bare key is the one in use.
pw() {
  dconf write "$BAR/dark-$1" "$2"; dconf write "$BAR/light-$1" "$3"
  if [[ ${DAY:-0} == 1 ]]; then dconf write "$BAR/$1" "$3"; else dconf write "$BAR/$1" "$2"; fi
}
iscolor() { pw iscolor "$1" "${2:-$1}"; }
BLACK="['0.0', '0.0', '0.0']"
WHITE="['1.0', '1.0', '1.0']"

# ===================================================================== BAR ===
BARS=(glass glass-thick thin tall sharp neon neon-islands pill outline-islands aurora aurora-vertical
      islands three-islands retro strip line ghost candy bottom bottom-strip)
declare -A BAR_DESC=(
  [glass]="floating frosted glass pane"
  [glass-thick]="glass with a thick lit rim"
  [thin]="slim 24px floating line"
  [tall]="tall 42px floating bar, roomy buttons"
  [sharp]="floating with square corners"
  [neon]="floating black with a glowing rim"
  [neon-islands]="black islands with glowing rims"
  [pill]="round pill islands"
  [outline-islands]="outlined islands, nothing filled"
  [aurora]="three gradient islands, glowing"
  [aurora-vertical]="floating, gradient top to bottom"
  [islands]="three solid card islands"
  [three-islands]="three islands, square-ish, flat"
  [retro]="full width, square, hairline under"
  [strip]="full width solid strip in the accent gradient"
  [line]="transparent, only an accent line beneath"
  [ghost]="invisible: text straight on the wallpaper"
  [candy]="candy: every island its own colour"
  [bottom]="floating at the bottom of the screen"
  [bottom-strip]="full width strip at the bottom"
)

bar_reset() {
  w bartype "'Floating'"; w position "'Top'"; w height 32.0; w margin 8.0
  w bradius 14.0; w bwidth 1.0; w balpha 0.35; w bgalpha 0.55; w neon false
  w shadow true; w gradient false; w gradient-direction "'horizontal'"; w heffect false
  w set-bottom-margin false; w candybar false; w isalpha 0.95; w hpad 1; w vpad 4
  w width-top true; w width-bottom true; w width-left true; w width-right true
  w radius-topleft true; w radius-topright true; w radius-bottomleft true; w radius-bottomright true
  w qtoggle-radius 12.0; w notif-radius 14.0
  iscolor "$N_RAISED" "$F_RAISED"
  pw bgcolor "$N_BG" "$F_BG"; pw bcolor "$N_SOFT" "$F_SOFT"; pw bgcolor2 "$N_SOFT" "$F_SOFT"
}

bar_glass()         { :; }
bar_glass-thick()   { w bwidth 3.0; w balpha 0.7; w bradius 16.0; w height 34.0; }
bar_thin()        { w height 24.0; w margin 6.0; w bradius 10.0; w vpad 2; }
bar_tall()        { w height 42.0; w margin 10.0; w bradius 20.0; w hpad 6; w vpad 6; }
bar_sharp()      { w bradius 0.0; w bwidth 1.0; w balpha 0.6; w qtoggle-radius 2.0; }
bar_neon()        { w bgalpha 0.92; w bwidth 1.5; w balpha 1.0; w neon true; w bradius 8.0
                    pw bgcolor "$BLACK" "$WHITE"; pw bcolor "$N_ACC" "$F_ACC"; }
bar_neon-islands()    { w bartype "'Islands'"; w bgalpha 0.0; w isalpha 0.92; w bwidth 1.5; w balpha 1.0
                    w neon true; w bradius 4.0; w hpad 4; iscolor "$BLACK" "$WHITE"; pw bcolor "$N_ACC" "$F_ACC"; }
bar_pill()         { w bartype "'Islands'"; w bgalpha 0.0; w isalpha 0.85; w bradius 30.0; w height 34.0
                    w bwidth 0.0; w hpad 6; w qtoggle-radius 99.0; }
bar_outline-islands() { w bartype "'Islands'"; w bgalpha 0.0; w isalpha 0.0; w bwidth 1.5; w balpha 0.9
                    w bradius 14.0; w shadow false; pw bcolor "$N_SOFT" "$F_SOFT"; }
bar_aurora()      { w bartype "'Trilands'"; w bgalpha 0.0; w isalpha 0.9; w height 34.0; w margin 10.0
                    w gradient true; w bgalpha2 0.85; w neon true; w bradius 18.0; w bwidth 1.5; w balpha 0.9
                    w hpad 6; iscolor "$N_BG" "$F_BG"; pw bgcolor2 "$N_ACC" "$F_ACC"; pw bcolor "$N_SOFT" "$F_SOFT"; }
bar_aurora-vertical(){ w gradient true; w gradient-direction "'vertical'"; w bgalpha 0.85; w bgalpha2 0.7
                    w bradius 18.0; w height 36.0; w bwidth 1.0; w balpha 0.45
                    pw bgcolor2 "$N_ACC" "$F_ACC"; }
bar_islands()         { w bartype "'Trilands'"; w bgalpha 0.0; w isalpha 0.88; w bradius 12.0; w bwidth 0.0; }
bar_three-islands()      { w bartype "'Trilands'"; w bgalpha 0.0; w isalpha 0.95; w bradius 4.0; w bwidth 1.0
                    w shadow false; w balpha 0.25; }
bar_retro()       { w bartype "'Mainland'"; w bradius 0.0; w height 28.0; w margin 0.0; w bwidth 1.0
                    w width-top false; w width-left false; w width-right false; w balpha 0.9
                    w bgalpha 0.97; w shadow false; w qtoggle-radius 0.0
                    pw bcolor "$N_ACC" "$F_ACC"; }
bar_strip()       { w bartype "'Mainland'"; w bradius 0.0; w margin 0.0; w bwidth 0.0; w height 30.0
                    w gradient true; w bgalpha 0.95; w bgalpha2 0.95; w shadow false
                    pw bgcolor2 "$N_ACC" "$F_ACC"; }
bar_line()       { w bartype "'Mainland'"; w bradius 0.0; w margin 0.0; w bgalpha 0.0; w bwidth 2.0; w balpha 1.0
                    w width-top false; w width-left false; w width-right false; w shadow false
                    pw bcolor "$N_ACC" "$F_ACC"; }
bar_ghost()     { w bartype "'Mainland'"; w bradius 0.0; w margin 0.0; w bwidth 0.0; w bgalpha 0.0; w shadow false; }
bar_candy()       { w bartype "'Islands'"; w bgalpha 0.0; w candybar true; w candyalpha 0.85; w bradius 12.0
                    w bwidth 0.0; w hpad 4; }
bar_bottom()       { w position "'Bottom'"; w height 38.0; w bradius 20.0; w margin 10.0
                    w set-bottom-margin true; w bottom-margin 10.0; }
bar_bottom-strip() { w position "'Bottom'"; w bartype "'Mainland'"; w bradius 0.0; w margin 0.0; w height 34.0
                    w width-bottom false; w width-left false; w width-right false; w balpha 0.6; w bgalpha 0.9; }

# ==================================================================== DOCK ===
DOCKS=(glass pill square neon outline ghost mini giant fixed strip left left-strip right right-strip top
       line segment metro box shadow)
declare -A DOCK_DESC=(
  [glass]="glass at the bottom, dots"
  [pill]="round pill, round dots"
  [square]="square corners, squares"
  [neon]="black with a glowing rim, dashes"
  [outline]="outline only, see-through"
  [ghost]="faint and borderless"
  [mini]="small 32px icons"
  [giant]="large 56px icons"
  [fixed]="always visible, windows make room"
  [strip]="full width strip at the bottom"
  [left]="floating on the left"
  [left-strip]="full height bar on the left edge"
  [right]="floating on the right"
  [right-strip]="full height bar on the right edge"
  [top]="at the top, under the bar"
  [line]="glass, a line under running apps"
  [segment]="glass, one segment per window"
  [metro]="flat, a bar of light under the icon"
  [box]="solid card, no transparency"
  [shadow]="no glass, only a deep shadow"
)

dock_reset() {
  d dock-position "'BOTTOM'"; d extend-height false; d dock-fixed false
  d autohide true; d intellihide true; d dash-max-icon-size 44
  d custom-theme-shrink true; d running-indicator-style "'DOTS'"
  d animation-time 0.2; d show-delay 0.25; d hide-delay 0.2
  w dashdock-style "'Bar'"; w dbradius 22.0; w dborder true; w dshadow true; w disize 44.0
}
dsize() { d dash-max-icon-size "$1"; w disize "$1.0"; }
dcustom() {   # dcustom <alpha> [night colour] [day colour]
  w dashdock-style "'Custom'"; w dbgalpha "$1"
  pw dbgcolor "${2:-$N_BG}" "${3:-${2:-$F_BG}}"
}

dock_glass()        { :; }
dock_pill()        { w dbradius 99.0; dsize 42; }
dock_square()       { w dbradius 2.0; d running-indicator-style "'SQUARES'"; }
dock_neon()       { w dbradius 8.0; dcustom 0.92 "$BLACK" "$WHITE"; d running-indicator-style "'DASHES'"; }
dock_outline()    { dcustom 0.0; w dshadow false; }
dock_ghost()    { dcustom 0.2; w dborder false; w dshadow false; dsize 40; }
dock_mini()       { dsize 32; w dbradius 14.0; }
dock_giant()        { dsize 56; w dbradius 28.0; }
dock_fixed()      { d dock-fixed true; d autohide false; d intellihide false; }
dock_strip()      { d extend-height true; w dbradius 0.0; d dock-fixed true; d autohide false; d intellihide false; }
dock_left()        { d dock-position "'LEFT'"; d dock-fixed true; dsize 40; }
dock_left-strip()  { d dock-position "'LEFT'"; d dock-fixed true; d extend-height true; w dbradius 0.0; dsize 36; d running-indicator-style "'SQUARES'"; }
dock_right()        { d dock-position "'RIGHT'"; d dock-fixed true; dsize 40; }
dock_right-strip()  { d dock-position "'RIGHT'"; d dock-fixed true; d extend-height true; w dbradius 0.0; dsize 36; }
dock_top()        { d dock-position "'TOP'"; dsize 36; w dbradius 16.0; }
dock_line()      { d running-indicator-style "'DASHES'"; }
dock_segment()    { d running-indicator-style "'SEGMENTED'"; w dbradius 16.0; }
dock_metro()      { d running-indicator-style "'METRO'"; w dbradius 6.0; dcustom 0.9; }
dock_box()       { dcustom 1.0 "$N_RAISED" "$F_RAISED"; w dbradius 16.0; w dborder false; }
dock_shadow()      { dcustom 0.0; w dborder false; w dshadow true; d running-indicator-style "'CILIORA'"; }

# ==================================================================== MENU ===
MENUS=(glass neon pill aurora retro card ghost roomy compact paper underline filled outline
       bubble sharp double glow frosted muted terminal)
declare -A MENU_DESC=(
  [glass]="glass, a lit edge on the chosen row"
  [neon]="black, glowing rim and glowing text"
  [pill]="light, pill-shaped rows"
  [aurora]="gradient pane and gradient rows that slide"
  [retro]="square, monospace, inverted row"
  [card]="every row its own card"
  [ghost]="borderless, the row only changes colour"
  [roomy]="big and roomy rows"
  [compact]="small and tight, more on screen"
  [paper]="light paper, square corners"
  [underline]="an accent underline on the chosen row"
  [filled]="the chosen row filled with the accent"
  [outline]="the chosen row outlined"
  [bubble]="very round, soft bubble"
  [sharp]="dark, square, accent edge on the left"
  [double]="double rim, inner and outer"
  [glow]="the chosen row glows"
  [frosted]="pale frosted pane, dark text"
  [muted]="muted, quiet, minimal"
  [terminal]="green-screen terminal in the accent"
)

menu_glass() { cat <<'CSS'
menu, .menu, .context-menu { background-color: alpha(@B, 0.93); border: 1px solid alpha(@T, 0.09); border-top-color: alpha(@T, 0.2); border-radius: 14px; padding: 6px; }
menu menuitem { padding: 7px 14px; margin: 1px 0; border-radius: 9px; }
menu menuitem:hover { background-color: alpha(@P, 0.18); box-shadow: inset 3px 0 @P; color: @X; }
CSS
}
menu_neon() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @K; border: 1px solid @P; border-radius: 4px; padding: 4px; box-shadow: 0 0 18px alpha(@P, 0.45), inset 0 0 12px alpha(@P, 0.12); }
menu menuitem { padding: 6px 14px; border-radius: 2px; transition: all 150ms ease-out; }
menu menuitem:hover { background-color: transparent; color: @X; text-shadow: 0 0 6px @P, 0 0 14px @P; box-shadow: inset 2px 0 @P; }
menu separator { background-color: alpha(@P, 0.35); }
CSS
}
menu_pill() { cat <<'CSS'
menu, .menu, .context-menu { background-color: #f3f5fa; color: #1a1d26; border: none; border-radius: 20px; padding: 8px; }
menu menuitem { color: #1a1d26; padding: 8px 16px; margin: 1px 0; border-radius: 99px; transition: background-color 120ms ease-out; }
menu menuitem:hover { background-color: @P; color: @H; }
menu menuitem:disabled { color: alpha(#1a1d26, 0.35); }
menu separator { background-color: alpha(#1a1d26, 0.1); }
menu menuitem accelerator, menu menuitem arrow { color: alpha(#1a1d26, 0.45); }
CSS
}
menu_aurora() { cat <<'CSS'
menu, .menu, .context-menu { background-image: linear-gradient(160deg, alpha(@P, 0.18), alpha(@B, 0.96) 45%); background-color: @B; border: 1px solid alpha(@S, 0.45); border-radius: 18px; padding: 7px; }
menu menuitem { padding: 8px 14px; border-radius: 10px; transition: all 180ms ease-out; }
menu menuitem:hover { background-image: linear-gradient(90deg, alpha(@P, 0.45), alpha(@S, 0.18) 70%, transparent); color: @X; padding-left: 18px; }
CSS
}
menu_retro() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @B; border: 1px solid @P; border-radius: 0; padding: 2px; font-family: "JetBrainsMono Nerd Font", monospace; }
menu menuitem { padding: 5px 16px; border-radius: 0; }
menu menuitem:hover { background-color: @P; color: @H; }
menu menuitem:hover accelerator, menu menuitem:hover arrow { color: @H; }
menu separator { margin: 3px 0; background-color: alpha(@P, 0.4); }
CSS
}
menu_card() { cat <<'CSS'
menu, .menu, .context-menu { background-color: shade(@B, 1.35); border: 1px solid alpha(@T, 0.06); border-radius: 12px; padding: 8px; }
menu menuitem { padding: 8px 12px; margin: 2px 0; border-radius: 8px; background-color: alpha(@T, 0.03); }
menu menuitem:hover { background-color: alpha(@P, 0.22); color: @X; }
menu separator { margin: 6px 4px; background-color: transparent; }
CSS
}
menu_ghost() { cat <<'CSS'
menu, .menu, .context-menu { background-color: alpha(@B, 0.9); border: none; border-radius: 10px; padding: 4px; }
menu menuitem { padding: 7px 14px; border-radius: 6px; color: alpha(@T, 0.8); }
menu menuitem:hover { background-color: alpha(@T, 0.07); color: @S; }
menu separator { background-color: transparent; margin: 3px; }
CSS
}
menu_roomy() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @B; border: 1px solid alpha(@T, 0.1); border-radius: 20px; padding: 10px; }
menu menuitem { padding: 11px 20px; margin: 2px 0; border-radius: 12px; font-size: 1.08em; }
menu menuitem:hover { background-color: @P; color: @H; }
menu separator { margin: 8px 12px; }
CSS
}
menu_compact() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @B; border: 1px solid alpha(@T, 0.12); border-radius: 8px; padding: 3px; font-size: 0.92em; }
menu menuitem { padding: 3px 10px; min-height: 14px; border-radius: 5px; }
menu menuitem:hover { background-color: alpha(@P, 0.3); color: @X; }
menu separator { margin: 2px 6px; }
CSS
}
menu_paper() { cat <<'CSS'
menu, .menu, .context-menu { background-color: #fbfaf7; color: #1d1f24; border: 1px solid #d9d6cf; border-radius: 2px; padding: 4px 0; }
menu menuitem { color: #1d1f24; padding: 7px 18px; border-radius: 0; }
menu menuitem:hover { background-color: alpha(@P, 0.14); color: #000000; box-shadow: inset 3px 0 @P; }
menu menuitem:disabled { color: #a9a6a0; }
menu separator { background-color: #e4e1da; margin: 4px 0; }
menu menuitem accelerator, menu menuitem arrow { color: #8a877f; }
CSS
}
menu_underline() { cat <<'CSS'
menu, .menu, .context-menu { background-color: alpha(@B, 0.96); border: 1px solid alpha(@T, 0.08); border-radius: 12px; padding: 6px; }
menu menuitem { padding: 7px 14px; border-radius: 0; transition: box-shadow 150ms ease-out; }
menu menuitem:hover { background-color: transparent; color: @X; box-shadow: inset 0 -2px @P; }
CSS
}
menu_filled() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @B; border: 1px solid alpha(@P, 0.3); border-radius: 12px; padding: 5px; }
menu menuitem { padding: 8px 14px; border-radius: 7px; }
menu menuitem:hover { background-color: @P; color: @H; }
menu menuitem:hover accelerator, menu menuitem:hover arrow { color: alpha(@H, 0.8); }
CSS
}
menu_outline() { cat <<'CSS'
menu, .menu, .context-menu { background-color: alpha(@B, 0.96); border: 1px solid alpha(@T, 0.1); border-radius: 12px; padding: 6px; }
menu menuitem { padding: 7px 14px; border-radius: 8px; box-shadow: inset 0 0 0 1px transparent; }
menu menuitem:hover { background-color: alpha(@P, 0.06); color: @X; box-shadow: inset 0 0 0 1px @S; }
CSS
}
menu_bubble() { cat <<'CSS'
menu, .menu, .context-menu { background-color: shade(@B, 1.5); border: none; border-radius: 26px; padding: 12px; }
menu menuitem { padding: 9px 18px; margin: 2px 0; border-radius: 20px; }
menu menuitem:hover { background-color: alpha(@S, 0.22); color: @X; }
menu separator { margin: 6px 16px; background-color: alpha(@T, 0.06); }
CSS
}
menu_sharp() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @K; border: 1px solid @L; border-left: 3px solid @P; border-radius: 0; padding: 4px 0; }
menu menuitem { padding: 7px 16px; border-radius: 0; }
menu menuitem:hover { background-color: @R; color: @S; }
menu separator { margin: 4px 0; background-color: @L; }
CSS
}
menu_double() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @B; border: 1px solid alpha(@P, 0.7); border-radius: 14px; padding: 6px; box-shadow: inset 0 0 0 3px @B, inset 0 0 0 4px alpha(@S, 0.35); }
menu menuitem { padding: 7px 14px; border-radius: 8px; }
menu menuitem:hover { background-color: alpha(@P, 0.2); color: @X; }
CSS
}
menu_glow() { cat <<'CSS'
menu, .menu, .context-menu { background-color: alpha(@B, 0.97); border: 1px solid alpha(@T, 0.08); border-radius: 14px; padding: 6px; }
menu menuitem { padding: 7px 14px; border-radius: 9px; transition: all 160ms ease-out; }
menu menuitem:hover { background-color: alpha(@P, 0.35); color: @X; box-shadow: 0 0 12px alpha(@P, 0.6), inset 0 1px alpha(@X, 0.15); }
CSS
}
menu_frosted() { cat <<'CSS'
menu, .menu, .context-menu { background-color: alpha(#e8eef8, 0.96); color: #12151d; border: 1px solid alpha(#ffffff, 0.8); border-radius: 16px; padding: 6px; }
menu menuitem { color: #12151d; padding: 7px 14px; border-radius: 10px; }
menu menuitem:hover { background-color: alpha(@P, 0.22); color: #000000; }
menu menuitem:disabled { color: alpha(#12151d, 0.35); }
menu separator { background-color: alpha(#12151d, 0.08); }
menu menuitem accelerator, menu menuitem arrow { color: alpha(#12151d, 0.45); }
CSS
}
menu_muted() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @K; border: none; border-radius: 8px; padding: 4px; }
menu menuitem { padding: 6px 12px; border-radius: 5px; color: alpha(@T, 0.6); }
menu menuitem:hover { background-color: transparent; color: @T; }
menu separator { background-color: alpha(@T, 0.05); }
CSS
}
menu_terminal() { cat <<'CSS'
menu, .menu, .context-menu { background-color: @K; border: 1px dashed alpha(@S, 0.6); border-radius: 0; padding: 4px; font-family: "JetBrainsMono Nerd Font", monospace; }
menu menuitem { padding: 4px 12px; border-radius: 0; color: @S; }
menu menuitem:hover { background-color: alpha(@S, 0.14); color: @X; text-shadow: 0 0 4px @S; }
menu separator { background-color: alpha(@S, 0.3); margin: 3px 0; }
CSS
}
