#!/usr/bin/env bash
# Skaynex terminal: the prompt, the greeting and GNOME Terminal itself.
#
#   skaynex term                      what is set now
#   skaynex term prompt <style|list>  the prompt (Starship), 12 styles
#   skaynex term greeting on|off      fastfetch when a terminal opens
#   skaynex term logo <style|list>    the greeting's logo
#   skaynex term opacity <0-60>       see-through, in percent
#   skaynex term font <size>          font size (JetBrainsMono Nerd Font)
#   skaynex term cursor block|ibeam|underline
#   skaynex term spacing <1.0-1.6>    line height
#   skaynex term restore              your own prompt back (the one before Skaynex)
#
# Colours follow the accent, and night or Frost. Works inside $HOME only.
set -euo pipefail

THEMES_DIR="$HOME/.local/share/omarchy-themes"
STATE_DIR="$HOME/.config/skaynex"
STARSHIP="$HOME/.config/starship.toml"
BACKUP="$STARSHIP.before-skaynex"
FASTFETCH="$HOME/.config/fastfetch/config.jsonc"
BASHRC="$HOME/.bashrc"
MARK="# skaynex-greeting"

say()  { printf '\033[1;38;2;255;46;85m::\033[0m %s\n' "$*" >&2; }
fail() { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }
saved() { cat "$STATE_DIR/$1" 2>/dev/null || echo "${2:-}"; }
save() { mkdir -p "$STATE_DIR"; printf '%s\n' "$2" >"$STATE_DIR/$1"; }

profile_path() {
  local id; id=$(dconf read /org/gnome/terminal/legacy/profiles:/default | tr -d "'")
  [[ -n $id ]] || fail "no GNOME Terminal profile"
  echo "/org/gnome/terminal/legacy/profiles:/:$id"
}

is_day() {
  local m; m=$(sed -n 's/^[[:space:]]*mode[[:space:]]*=[[:space:]]*\([a-z]*\).*/\1/p' "$STATE_DIR/config" 2>/dev/null | tail -1)
  case ${SKAYNEX_MODE:-${m:-auto}} in
    night) return 1 ;; frost) return 0 ;;
    *) [[ $(dconf read /org/gnome/desktop/interface/color-scheme) != "'prefer-dark'" ]] ;;
  esac
}

colours() {
  local env="$THEMES_DIR/current/theme.env"
  is_day && [[ -f $THEMES_DIR/current/frost/theme.env ]] && env="$THEMES_DIR/current/frost/theme.env"
  # shellcheck disable=SC1090
  source "$env"
  P=$TERMINAL_CURSOR; BG=$TERMINAL_BACKGROUND; FG=$TERMINAL_FOREGROUND; SEL=$TERMINAL_SELECTION
  S=${DOCK_DOTS:-$P}
  local pal; pal=$(tr -d "[]' " <<<"$TERMINAL_PALETTE"); IFS=, read -ra C <<<"$pal"
  RAISED=${C[0]}; RED=${C[1]}; GREEN=${C[2]}; YELLOW=${C[3]}; BLUE=${C[4]}; MAGENTA=${C[5]}; CYAN=${C[6]}; MUTED=${C[8]}
}

# ------------------------------------------------------------------ prompt ---
PROMPTS=(skaynex capsule powerline frame pure minimal lambda neon hacker retro ghost arrow island two-line dot developer clock thin)
declare -A PROMPT_DESC=(
  [skaynex]="two lines, one rounded strip, hairline frame"
  [capsule]="every part its own rounded capsule"
  [powerline]="filled segments joined by arrows"
  [frame]="┌─[user@host]─[dir] / └─▶ boxed classic"
  [pure]="dir and git above, ❯ below, time on the right"
  [minimal]="dir ❯ on one line"
  [lambda]="λ dir"
  [neon]="⟦ dir ⟧ in the accent, ⚡ prompt"
  [hacker]="matrix green, ▶ prompt (your old look, in Skaynex form)"
  [retro]="user@host:dir\$ like the old days"
  [ghost]="only ❯ on the left, everything else on the right"
  [arrow]="a bold arrow that turns red when a command fails"
  [island]="islands: folder and git on the left, time on the right, all rounded"
  [two-line]="╔═ double-line frame ═╗"
  [dot]="● folder · branch, calm and short"
  [developer]="developer: language versions, git counts, duration, exit code"
  [clock]="time first, then the folder: a log of when you ran what"
  [thin]="a thin accent rule above every prompt"
)

