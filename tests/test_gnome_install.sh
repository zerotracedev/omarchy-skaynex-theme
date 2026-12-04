#!/bin/bash
# End-to-end test of install-gnome.sh, the skaynex command on GNOME and
# uninstall-gnome.sh, in a throwaway HOME with its own D-Bus session (and so
# its own dconf database): the real desktop is never touched.
#
#   bash tests/test_gnome_install.sh

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SANDBOX=$(mktemp -d)
trap 'rm -rf "$SANDBOX"' EXIT
FAKE_HOME="$SANDBOX/home"
mkdir -p "$FAKE_HOME/.config/gtk-4.0" "$FAKE_HOME/.config/dconf" \
  "$FAKE_HOME/.local/share/gnome-shell/extensions/openbar@neuromorph" \
  "$FAKE_HOME/.local/share/gnome-shell/extensions/blur-my-shell@aunetx"
echo '/* my old theme */' >"$FAKE_HOME/.config/gtk-4.0/gtk.css"
printf 'export ZSH=x\nsource ~/.p10k.zsh\n' >"$FAKE_HOME/.zshrc"
# systemctl --user would reach the real session's service manager: log instead.
mkdir -p "$FAKE_HOME/.local/bin"
printf '#!/bin/sh\necho "$*" >>"$HOME/systemctl.log"\n' >"$FAKE_HOME/.local/bin/systemctl"
chmod +x "$FAKE_HOME/.local/bin/systemctl"

cat >"$SANDBOX/run.sh" <<'RUN'
set -uo pipefail
REPO_DIR=$1
failures=0
check() {
  local description=$1; shift
  if "$@"; then printf '  ok    %s\n' "$description"; else printf '  FAIL  %s\n' "$description"; failures=$((failures + 1)); fi
}
dconf write /org/gnome/desktop/interface/icon-theme "'Old-Icons'"
dconf write /org/gnome/desktop/interface/color-scheme "'prefer-dark'"

echo "install"
"$REPO_DIR/install-gnome.sh" >/dev/null 2>"$HOME/install.log" || { cat "$HOME/install.log"; exit 1; }
check "Skaynex Settings in the launcher" grep -q "Exec=.*skaynex app" "$HOME/.local/share/applications/skaynex-settings.desktop"
check "crimson active" test "$(basename "$(readlink "$HOME/.local/share/omarchy-themes/current")")" = skaynex-crimson
check "icon theme Skaynex-Crimson with apps" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Crimson-Apps'"
check "apps on Skaynex tiles" bash -c "ls \"$HOME/.local/share/icons/Skaynex-Crimson-Apps/256x256/apps\"/*.png >/dev/null"
check "dock is glass" test "$(dconf read /org/gnome/shell/extensions/dash-to-dock/background-color)" = "'#0a0c12'"
check "dock running dots lit" test "$(dconf read /org/gnome/shell/extensions/dash-to-dock/custom-theme-running-dots-color)" = "'#ff7a93'"
check "dock blurred" test "$(dconf read /org/gnome/shell/extensions/blur-my-shell/dash-to-dock/blur)" = "true"
check "dock is the bar's glass" test "$(dconf read /org/gnome/shell/extensions/openbar/dashdock-style)" = "'Bar'"
check "dock leaves its colour to the bar" test "$(dconf read /org/gnome/shell/extensions/dash-to-dock/custom-background-color)" = false
check "trash on a Skaynex tile" test -f "$HOME/.local/share/icons/Skaynex-Crimson-Apps/256x256/apps/user-trash.png"
check "show apps on a Skaynex tile" test -f "$HOME/.local/share/icons/Skaynex-Crimson-Apps/256x256/apps/view-app-grid-ubuntu-symbolic.png"
check "icons linked" test -f "$HOME/.local/share/icons/Skaynex-Violet/index.theme"
check "cursor theme Skaynex" test "$(dconf read /org/gnome/desktop/interface/cursor-theme)" = "'Skaynex'"
check "sound theme Skaynex" test "$(dconf read /org/gnome/desktop/sound/theme-name)" = "'Skaynex'"
check "sounds linked" test -f "$HOME/.local/share/sounds/Skaynex/stereo/desktop-login.wav"
check "gtk css imports current" grep -q "current/gnome-gtk.css" "$HOME/.config/gtk-4.0/gtk.css"
check "gtk css imports the Files style" grep -q "files.css" "$HOME/.config/gtk-4.0/gtk.css"
check "four terminal profiles" test "$(dconf read /org/gnome/terminal/legacy/profiles:/list | grep -o "'" | wc -l)" -ge 8
check "glass bar" test "$(dconf read /org/gnome/shell/extensions/openbar/bartype)" = "'Floating'"
check "fastfetch logo path filled" grep -q "$HOME/.local/share/omarchy-themes/skaynex-crimson/logo.txt" "$HOME/.local/share/omarchy-themes/skaynex-crimson/fastfetch.jsonc"
check "day/night watcher enabled" grep -q "enable skaynex-mode.service" "$HOME/systemctl.log"
check "watcher unit written" grep -q "skaynex mode watch" "$HOME/.config/systemd/user/skaynex-mode.service"
check "every shell menu styled" test "$(dconf read /org/gnome/shell/extensions/openbar/apply-all-shell)" = true
check "menu hover is Skaynex's" test "$(dconf read /org/gnome/shell/extensions/openbar/autohg-menu)" = false
check "night wallpaper for dark" bash -c "dconf read /org/gnome/desktop/background/picture-uri-dark | grep -q skaynex-crimson/backgrounds/01-skaynex-horizon"
check "frost wallpaper for light" bash -c "dconf read /org/gnome/desktop/background/picture-uri | grep -q skaynex-crimson/frost/backgrounds/01-skaynex-daybreak"
check "open bar has a light set" test "$(dconf read /org/gnome/shell/extensions/openbar/light-bgcolor)" = "['0.933', '0.945', '0.965']"
check "open bar has a dark set" test "$(dconf read /org/gnome/shell/extensions/openbar/dark-bgcolor)" = "['0.039', '0.047', '0.071']"

