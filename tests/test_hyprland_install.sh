#!/bin/bash
# End-to-end test of install-hyprland.sh, the skaynex command on plain Hyprland
# and uninstall-hyprland.sh, in a throwaway HOME. hyprctl, makoctl, swww, pkill,
# pgrep and gsettings are stubs that only record what they are asked, and the
# session bus is cut, so nothing reaches a real desktop.
#
#   bash tests/test_hyprland_install.sh

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SANDBOX=$(mktemp -d)
trap 'rm -rf "$SANDBOX"' EXIT
export HOME="$SANDBOX/home"
export PATH="$SANDBOX/bin:$HOME/.local/bin:/usr/bin:/bin"
unset DBUS_SESSION_BUS_ADDRESS XDG_RUNTIME_DIR DISPLAY WAYLAND_DISPLAY HYPRLAND_INSTANCE_SIGNATURE
mkdir -p "$HOME" "$SANDBOX/bin"

stub() {
  local name=$1 body=${2:-}
  printf '#!/bin/bash\necho "%s $*" >>"$HOME/calls.log"\n%s\n' "$name" "$body" >"$SANDBOX/bin/$name"
  chmod +x "$SANDBOX/bin/$name"
}
stub hyprctl 'if [[ $1 == version ]]; then echo "Hyprland ${FAKE_HYPRLAND_VERSION:-0.56.1} built from branch main"; fi'
stub makoctl
stub swww 'exit 0'
stub pkill
stub pgrep 'exit 1'
stub gsettings 'if [[ $1 == get ]]; then echo "'"'"'Adwaita'"'"'"; fi'
for tool in waybar rofi mako hyprlock kitty foot; do stub "$tool"; done

failures=0
check() {
  local description=$1; shift
  if "$@"; then printf '  ok    %s\n' "$description"; else printf '  FAIL  %s\n' "$description"; failures=$((failures + 1)); fi
}
checkout_fingerprint() { find "$REPO_DIR/variants" "$REPO_DIR/hyprland" -type f -exec md5sum {} + | sort | md5sum; }
CHECKOUT_BEFORE=$(checkout_fingerprint)

# The user's setup before Skaynex.
mkdir -p "$HOME/.config/hypr" "$HOME/.config/kitty" "$HOME/.config/foot" "$HOME/.config/waybar"
printf 'hl.config({ general = { gaps_in = 2 } })\n' >"$HOME/.config/hypr/hyprland.lua"
printf 'font_size 12\n' >"$HOME/.config/kitty/kitty.conf"
printf '[main]\nfont=monospace:size=10\n' >"$HOME/.config/foot/foot.ini"
printf '{ "layer": "top" }\n' >"$HOME/.config/waybar/config"
printf '# my prompt\n' >"$HOME/.config/starship.toml"

echo "old Hyprland is refused"
check "0.54 refused" bash -c "! FAKE_HYPRLAND_VERSION=0.54.2 bash \"$REPO_DIR/install-hyprland.sh\" >/dev/null 2>&1"
check "nothing changed after refusal" bash -c "! grep -q skaynex \"$HOME/.config/hypr/hyprland.lua\""

echo "install"
bash "$REPO_DIR/install-hyprland.sh" >/dev/null 2>"$HOME/install.log" || { cat "$HOME/install.log"; exit 1; }
LIVE="$HOME/.config/skaynex/current/hyprland"
check "hyprland.lua loads Skaynex once, guarded" test "$(grep -c 'pcall(dofile' "$HOME/.config/hypr/hyprland.lua")" -eq 1
check "user's own hyprland.lua kept" grep -q "gaps_in = 2" "$HOME/.config/hypr/hyprland.lua"
check "Skaynex Lua reachable" test -f "$LIVE/skaynex.lua"
check "crimson active" bash -c "readlink \"$HOME/.config/skaynex/current\" | grep -q skaynex-crimson"
check "waybar linked" test "$(readlink "$HOME/.config/waybar/style.css")" = "$LIVE/waybar.css"
check "shadowing waybar config moved aside" test ! -e "$HOME/.config/waybar/config"
check "rofi theme follows current" grep -q "$LIVE/rofi.rasi" "$HOME/.config/rofi/config.rasi"
check "kitty includes Skaynex" grep -q "include $LIVE/kitty.conf" "$HOME/.config/kitty/kitty.conf"
check "foot include first" bash -c "head -1 \"$HOME/.config/foot/foot.ini\" | grep -q 'include='"
check "prompt is Skaynex" test "$(readlink "$HOME/.config/starship.toml")" = "$LIVE/starship.toml"
check "hyprland reloaded" grep -q "hyprctl reload" "$HOME/calls.log"
check "wallpaper set with swww" grep -q "swww img .*01-skaynex-horizon.jpg" "$HOME/calls.log"
check "icons Skaynex-Crimson with apps" grep -q "icon-theme Skaynex-Crimson-Apps" "$HOME/calls.log"
check "cursor set" grep -q "hyprctl setcursor Skaynex 24" "$HOME/calls.log"
check "sound theme set" grep -q "theme-name Skaynex" "$HOME/calls.log"
check "cursor theme linked" test -f "$HOME/.local/share/icons/Skaynex/cursors/default"
check "fastfetch logo through current" grep -q "$LIVE/logo.txt" "$LIVE/fastfetch.jsonc"

