#!/bin/bash
# End-to-end test of install.sh, the skaynex command, the theme-set hook and
# uninstall.sh in a throwaway HOME, with a stub `omarchy` that switches themes
# and runs theme-set hooks the way Omarchy does. Nothing outside the temporary
# directory is touched.
#
#   bash tests/test_install.sh

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SANDBOX=$(mktemp -d)
trap 'rm -rf "$SANDBOX"' EXIT

export HOME="$SANDBOX/home"
export PATH="$SANDBOX/bin:$HOME/.local/bin:/usr/bin:/bin"
# Cut every route to the real desktop session: the hook calls gsettings, which
# would otherwise change the icon theme of whoever runs this test.
unset DBUS_SESSION_BUS_ADDRESS XDG_RUNTIME_DIR DISPLAY WAYLAND_DISPLAY
mkdir -p "$HOME" "$SANDBOX/bin"

# A gsettings that only records what it was asked to do.
cat >"$SANDBOX/bin/gsettings" <<'STUB'
#!/bin/bash
echo "$*" >>"$HOME/gsettings.log"
STUB
chmod +x "$SANDBOX/bin/gsettings"

# Settings rebuild themes into ~/.local/share/skaynex, never into the checkout.
checkout_fingerprint() { find "$REPO_DIR/variants" -type f -exec md5sum {} + | sort | md5sum; }
CHECKOUT_BEFORE=$(checkout_fingerprint)

failures=0
check() {
  local description=$1
  shift
  if "$@"; then
    printf '  ok    %s\n' "$description"
  else
    printf '  FAIL  %s\n' "$description"
    failures=$((failures + 1))
  fi
}

# A stand-in for Omarchy: `omarchy theme set <name>` stages the theme as
# ~/.local/state/omarchy/current/theme, records its name and runs the hooks.
cat >"$SANDBOX/bin/omarchy" <<'STUB'
#!/bin/bash
set -euo pipefail
log="$HOME/omarchy.log"
echo "$*" >>"$log"
case "$1 $2" in
  "theme set")
    name=$3
    source="$HOME/.config/omarchy/themes/$name"
    [[ -d $source ]] || { echo "Theme '$name' does not exist"; exit 1; }
    current="$HOME/.local/state/omarchy/current"
    mkdir -p "$current"
    rm -rf "$current/theme"
    cp -rL "$source" "$current/theme"
    echo "$name" >"$current/theme.name"
    for hook in "$HOME/.config/omarchy/hooks/theme-set.d"/*; do
      if [[ -f $hook ]]; then
        bash "$hook" "$name"
      fi
    done
    ;;
esac
STUB
chmod +x "$SANDBOX/bin/omarchy"

# The user's machine before Skaynex: their own prompt, a current theme, and a
# stale folder in the way of one Skaynex theme.
mkdir -p "$HOME/.config/omarchy/themes/tokyo-night" "$HOME/.config/omarchy/themes/skaynex-ice"
echo 'accent = "#7aa2f7"' >"$HOME/.config/omarchy/themes/tokyo-night/colors.toml"
echo "stale" >"$HOME/.config/omarchy/themes/skaynex-ice/colors.toml"
echo '# my own prompt' >"$HOME/.config/starship.toml"
omarchy theme set tokyo-night

echo "install"
bash "$REPO_DIR/install.sh" >/dev/null 2>&1
check "Skaynex Settings in the launcher" grep -q "Exec=.*skaynex app" "$HOME/.local/share/applications/skaynex-settings.desktop"
check "four themes linked" test -L "$HOME/.config/omarchy/themes/skaynex-violet"
check "icon themes linked" test -f "$HOME/.local/share/icons/Skaynex-Emerald/index.theme"
check "stale folder moved to backup" bash -c "ls \"$HOME/.local/share/skaynex/backup\"/*/skaynex-ice/colors.toml >/dev/null"
check "switched to crimson" grep -qx skaynex-crimson "$HOME/.local/state/omarchy/current/theme.name"
check "theme ships glass hyprland.lua" test -f "$HOME/.local/state/omarchy/current/theme/hyprland.lua"
check "prompt is Skaynex" bash -c "readlink \"$HOME/.config/starship.toml\" | grep -q current/theme/starship.toml"
check "user prompt saved" grep -q "my own prompt" "$HOME/.local/share/skaynex/starship.user.toml"

echo "accents"
skaynex accent ice >/dev/null
check "accent ice" grep -qx skaynex-ice "$HOME/.local/state/omarchy/current/theme.name"
check "cursor theme linked" test -f "$HOME/.local/share/icons/Skaynex/cursors/default"
check "hook set the Skaynex cursor" grep -q "cursor-theme Skaynex" "$HOME/gsettings.log"
check "hook asked for Skaynex-Ice-Apps icons" grep -q "icon-theme Skaynex-Ice-Apps" "$HOME/gsettings.log"
check "app tiles were built" test -d "$HOME/.local/share/icons/Skaynex-Ice-Apps/256x256/apps"
skaynex accent next >/dev/null
check "accent next -> emerald" grep -qx skaynex-emerald "$HOME/.local/state/omarchy/current/theme.name"
check "status names accent" bash -c "skaynex | grep -q Emerald"
check "unknown accent rejected" bash -c "! skaynex accent pink 2>/dev/null"
check "user prompt still saved after switches" grep -q "my own prompt" "$HOME/.local/share/skaynex/starship.user.toml"