echo "day and night"
dconf write /org/gnome/desktop/interface/color-scheme "'default'"
skaynex mode sync
check "light system: frost twin current" test "$(readlink "$HOME/.local/share/omarchy-themes/current")" = "$HOME/.local/share/omarchy-themes/skaynex-crimson/frost"
check "frost icons" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Crimson-Frost-Apps'"
check "frost app tiles" bash -c "ls \"$HOME/.local/share/icons/Skaynex-Crimson-Frost-Apps/256x256/apps\"/*.png >/dev/null"
check "frost dock" test "$(dconf read /org/gnome/shell/extensions/dash-to-dock/background-color)" = "'#eef1f6'"
check "frost gtk" test "$(dconf read /org/gnome/desktop/interface/gtk-theme)" = "'Adwaita'"
check "frost terminal is light" bash -c "dconf dump /org/gnome/terminal/legacy/profiles:/ | grep -q \"background-color='#eef1f6'\""
check "frost gtk css" grep -q "window_bg_color #eef1f6" "$HOME/.local/share/omarchy-themes/current/gnome-gtk.css"
check "auto leaves the system scheme alone" test "$(dconf read /org/gnome/desktop/interface/color-scheme)" = "'default'"
check "status still says Crimson" bash -c "skaynex | grep -q Crimson"
skaynex mode night >/dev/null
check "mode night: system dark" test "$(dconf read /org/gnome/desktop/interface/color-scheme)" = "'prefer-dark'"
check "mode night: night current" test "$(readlink "$HOME/.local/share/omarchy-themes/current")" = "$HOME/.local/share/omarchy-themes/skaynex-crimson"
skaynex mode frost >/dev/null
check "mode frost: system light" test "$(dconf read /org/gnome/desktop/interface/color-scheme)" = "'default'"
check "mode frost: one wallpaper for both" bash -c "dconf read /org/gnome/desktop/background/picture-uri-dark | grep -q frost/backgrounds"
skaynex mode auto >/dev/null
dconf write /org/gnome/desktop/interface/color-scheme "'prefer-dark'"
skaynex mode sync
check "dark again: night" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Crimson-Apps'"
check "zshrc lines added once" test "$(grep -c 'skaynex-theme' "$HOME/.zshrc")" -eq 2

