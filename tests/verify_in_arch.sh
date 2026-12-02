#!/usr/bin/env bash
# Check Skaynex's generated files with the real programs, in a throwaway Arch
# Linux container (needs Docker): Hyprland --verify-config for every Lua file
# (every light, extreme settings, Omarchy files through Omarchy's o.window
# helper), foot --check-config, alacritty migrate, rofi -dump-theme, and a
# Starship prompt actually rendered. The container gets no display and no
# device, and is removed afterwards.
#
#   bash tests/verify_in_arch.sh
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAME="skaynex-verify-$$"
command -v docker >/dev/null || { echo "Docker is needed for this check." >&2; exit 2; }
trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT

docker run -d --name "$NAME" archlinux:latest sleep infinity >/dev/null
docker exec "$NAME" bash -c "pacman -Syu --noconfirm --needed hyprland foot alacritty rofi starship python git >/dev/null 2>&1"
docker exec "$NAME" useradd -m tester
docker cp "$REPO_DIR" "$NAME:/home/tester/skaynex"
docker exec "$NAME" chown -R tester /home/tester/skaynex

docker exec -i -u tester -e XDG_RUNTIME_DIR=/tmp/xdg "$NAME" bash -s <<'CHECKS'
set -uo pipefail
mkdir -p /tmp/xdg && chmod 700 /tmp/xdg
cd ~/skaynex
failures=0
result() { if [[ $2 == ok ]]; then printf '  ok    %s\n' "$1"; else printf '  FAIL  %s: %s\n' "$1" "$2"; failures=$((failures + 1)); fi; }

cat >/tmp/omarchy-shim.lua <<'LUA'
-- Omarchy's o.window helper (default/hypr/helpers.lua), enough to load an Omarchy theme file.
o = {}
function o.window(match, rules)
  rules.match = rules.match or {}
  if type(match) == "string" then rules.match.class = match else for k, v in pairs(match) do rules.match[k] = v end end
  hl.window_rule(rules)
end
LUA

verify_lua() {  # verify_lua <file> [prelude]
  cp /usr/share/hypr/hyprland.lua /tmp/check.lua
  [[ -n ${2:-} ]] && cat "$2" >>/tmp/check.lua
  printf '\ndofile("%s")\n' "$1" >>/tmp/check.lua
  local out
  out=$(Hyprland --verify-config -c /tmp/check.lua 2>&1 | sed -n '/Config parsing result/,$p' | tail -n +2 | tr '\n' ' ')
  [[ $out == *"config ok"* ]] && echo ok || echo "$out"
}

echo "Hyprland $(Hyprland --version | head -1 | awk '{print $2}')"
printf 'hl.config({ decoration = { roundng = 3 } })\n' >/tmp/bad.lua
[[ $(verify_lua /tmp/bad.lua) != ok ]] && result "verifier catches a bad key" ok || result "verifier catches a bad key" "it did not"

for light in crimson ice emerald violet; do
  python3 tools/skaynex_make.py theme "$light" --out "/tmp/t/$light" >/dev/null
  result "$light: Hyprland" "$(verify_lua "/tmp/t/$light/hyprland/skaynex.lua")"
  result "$light: Omarchy" "$(verify_lua "/tmp/t/$light/omarchy/hyprland.lua" /tmp/omarchy-shim.lua)"
done
for combo in "glass off,motion off,corners 0,gaps compact" "glass strong,motion calm,corners 24,gaps wide"; do
  IFS=, read -ra settings <<<"$combo"
  for s in "${settings[@]}"; do python3 tools/skaynex_make.py config set $s; done
  python3 tools/skaynex_make.py theme "#ff8800" --out /tmp/c >/dev/null
  result "#ff8800 with $combo" "$(verify_lua /tmp/c/hyprland/skaynex.lua)"
done

L=/tmp/t/emerald/hyprland
foot --check-config -c <(printf '[main]\ninclude=%s/foot.ini\n' "$L") >/dev/null 2>&1 && result "foot" ok || result "foot" "rejected"
alacritty migrate --dry-run -c "$L/alacritty.toml" >/dev/null 2>&1 && result "alacritty" ok || result "alacritty" "rejected"
rofi -theme "$L/rofi.rasi" -dump-theme >/dev/null 2>&1 && result "rofi" ok || result "rofi" "rejected"
errors=$(STARSHIP_CONFIG=$L/starship.toml starship print-config 2>&1 >/dev/null | wc -l)
[[ $errors -eq 0 ]] && result "starship" ok || result "starship" "$errors config errors"
prompt=$(STARSHIP_CONFIG=$L/starship.toml STARSHIP_SHELL=bash starship prompt --status 0 2>&1)
[[ $prompt == *"╭─"* && $prompt == *"❯"* ]] && result "starship prompt renders" ok || result "starship prompt renders" "no frame"

echo
if ((failures)); then echo "$failures check(s) failed"; exit 1; fi
echo "all checks passed"
CHECKS
