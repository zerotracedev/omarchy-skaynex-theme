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

cat >"$SANDBOX/run.sh" <<'RUN'
set -uo pipefail
REPO_DIR=$1
failures=0
check() {
  local description=$1; shift
  if "$@"; then printf '  ok    %s\n' "$description"; else printf '  FAIL  %s\n' "$description"; failures=$((failures + 1)); fi
}
dconf write /org/gnome/desktop/interface/icon-theme "'Old-Icons'"

echo "install"
"$REPO_DIR/install-gnome.sh" >/dev/null 2>"$HOME/install.log" || { cat "$HOME/install.log"; exit 1; }
check "Skaynex Settings in the launcher" grep -q "Exec=.*skaynex app" "$HOME/.local/share/applications/skaynex-settings.desktop"
check "crimson active" test "$(basename "$(readlink "$HOME/.local/share/omarchy-themes/current")")" = skaynex-crimson
check "icon theme Skaynex-Crimson with apps" test "$(dconf read /org/gnome/desktop/interface/icon-theme)" = "'Skaynex-Crimson-Apps'"
check "apps on Skaynex tiles" bash -c "ls \"$HOME/.local/share/icons/Skaynex-Crimson-Apps/256x256/apps\"/*.png >/dev/null"
check "dock is glass" test "$(dconf read /org/gnome/shell/extensions/dash-to-dock/background-color)" = "'#0a0c12'"
check "dock running dots lit" test "$(dconf read /org/gnome/shell/extensions/dash-to-dock/custom-theme-running-dots-color)" = "'#ff7a93'"
check "dock blurred" test "$(dconf read /org/gnome/shell/extensions/blur-my-shell/dash-to-dock/blur)" = "true"
check "icons linked" test -f "$HOME/.local/share/icons/Skaynex-Violet/index.theme"
check "cursor theme Skaynex" test "$(dconf read /org/gnome/desktop/interface/cursor-theme)" = "'Skaynex'"
check "sound theme Skaynex" test "$(dconf read /org/gnome/desktop/sound/theme-name)" = "'Skaynex'"
check "sounds linked" test -f "$HOME/.local/share/sounds/Skaynex/stereo/desktop-login.wav"
check "gtk css points at current" test "$(readlink "$HOME/.config/gtk-4.0/gtk.css")" = "$HOME/.local/share/omarchy-themes/current/gnome-gtk.css"
check "four terminal profiles" test "$(dconf read /org/gnome/terminal/legacy/profiles:/list | grep -o "'" | wc -l)" -ge 8
check "glass bar" test "$(dconf read /org/gnome/shell/extensions/openbar/bartype)" = "'Floating'"
check "fastfetch logo path filled" grep -q "$HOME/.local/share/omarchy-themes/skaynex-crimson/logo.txt" "$HOME/.local/share/omarchy-themes/skaynex-crimson/fastfetch.jsonc"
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