echo "accents"
skaynex accent ice >/dev/null
check "accent ice" test "$(basename "$(readlink "$HOME/.local/share/omarchy-themes/current")")" = skaynex-ice
check "ice icons" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Ice-Apps'"
check "ice terminal profile default" test "$(dconf read /org/gnome/terminal/legacy/profiles:/:$(dconf read /org/gnome/terminal/legacy/profiles:/default | tr -d "'")/visible-name)" = "'Skaynex Ice'"
check "status says Ice" bash -c "skaynex | grep -q Ice"

echo "settings"
skaynex set glass strong >/dev/null 2>&1
check "bar alpha follows glass" python3 -c "import sys; sys.exit(abs(float('$(dconf read /org/gnome/shell/extensions/openbar/bgalpha)') - 0.40) > 1e-6)"
check "terminal glass follows" bash -c "dconf dump /org/gnome/terminal/legacy/profiles:/ | grep -q 'background-transparency-percent=18'"
skaynex set corners 6 >/dev/null 2>&1
check "bar corners follow" test "$(dconf read /org/gnome/shell/extensions/openbar/bradius)" = "6.0"

echo "custom colour"
SKAYNEX_SIZE=320x180 skaynex accent "#14b8a6" >/dev/null 2>&1
check "custom active" test "$(basename "$(readlink "$HOME/.local/share/omarchy-themes/current")")" = skaynex-custom
check "custom icons" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Custom-Apps'"
check "custom terminal profile" bash -c "dconf dump /org/gnome/terminal/legacy/profiles:/ | grep -q \"visible-name='Skaynex Custom'\""
SKAYNEX_SIZE=320x180 skaynex wallpaper new drift >/dev/null 2>&1
check "new wallpaper set" bash -c "dconf read /org/gnome/desktop/background/picture-uri | grep -q 'skaynex-custom/backgrounds/03-skaynex-drift-'"
check "five terminal profiles now" test "$(dconf read /org/gnome/terminal/legacy/profiles:/list | grep -o "'" | wc -l)" -eq 12

SKAYNEX_SIZE=320x180 skaynex accent ocean >/dev/null 2>&1
check "named light icons" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Ocean-Apps'"
check "named light icon theme linked" test -f "$HOME/.local/share/icons/Skaynex-Ocean/index.theme"

echo "reinstall"
"$REPO_DIR/install-gnome.sh" --accent violet >/dev/null 2>&1
check "no duplicate profiles" test "$(dconf read /org/gnome/terminal/legacy/profiles:/list | grep -o "'" | wc -l)" -eq 12
check "zshrc still has two lines" test "$(grep -c 'skaynex-theme' "$HOME/.zshrc")" -eq 2

echo "styles"
ob=/org/gnome/shell/extensions/openbar dk=/org/gnome/shell/extensions/dash-to-dock
for part in bar dock menu; do
  bad=""
  for style in $(skaynex "$part" list 2>/dev/null | awk '{print $NF == "" ? "" : ($1 == "●" ? $2 : $1)}'); do
    skaynex "$part" "$style" >/dev/null 2>&1 || bad+=" $style"
  done
  check "every $part style applies" test -z "$bad"
done
skaynex bar aurora-vertical >/dev/null 2>&1
check "bar aurora-vertical: vertical gradient" test "$(dconf read $ob/gradient-direction)" = "'vertical'"
check "bar keeps rounded corners" test "$(dconf read $ob/bradius)" = "18.0"
check "no square panel blur behind the bar" test "$(dconf read /org/gnome/shell/extensions/blur-my-shell/panel/blur)" = "false"
skaynex bar bottom >/dev/null 2>&1
check "bottom bar sends the dock up" test "$(dconf read $dk/dock-position)" = "'TOP'"
skaynex bar glass >/dev/null 2>&1; skaynex dock top >/dev/null 2>&1
check "top dock sends the bar down" test "$(dconf read $ob/position)" = "'Bottom'"
skaynex dock right >/dev/null 2>&1
check "side dock keeps its own space" test "$(dconf read $dk/dock-fixed)" = "true"
skaynex menu terminal >/dev/null 2>&1
check "menu style written" grep -q "Skaynex menu: terminal" "$HOME/.local/share/omarchy-themes/look.css"
skaynex look retro >/dev/null 2>&1
check "look sets bar, dock and menu" test "$(cat "$HOME/.config/skaynex/bar") $(cat "$HOME/.config/skaynex/dock") $(cat "$HOME/.config/skaynex/menu")" = "retro left-strip retro"
bad=""
for style in mac glass card island neon minimal compact roomy; do
  skaynex files "$style" >/dev/null 2>&1 && grep -q "Skaynex windows: $style" "$HOME/.local/share/omarchy-themes/files.css" || bad+=" $style"
