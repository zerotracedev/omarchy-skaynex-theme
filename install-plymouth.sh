#!/usr/bin/env bash
# Install the Skaynex boot splash (Plymouth). Optional, and the one part of
# Skaynex that needs sudo: it writes to /usr/share/plymouth/themes and rebuilds
# your initramfs, so it asks before doing anything.
#
#   ./install-plymouth.sh             Crimson
#   ./install-plymouth.sh ice         another light (crimson, ice, emerald, violet)
#   ./install-plymouth.sh --preview   show the installed splash for a few seconds (and the
#                                     password box), without rebooting
#   ./install-plymouth.sh --remove    go back to the splash you had
#
# If your disk is encrypted, the splash is also where you type the password:
# install, run --preview and check the password box shows before you reboot.
#
# Omarchy draws its own boot splash from the theme colours: there you do not
# need this.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
TARGET=/usr/share/plymouth/themes/skaynex
STATE="$HOME/.local/share/skaynex/plymouth-previous"

# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
fail() { printf 'xx %s\n' "$(tr_ "$@")" >&2; exit 1; }
confirm() { read -r -p "$1 [y/N] " answer; [[ $answer == [yY]* ]]; }

command -v plymouth >/dev/null || fail "Plymouth is not installed on this system."
if command -v omarchy >/dev/null; then
  trn_ "Omarchy already themes its boot splash from Skaynex's colours; nothing to do."
  exit 0
fi

current_theme() {
  if command -v plymouth-set-default-theme >/dev/null; then
    plymouth-set-default-theme
  else
    basename "$(dirname "$(readlink -f /usr/share/plymouth/themes/default.plymouth)")"
  fi
}

set_theme() {  # set_theme <name> <path to .plymouth>
  if command -v plymouth-set-default-theme >/dev/null; then
    sudo plymouth-set-default-theme -R "$1"          # Arch, Fedora, openSUSE: also rebuilds the initramfs
  else
    sudo update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth "$2" 150
    sudo update-alternatives --set default.plymouth "$2"
    sudo update-initramfs -u                          # Debian, Ubuntu
  fi
}

if [[ ${1:-} == --preview ]]; then
  [[ -d $TARGET ]] || fail "Install the splash first."
  trn_ "Showing the splash for 8 seconds on a spare virtual console (press nothing)…"
  sudo plymouthd --tty=/dev/tty8 --no-daemon & daemon=$!
  sleep 1
  sudo plymouth --show-splash
  sleep 4
  sudo plymouth ask-for-password --prompt "Preview: type anything" --number-of-tries=1 >/dev/null 2>&1 & ask=$!
  sleep 4
  kill "$ask" 2>/dev/null || true
  sudo plymouth quit
  wait "$daemon" 2>/dev/null || true
  trn_ "Done. If you saw the planet and the password box, it is safe to reboot."
  exit 0
fi

if [[ ${1:-} == --remove ]]; then
  [[ -f $STATE ]] || fail "No previous splash saved."
  previous=$(cat "$STATE")
  confirm "Switch the boot splash back to '$previous' and remove Skaynex's (sudo)?" || exit 0
  set_theme "$previous" "/usr/share/plymouth/themes/$previous/$previous.plymouth"
  command -v update-alternatives >/dev/null && sudo update-alternatives --remove default.plymouth "$TARGET/skaynex.plymouth" 2>/dev/null || true
  sudo rm -rf "$TARGET"
  rm -f "$STATE"
  trn_ "Done."
  exit 0
fi

light=${1:-crimson}
[[ -d $REPO_DIR/plymouth/$light ]] || fail "unknown light '%s' (crimson, ice, emerald, violet)" "$light"

trn_ "This copies the Skaynex %s splash to %s, makes it the default and rebuilds the initramfs." "$light" "$TARGET"
confirm "Continue (sudo)?" || exit 0
mkdir -p "$(dirname "$STATE")"
[[ -f $STATE ]] || current_theme >"$STATE"
sudo rm -rf "$TARGET"
sudo install -d "$TARGET"
sudo install -m 644 "$REPO_DIR/plymouth/$light"/* "$TARGET/"
set_theme skaynex "$TARGET/skaynex.plymouth"
trn_ "Skaynex splash installed. Check it with ./install-plymouth.sh --preview; undo with --remove."
