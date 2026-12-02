#!/usr/bin/env bash
# Install Skaynex on whatever this machine runs: Omarchy, Hyprland 0.55+ or GNOME.
# Options are passed through to the matching installer (try --help).
#
#   ./setup.sh                 install
#   ./setup.sh --accent ice    install and start in another accent
#   ./setup.sh --check         only report what this system has and needs
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"

if [[ ${1:-} == --check ]]; then
  exec python3 "$REPO_DIR/tools/skaynex_doctor.py"
fi

if command -v omarchy >/dev/null; then
  exec "$REPO_DIR/install.sh" "$@"
elif [[ -n ${HYPRLAND_INSTANCE_SIGNATURE:-} ]] || [[ ${XDG_CURRENT_DESKTOP:-} == *Hyprland* ]]; then
  exec "$REPO_DIR/install-hyprland.sh" "$@"
elif [[ ${XDG_CURRENT_DESKTOP:-} == *GNOME* ]]; then
  exec "$REPO_DIR/install-gnome.sh" "$@"
fi

cat >&2 <<MSG
Skaynex supports Omarchy, Hyprland (0.55+) and GNOME, and none of them is the
session running here. Run the installer for the desktop you use from inside it:

  ./install.sh            Omarchy
  ./install-hyprland.sh   Hyprland without Omarchy
  ./install-gnome.sh      GNOME

MSG
exit 1