echo "accents and settings"
skaynex accent violet >/dev/null
check "violet active" bash -c "readlink \"$HOME/.config/skaynex/current\" | grep -q skaynex-violet"
check "status says Violet" bash -c "skaynex | grep -q Violet"
skaynex set glass strong >/dev/null 2>&1
check "glass strong in skaynex.lua" grep -q "size = 10," "$LIVE/skaynex.lua"
check "glass strong in waybar" grep -q "0.40);" "$LIVE/waybar.css"
SKAYNEX_SIZE=320x180 skaynex accent "#14b8a6" >/dev/null 2>&1
check "custom active" bash -c "readlink \"$HOME/.config/skaynex/current\" | grep -q skaynex/custom"
check "custom colour in waybar" grep -q "#15c1ae" "$LIVE/waybar.css"
SKAYNEX_SIZE=320x180 skaynex wallpaper new aurora >/dev/null 2>&1
check "new wallpaper outside the checkout" bash -c "ls \"$HOME/.local/share/skaynex/wallpapers/skaynex-custom\"/02-skaynex-aurora-*.jpg >/dev/null"

SKAYNEX_SIZE=320x180 skaynex accent amber >/dev/null 2>&1
check "named light: status says Amber" bash -c "skaynex | grep -q 'Skaynex Amber'"
check "named light saved" grep -q "^accent = amber" "$HOME/.config/skaynex/config"
check "named light icons asked for" grep -q "icon-theme Skaynex-Amber-Apps" "$HOME/calls.log"

echo "time of day"
stub systemctl
SKAYNEX_HOUR=7 skaynex auto tick >/dev/null 2>&1
check "07:00 is Ice" bash -c "readlink \"$HOME/.config/skaynex/current\" | grep -q skaynex-ice"
reloads=$(grep -c "hyprctl reload" "$HOME/calls.log")
SKAYNEX_HOUR=8 skaynex auto tick >/dev/null 2>&1
check "a second tick in the same span does nothing" test "$(grep -c "hyprctl reload" "$HOME/calls.log")" -eq "$reloads"
SKAYNEX_HOUR=22 skaynex auto on >/dev/null 2>&1
check "auto on installs the timer" test -f "$HOME/.config/systemd/user/skaynex-auto.timer"
check "auto on enables it" grep -q "systemctl --user enable --now skaynex-auto.timer" "$HOME/calls.log"
check "22:00 is Violet" bash -c "readlink \"$HOME/.config/skaynex/current\" | grep -q skaynex-violet"
skaynex auto off >/dev/null 2>&1
check "auto off removes the timer" test ! -e "$HOME/.config/systemd/user/skaynex-auto.timer"

echo "reinstall"
bash "$REPO_DIR/install-hyprland.sh" --accent ice >/dev/null 2>&1
check "still one Skaynex line" test "$(grep -c 'skaynex/current' "$HOME/.config/hypr/hyprland.lua")" -eq 1
check "kitty still one include" test "$(grep -c 'skaynex/current' "$HOME/.config/kitty/kitty.conf")" -eq 1

echo "uninstall"
bash "$REPO_DIR/uninstall-hyprland.sh" >/dev/null 2>&1
check "hyprland.lua clean" bash -c "! grep -q skaynex \"$HOME/.config/hypr/hyprland.lua\""
check "own hyprland.lua intact" grep -q "gaps_in = 2" "$HOME/.config/hypr/hyprland.lua"
check "kitty clean" bash -c "! grep -q skaynex \"$HOME/.config/kitty/kitty.conf\""
check "foot clean" bash -c "! grep -q skaynex \"$HOME/.config/foot/foot.ini\" && grep -q '^\\[main\\]' \"$HOME/.config/foot/foot.ini\""
check "waybar config back" grep -q '"layer"' "$HOME/.config/waybar/config"
check "waybar style link gone" test ! -e "$HOME/.config/waybar/style.css"
check "own prompt back" grep -q "my prompt" "$HOME/.config/starship.toml"
check "icon theme restored" grep -q "icon-theme Adwaita" "$HOME/calls.log"
check "current link gone" test ! -e "$HOME/.config/skaynex/current"
check "cursor link gone" test ! -e "$HOME/.local/share/icons/Skaynex"
check "checkout untouched" test "$(checkout_fingerprint)" = "$CHECKOUT_BEFORE"

echo
if ((failures)); then echo "$failures check(s) failed"; exit 1; fi
echo "all checks passed"