palette_block() {
  local on; on=$(python3 -c '
import sys
h = sys.argv[1].lstrip("#")
f = lambda v: (lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4)(int(v, 16) / 255)
print("#0a0c12" if .2126 * f(h[0:2]) + .7152 * f(h[2:4]) + .0722 * f(h[4:6]) > .32 else "#ffffff")' "$P")
  cat <<EOF

[palettes.skaynex]
accent = "$P"
soft = "$S"
bg = "$BG"
fg = "$FG"
raised = "$RAISED"
muted = "$MUTED"
ok = "$GREEN"
warn = "$YELLOW"
bad = "$RED"
info = "$CYAN"
on_accent = "$on"
EOF
}


common_modules() { cat <<'EOF'

[git_branch]
symbol = " "
format = "[$symbol$branch]($style) "
style = "soft"

[git_status]
format = "([$all_status$ahead_behind]($style) )"
style = "warn"

[cmd_duration]
min_time = 2000
format = "[ $duration]($style) "
style = "muted"

[nodejs]
format = "[ $version]($style) "
style = "ok"

[python]
format = "[ $version]($style) "
style = "warn"

[rust]
format = "[ $version]($style) "
style = "bad"

[time]
disabled = false
format = "[$time]($style)"
time_format = "%H:%M"
style = "muted"
EOF
}

prompt_skaynex() { cat <<'EOF'
add_newline = true
format = """
[╭─](muted)[](accent)[ 󰣇 ](bg:accent fg:on_accent)[](fg:accent bg:raised)$directory[](fg:raised)$git_branch$git_status$nodejs$python$rust$fill$cmd_duration$time[ ─╮](muted)
[╰─](muted)$character"""
[directory]
format = "[ $path ]($style)"
style = "bg:raised fg:fg bold"
truncation_length = 3
[fill]
symbol = "─"
style = "raised"
[character]
success_symbol = "[❯](bold accent)"
error_symbol = "[❯](bold bad)"
EOF
}

prompt_capsule() { cat <<'EOF'
add_newline = true
format = """
[](raised)[ $os](bg:raised fg:accent)[](raised) [](raised)$directory[](raised) $git_branch$git_status$cmd_duration
$character"""
[os]
disabled = false
format = "$symbol "
[os.symbols]
Ubuntu = "󰕈"
Debian = ""
Fedora = ""
Arch = "󰣇"
Linux = ""
[directory]
format = "[ $path](bg:raised fg:fg)"
truncation_length = 3
[character]
success_symbol = "[ ](accent)"
error_symbol = "[ ](bad)"
EOF
}

prompt_powerline() { cat <<'EOF'
add_newline = true
format = """
[ $username ](bg:accent fg:on_accent bold)[](fg:accent bg:raised)$directory[](fg:raised bg:soft)[ $git_branch$git_status](bg:soft fg:bg)[](fg:soft) $cmd_duration
$character"""
[username]
show_always = true
format = "$user"
[directory]
format = "[ $path ](bg:raised fg:fg)"
truncation_length = 3
[git_branch]
format = " $branch "
[git_status]
format = "$all_status "
[character]
success_symbol = "[](accent)"
error_symbol = "[](bad)"
EOF
}

prompt_frame() { cat <<'EOF'
add_newline = true
format = """
[┌─\\[](accent)$username[@](muted)$hostname[\\]─\\[](accent)$directory[\\]](accent) $git_branch$git_status$cmd_duration
[└─](accent)$character"""
[username]
show_always = true
format = "[$user](bold soft)"
[hostname]
ssh_only = false
format = "[$hostname](soft)"
[directory]
format = "[$path](bold fg)"
truncation_length = 4
[character]
success_symbol = "[▶](bold accent)"
error_symbol = "[▶](bold bad)"
EOF
}

prompt_pure() { cat <<'EOF'
add_newline = true
format = """
$directory$git_branch$git_status$cmd_duration
$character"""
right_format = "$time"
[directory]
format = "[$path]($style) "
style = "bold info"
[character]
success_symbol = "[❯](accent)"
error_symbol = "[❯](bad)"
EOF
}

prompt_minimal() { cat <<'EOF'
add_newline = false
format = "$directory$git_branch$character"
[directory]
format = "[$path]($style) "
style = "soft"
truncation_length = 2
[git_branch]
format = "[$branch]($style) "
style = "muted"
[character]
success_symbol = "[❯](accent)"
error_symbol = "[❯](bad)"
EOF
}

prompt_lambda() { cat <<'EOF'
add_newline = true
format = "$character$directory$git_branch$git_status"
[character]
success_symbol = "[λ](bold accent)"
error_symbol = "[λ](bold bad)"
format = "$symbol "
[directory]
format = "[$path]($style) "
style = "fg"
truncation_length = 2
EOF
}

prompt_neon() { cat <<'EOF'
add_newline = true
format = """
[⟦ ](bold accent)$directory[ ⟧](bold accent) $git_branch$git_status$cmd_duration
$character"""
[directory]
format = "[$path]($style)"
style = "bold soft"
[character]
success_symbol = "[⚡](bold accent)"
error_symbol = "[⚡](bold bad)"
EOF
}

prompt_hacker() { cat <<'EOF'
add_newline = true
format = """
[╭─](bold ok)$os$username[@](ok)$hostname [](ok)$directory$git_branch$git_status$nodejs$python$rust$cmd_duration
[╰─](bold ok)$character"""
[os]
disabled = false
format = "[$symbol ](ok)"
[os.symbols]
Ubuntu = "󰕈"
Arch = "󰣇"
Linux = ""
[username]
show_always = true
format = "[$user](bold ok)"
[hostname]
ssh_only = false
format = "[$hostname](ok)"
[directory]
format = " [$path](bold ok) "
[character]
success_symbol = "[▶](bold ok)"
error_symbol = "[▶](bold bad)"
EOF
}

prompt_retro() { cat <<'EOF'
add_newline = false
format = "$username[@](fg)$hostname[:](fg)$directory$git_branch$character"
[username]
show_always = true
format = "[$user](bold ok)"
[hostname]
ssh_only = false
format = "[$hostname](bold ok)"
[directory]
format = "[$path](bold info)"
truncation_length = 0
truncate_to_repo = false
[git_branch]
format = "[ ($branch)](warn)"
[character]
success_symbol = '[\$](fg)'
error_symbol = '[\$](bad)'
format = "$symbol "
EOF
}

prompt_ghost() { cat <<'EOF'
add_newline = false
format = "$character"
right_format = "$directory$git_branch$git_status$cmd_duration"
[directory]
format = "[$path]($style) "
style = "muted"
[character]
success_symbol = "[❯](accent)"
error_symbol = "[❯](bad)"
EOF
}

prompt_arrow() { cat <<'EOF'
add_newline = true
format = "$directory$git_branch$git_status$cmd_duration$line_break$character"
[directory]
format = "[ $path]($style) "
style = "bold soft"
[character]
success_symbol = "[➜](bold accent)"
error_symbol = "[✗](bold bad)"
EOF
}

prompt_island() { cat <<'EOF'
add_newline = true
format = """
[](raised)$directory[](raised) [](raised)$git_branch$git_status[](raised)$fill[](raised)$time[](raised)
$character"""
[directory]
format = "[ $path](bg:raised fg:accent bold)"
truncation_length = 3
[git_branch]
format = "[$symbol$branch](bg:raised fg:soft)"
[git_status]
format = "[ $all_status](bg:raised fg:warn)"
[time]
disabled = false
format = "[ $time](bg:raised fg:muted)"
time_format = "%H:%M"
[fill]
symbol = " "
[character]
success_symbol = "[ ❯](accent)"
error_symbol = "[ ❯](bad)"
EOF
}

prompt_two-line() { cat <<'EOF'
add_newline = true
format = """
[╔═](accent)[ $directory ](bold fg)[═](accent)$git_branch$git_status$fill[═╗](accent)
[╚═](accent)$character"""
[directory]
format = "[$path]($style)"
style = "bold fg"
[fill]
symbol = "═"
style = "raised"
[character]
success_symbol = "[▸](bold accent)"
error_symbol = "[▸](bold bad)"
EOF
}

prompt_dot() { cat <<'EOF'
add_newline = true
format = "[●](accent) $directory$git_branch$character"
[directory]
format = "[$path]($style) "
style = "fg"
truncation_length = 2
[git_branch]
format = "[· $branch]($style) "
style = "muted"
[character]
success_symbol = "[›](soft)"
error_symbol = "[›](bad)"
EOF
}

prompt_developer() { cat <<'EOF'
add_newline = true
format = """
$directory$git_branch$git_status$nodejs$python$rust$golang$docker_context$cmd_duration$status
$character"""
[directory]
format = "[ $path]($style) "
style = "bold accent"
[git_status]
format = "([\\[$all_status$ahead_behind\\]]($style) )"
style = "warn"
[golang]
format = "[ $version]($style) "
style = "info"
[docker_context]
format = "[ $context]($style) "
style = "info"
[status]
disabled = false
format = "[✘ $status]($style) "
style = "bad"
[character]
success_symbol = "[❯](accent)"
error_symbol = "[❯](bad)"
EOF
}

prompt_clock() { cat <<'EOF'
add_newline = true
format = "$time [│](raised) $directory$git_branch$character"
[time]
disabled = false
format = "[$time]($style)"
time_format = "%H:%M:%S"
style = "accent"
[directory]
format = "[$path]($style) "
style = "fg"
truncation_length = 3
[character]
success_symbol = "[❯](soft)"
error_symbol = "[❯](bad)"
EOF
}

prompt_thin() { cat <<'EOF'
add_newline = true
format = """
$fill
$directory$git_branch$git_status$cmd_duration
$character"""
[fill]
symbol = "─"
style = "accent"
[directory]
format = "[$path]($style) "
style = "bold soft"
[character]
success_symbol = "[❯](accent)"
error_symbol = "[❯](bad)"
EOF
}

set_prompt() {
  local name=$1
  [[ " ${PROMPTS[*]} " == *" $name "* ]] || fail "unknown prompt '$name' (skaynex term prompt list)"
  command -v starship >/dev/null || fail "Starship is not installed (https://starship.rs)"
  colours
  # Keep the prompt the user had before Skaynex, once.
  if [[ -f $STARSHIP && ! -f $BACKUP ]] && ! grep -q '^# Skaynex prompt' "$STARSHIP"; then cp "$STARSHIP" "$BACKUP"; fi
  { echo "# Skaynex prompt: $name. Written by skaynex term; your own is in ${BACKUP/#$HOME/~}."
    echo 'palette = "skaynex"'
    "prompt_$name"; common_modules; palette_block; } >"$STARSHIP.tmp"
  # Settings a style already set win over the shared ones (TOML has no duplicates).
  python3 - "$STARSHIP.tmp" <<'PY'
import re, sys
path = sys.argv[1]
text = open(path).read()
blocks, current, seen = [], None, {}
for line in text.splitlines(keepends=True):
    m = re.match(r"^\[([^\]]+)\]\s*$", line)
    if m:
        current = m.group(1)
        if current in seen:            # a second [section]: drop it, the first wins
            current = "__drop__"
        else:
            seen[current] = True
    if current != "__drop__":
        blocks.append(line)
open(path, "w").write("".join(blocks))
PY
  mv "$STARSHIP.tmp" "$STARSHIP"
  ensure_starship_in_bash
  save prompt "$name"
}

ensure_starship_in_bash() {
  grep -q 'starship init bash' "$BASHRC" 2>/dev/null && return
  printf '\n# Skaynex: the Starship prompt\ncommand -v starship >/dev/null && eval "$(starship init bash)"\n' >>"$BASHRC"
}

# ---------------------------------------------------------------- greeting ---
LOGOS=(skaynex small wave none ubuntu)
declare -A LOGO_DESC=(
  [skaynex]="the Skaynex sunrise in the accent"
  [small]="a small Skaynex mark, more room for info"
  [wave]="a signal wave"
  [none]="no logo, only the facts"
  [ubuntu]="your distribution's own logo"
)

greeting() {
  case $1 in
    on)
      grep -q "$MARK" "$BASHRC" || printf '\n[[ $- == *i* && $SHLVL -le 2 && -z ${TERM_PROGRAM:-} ]] && command -v fastfetch >/dev/null && fastfetch %s\n' "$MARK" >>"$BASHRC"
      save greeting on ;;
    off) sed -i "/$MARK/d" "$BASHRC"; save greeting off ;;
    *) fail "greeting on|off" ;;
  esac
}