echo "settings"
skaynex set glass strong >/dev/null 2>&1
check "glass strong reaches Hyprland" grep -q "size = 10," "$HOME/.local/state/omarchy/current/theme/hyprland.lua"
check "glass strong reaches the terminal" grep -q "opacity = 0.74" "$HOME/.local/state/omarchy/current/theme/alacritty.toml"
skaynex set corners 20 >/dev/null 2>&1
check "corners 20" grep -q "rounding = 20," "$HOME/.local/state/omarchy/current/theme/hyprland.lua"
check "settings saved" grep -q "^glass = strong" "$HOME/.config/skaynex/config"
check "bad setting rejected" bash -c "! skaynex set glass extreme 2>/dev/null"
check "repo checkout untouched" test "$(checkout_fingerprint)" = "$CHECKOUT_BEFORE"

echo "custom colour"
SKAYNEX_SIZE=320x180 skaynex accent "#ff8800" >/dev/null 2>&1
check "custom theme active" grep -qx skaynex-custom "$HOME/.local/state/omarchy/current/theme.name"
check "custom accent is the colour" grep -q '^accent    = "#ff8800"' "$HOME/.local/state/omarchy/current/theme/colors.toml"
check "custom icons linked" test -f "$HOME/.local/share/icons/Skaynex-Custom/index.theme"
check "status names the colour" bash -c "skaynex | grep -q '#ff8800'"
check "bad colour rejected" bash -c "! skaynex accent '#zzzzzz' 2>/dev/null"
SKAYNEX_SIZE=320x180 skaynex wallpaper new aurora >/dev/null 2>&1
check "new wallpaper in Omarchy's user backgrounds" bash -c "ls \"$HOME/.config/omarchy/backgrounds/skaynex-custom\"/02-skaynex-aurora-*.jpg >/dev/null"

SKAYNEX_SIZE=320x180 skaynex accent amber >/dev/null 2>&1
check "named light active" grep -qx skaynex-custom "$HOME/.local/state/omarchy/current/theme.name"
check "named light icons linked" test -f "$HOME/.local/share/icons/Skaynex-Amber/index.theme"
check "hook asked for Skaynex-Amber-Apps icons" grep -q "icon-theme Skaynex-Amber-Apps" "$HOME/gsettings.log"

echo "editors"
cat >"$SANDBOX/bin/code" <<'STUB'
#!/bin/bash
echo "code $*" >>"$HOME/code.log"
STUB
chmod +x "$SANDBOX/bin/code"
skaynex editors >/dev/null 2>&1
check "neovim colours linked" test -f "$HOME/.config/nvim/colors/skaynex-mono.lua"
check "btop themes linked" test -f "$HOME/.config/btop/themes/skaynex-ice.theme"
check "vs code extension installed with code" grep -q "install-extension .*skaynex-theme-.*\.vsix" "$HOME/code.log"

echo "switch away"
omarchy theme set tokyo-night
check "user prompt restored" grep -q "my own prompt" "$HOME/.config/starship.toml"
check "restored prompt is a real file" test ! -L "$HOME/.config/starship.toml"
skaynex accent violet >/dev/null
check "Skaynex prompt again" test -L "$HOME/.config/starship.toml"

echo "reinstall"
bash "$REPO_DIR/install.sh" --no-switch >/dev/null 2>&1
check "reinstall keeps one backup of the stale folder" bash -c "[[ \$(ls \"$HOME/.local/share/skaynex/backup\" | wc -l) -eq 1 ]]"

echo "uninstall"
bash "$REPO_DIR/uninstall.sh" >/dev/null 2>&1
check "back to previous theme" grep -qx tokyo-night "$HOME/.local/state/omarchy/current/theme.name"
check "user prompt restored after uninstall" grep -q "my own prompt" "$HOME/.config/starship.toml"
check "theme links removed" test ! -e "$HOME/.config/omarchy/themes/skaynex-crimson"
check "custom link removed" test ! -e "$HOME/.config/omarchy/themes/skaynex-custom"
check "named light icon link removed" test ! -e "$HOME/.local/share/icons/Skaynex-Amber"
check "hook removed" test ! -e "$HOME/.config/omarchy/hooks/theme-set.d/skaynex.sh"
check "launcher entry removed" test ! -e "$HOME/.local/share/applications/skaynex-settings.desktop"
check "command removed" test ! -e "$HOME/.local/bin/skaynex"
check "icon links removed" test ! -e "$HOME/.local/share/icons/Skaynex-Crimson"
check "backup kept" bash -c "ls \"$HOME/.local/share/skaynex/backup\"/*/skaynex-ice >/dev/null"

echo
if ((failures)); then
  echo "$failures check(s) failed"
  exit 1
fi
echo "all checks passed"
