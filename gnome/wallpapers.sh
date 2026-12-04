#!/usr/bin/env bash
# skaynex bg list | next | prev | <number> | gallery
#
# Each number is a pair: a night wallpaper and its Frost (day) twin. GNOME
# shows the night one when it is dark and the day one when it is light, so
# the desktop is right in both. (skaynex wallpaper new … renders more.)
set -euo pipefail
theme="$HOME/.local/share/omarchy-themes/current"
mapfile -t night < <(find -L "$theme/backgrounds" -maxdepth 1 -name '*.jpg' | sort)
mapfile -t day < <(find -L "$theme/frost/backgrounds" -maxdepth 1 -name '*.jpg' 2>/dev/null | sort)
((${#night[@]})) || { echo "no wallpapers in $theme/backgrounds" >&2; exit 1; }
n=${#night[@]}

# dconf, not gsettings: gsettings run from a snap (VS Code's terminal) reads the
# snap's old schemas and rejects picture-uri-dark.
cur=$(dconf read /org/gnome/desktop/background/picture-uri-dark | tr -d "'"); cur=${cur#file://}
idx=-1
for i in "${!night[@]}"; do [[ $(readlink -f "${night[$i]}") == "$(readlink -f "$cur" 2>/dev/null)" ]] && idx=$i; done

day_for() {   # the day twin at the same place in its list, or the night one
  if ((${#day[@]})); then echo "${day[$(( $1 % ${#day[@]} ))]}"; else echo "${night[$1]}"; fi
}

set_bg() {
  local dark="file://${night[$1]}" light; light="file://$(day_for "$1")"
  dconf write /org/gnome/desktop/background/picture-uri "'$light'"
  dconf write /org/gnome/desktop/background/picture-uri-dark "'$dark'"
  dconf write /org/gnome/desktop/screensaver/picture-uri "'$light'"
  dconf write /org/gnome/desktop/screensaver/picture-uri-dark "'$dark'" 2>/dev/null || true
  mkdir -p "${state%/*}"; echo $(( $1 + 1 )) >"$state"
  [[ -n ${quiet:-} ]] && return 0
  echo "Wallpaper $(( $1 + 1 ))/$n: night $(basename "${night[$1]}") · day $(basename "$(day_for "$1")")"
}

state="$HOME/.config/skaynex/bg"
if [[ ${1:-} == reapply ]]; then   # switch.sh resets the wallpaper; keep the chosen pair
  [[ -f $state ]] || exit 0; set -- "$(cat "$state")"; quiet=1
fi
case ${1:-list} in
  gallery)   # render the twelve gallery scenes for the current accent
    real=$(readlink -f "$theme"); accent=${real##*/skaynex-}
    echo "Rendering 24 wallpaper pairs for $accent (a minute or two)…"
    python3 "$(dirname "$(readlink -f "$0")")/../tools/skaynex_gallery.py" "$accent" "$real" | tail -1
    exec "$0" list ;;
  list)
    for i in "${!night[@]}"; do
      printf '  %s %2d  %-32s %s\n' "$([[ $i == "$idx" ]] && echo '●' || echo ' ')" $((i + 1)) \
        "$(basename "${night[$i]}")" "$(basename "$(day_for "$i")")"
    done ;;
  next) set_bg $(( (idx + 1) % n )) ;;
  prev) set_bg $(( (idx - 1 + n) % n )) ;;
  *[!0-9]* | 0) echo "usage: skaynex bg list | next | prev | <1-$n>" >&2; exit 1 ;;
  *) (( $1 <= n )) || { echo "there are $n wallpapers" >&2; exit 1; }; set_bg $(( $1 - 1 )) ;;
esac