set_logo() {
  local name=$1 src="$THEMES_DIR/current/logo.txt" out="$THEMES_DIR/logo-skaynex.txt"
  [[ " ${LOGOS[*]} " == *" $name "* ]] || fail "unknown logo '$name' (skaynex term logo list)"
  [[ -f $FASTFETCH ]] || fail "no fastfetch config at $FASTFETCH"
  case $name in
    skaynex) out=$src ;;
    small) printf '%s\n' '      $1▄▄' '   $1▄██$2██$1██▄' '  $1██$2████████$1██' '  $1▀██$2██████$1██▀' '     $1▀▀▀▀' >"$out" ;;
    wave) printf '%s\n' '' '$1    ▁▂▃▅▆▇█▇▆▅▃▂▁' '$2  ▁▂▃▅▆▇██████▇▆▅▃▂▁' '$1    ▔▔▀▀▀▀▀▀▀▀▀▔▔' '' '$2     S K A Y N E X' >"$out" ;;
  esac
  python3 - "$FASTFETCH" "$name" "$out" <<'PY'
import json, re, sys
path, name, logo = sys.argv[1:]
raw = open(path).read()
data = json.loads(re.sub(r"(?m)^\s*//.*$", "", raw))
if name == "none":
    data["logo"] = {"type": "none"}