done
check "every Files style applies" test -z "$bad"
check "Apple style puts the window buttons on the left" bash -c "skaynex files mac >/dev/null 2>&1; dconf read /org/gnome/desktop/wm/preferences/button-layout | grep -q '^.close,minimize,maximize:'"
skaynex files glass >/dev/null 2>&1
bad=""
for style in glass pill square card neon outline aurora ios material minimal filled compact large underline; do
  skaynex shell "$style" >/dev/null 2>&1 && grep -q "quick-settings.popup-menu-content" "$HOME/.local/share/themes/Skaynex/gnome-shell/gnome-shell.css" || bad+=" $style"
done
check "every quick settings style applies" test -z "$bad"
bad=""
for style in glass night neon aurora ice emerald violet; do
  skaynex cursor "$style" >/dev/null 2>&1 || bad+=" $style"
done
check "every cursor applies" test -z "$bad"
check "a cursor never replaces the icons" test "$(basename "$(readlink "$HOME/.local/share/icons/Skaynex-Ice")")" = Skaynex-Ice
if command -v starship >/dev/null; then
  bad=""
  for style in $(skaynex term prompt list 2>/dev/null | awk '{print ($1 == "●" ? $2 : $1)}'); do
    skaynex term prompt "$style" >/dev/null 2>&1 && starship prompt >/dev/null 2>&1 || bad+=" $style"
  done
  check "every prompt is valid Starship" test -z "$bad"
fi

echo "uninstall"
"$REPO_DIR/uninstall-gnome.sh" >/dev/null 2>&1
check "old icons back" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Old-Icons'"
check "sound theme back to default" test -z "$(dconf read /org/gnome/desktop/sound/theme-name)"
check "sounds link gone" test ! -e "$HOME/.local/share/sounds/Skaynex"
check "old gtk.css back" grep -q "my old theme" "$HOME/.config/gtk-4.0/gtk.css"
check "launcher entry removed" test ! -e "$HOME/.local/share/applications/skaynex-settings.desktop"
check "zshrc clean" bash -c "! grep -q skaynex-theme \"$HOME/.zshrc\""
check "themes removed" test ! -e "$HOME/.local/share/omarchy-themes/skaynex-ice"
check "icon links removed" test ! -e "$HOME/.local/share/icons/Skaynex-Ice"
check "frost icon links removed" test ! -e "$HOME/.local/share/icons/Skaynex-Ice-Frost"
check "watcher removed" test ! -e "$HOME/.config/systemd/user/skaynex-mode.service"
check "app tiles removed" bash -c "! ls -d \"$HOME/.local/share/icons\"/Skaynex-*-Apps 2>/dev/null"
check "launcher overrides removed" bash -c "! grep -l X-Skaynex-Icon \"$HOME/.local/share/applications\"/*.desktop 2>/dev/null"
check "custom theme removed" test ! -e "$HOME/.local/share/omarchy-themes/skaynex-custom"
check "named light icon link removed" test ! -e "$HOME/.local/share/icons/Skaynex-Ocean"
echo
if ((failures)); then echo "$failures check(s) failed"; exit 1; fi
echo "all checks passed"
RUN

env -i HOME="$FAKE_HOME" XDG_CONFIG_HOME="$FAKE_HOME/.config" XDG_CURRENT_DESKTOP=GNOME \
  PATH="$FAKE_HOME/.local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
  dbus-run-session -- bash "$SANDBOX/run.sh" "$REPO_DIR" 2>/dev/null