elif name == "ubuntu":
    data["logo"] = {"type": "auto"}
else:
    old = data.get("logo") if isinstance(data.get("logo"), dict) else {}
    data["logo"] = {**{k: v for k, v in old.items() if k in ("color", "padding")}, "type": "file", "source": logo}
open(path, "w").write(json.dumps(data, indent=2) + "\n")
PY
  save logo "$name"
}

# -------------------------------------------------------------- the window ---
profile_set() { dconf write "$(profile_path)/$1" "$2"; }

status() {
  local p; p=$(profile_path)
  printf '  prompt    %s\n' "$(saved prompt '(your own)')"
  printf '  greeting  %s   logo %s\n' "$(saved greeting on)" "$(saved logo skaynex)"
  printf '  opacity   %s%%\n' "$(dconf read "$p/background-transparency-percent")"
  printf '  font      %s\n' "$(dconf read "$p/font")"
  printf '  cursor    %s\n' "$(dconf read "$p/cursor-shape")"
  printf '  spacing   %s\n' "$(dconf read "$p/cell-height-scale")"
}

list() {   # list <array> <desc array> <current>
  local -n names=$1 desc=$2; local n
  for n in "${names[@]}"; do printf '  %s %-10s %s\n' "$([[ $n == "$3" ]] && echo '●' || echo ' ')" "$n" "${desc[$n]}"; done
}

case ${1:-} in
  "") status ;;
  prompt)
    case ${2:-list} in
      list) list PROMPTS PROMPT_DESC "$(saved prompt)" ;;
      next) cur=$(saved prompt skaynex); i=0; for n in "${!PROMPTS[@]}"; do [[ ${PROMPTS[$n]} == "$cur" ]] && i=$n; done
            n=${PROMPTS[$(( (i + 1) % ${#PROMPTS[@]} ))]}; set_prompt "$n"; say "Prompt: $n. Open a new terminal tab to see it." ;;
      *) set_prompt "$2"; say "Prompt: $2. Open a new terminal tab to see it." ;;
    esac ;;
  reapply) [[ -n $(saved prompt) ]] && set_prompt "$(saved prompt)" || true ;;
  greeting) greeting "${2:-on}"; say "Greeting: ${2:-on}" ;;
  logo) [[ ${2:-list} == list ]] && list LOGOS LOGO_DESC "$(saved logo skaynex)" || { set_logo "$2"; say "Logo: $2"; } ;;
  opacity) [[ ${2:-} =~ ^[0-9]+$ ]] && (( $2 <= 60 )) || fail "opacity 0-60"
           profile_set use-transparent-background true; profile_set background-transparency-percent "$2"; say "Opacity: $2%" ;;
  font) [[ ${2:-} =~ ^[0-9]+$ ]] || fail "font <size>"; profile_set font "'JetBrainsMono Nerd Font Mono $2'"; profile_set use-system-font false; say "Font size: $2" ;;
  cursor) [[ ${2:-} =~ ^(block|ibeam|underline)$ ]] || fail "cursor block|ibeam|underline"; profile_set cursor-shape "'$2'"; say "Cursor: $2" ;;
  spacing) [[ ${2:-} =~ ^1(\.[0-9]+)?$ ]] || fail "spacing 1.0-1.6"; profile_set cell-height-scale "$2"; say "Line height: $2" ;;
  restore) [[ -f $BACKUP ]] && cp "$BACKUP" "$STARSHIP" && rm -f "$STATE_DIR/prompt" && say "Your own prompt is back." || fail "no saved prompt to restore" ;;
  *) sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
