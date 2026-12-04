#!/usr/bin/env bash
# Install Skaynex on a GNOME desktop (tested on Ubuntu 24.04, GNOME 46).
#
#   ./install-gnome.sh                  install all four accents, switch to Crimson
#   ./install-gnome.sh --accent ice     ...and switch to another accent
#   ./install-gnome.sh --no-bar         keep your Open Bar layout (colours still follow)
#   ./install-gnome.sh --no-shell       leave ~/.zshrc alone
#   ./install-gnome.sh --custom DIR     install a package made by `skaynex accent #rrggbb`
#
# GNOME cannot blur behind ordinary app windows, so this port brings Skaynex's
# colours, wallpapers, icons, GTK styling, a glass top bar and glass terminal,
# and the prompt; the full window glass needs Omarchy (see install.sh).
#
# No sudo; only your home directory is touched. The first run saves your
# current look to ~/.local/share/skaynex-gnome/original, and
# ./uninstall-gnome.sh puts it back.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ACCENTS=(crimson ice emerald violet)
THEMES_DIR="$HOME/.local/share/omarchy-themes"
ICONS_DIR="$HOME/.local/share/icons"
STATE_DIR="$HOME/.local/share/skaynex-gnome"
BUILT_THEMES="$HOME/.local/share/skaynex/themes"   # written by `skaynex rebuild`
ORIGINAL_BACKUP="$STATE_DIR/original"
BIN_PATH="$HOME/.local/bin/skaynex"
MARK="# skaynex-theme"
FONT_FAMILY="JetBrainsMono Nerd Font Mono"
TERMINAL_PROFILES="/org/gnome/terminal/legacy/profiles:"
UBUNTU_DEFAULT_PROFILE="b1dcc9dd-5262-4d8d-a863-c897e6d979b9"
OPENBAR=/org/gnome/shell/extensions/openbar

MANAGED_FILES=(
  ".config/gtk-4.0/gtk.css"
  ".config/gtk-4.0/gtk-dark.css"
  ".config/gtk-4.0/assets"
  ".config/gtk-3.0/gtk.css"
  ".config/fastfetch/config.jsonc"
)
MANAGED_DCONF=(
  "/org/gnome/desktop/interface/"
  "/org/gnome/desktop/background/"
  "/org/gnome/desktop/screensaver/"
  "/org/gnome/desktop/sound/"
  "/org/gnome/terminal/"
  "/org/gnome/shell/extensions/openbar/"
  "/org/gnome/shell/extensions/blur-my-shell/applications/"
  "/org/gnome/shell/extensions/blur-my-shell/dash-to-dock/"
  "/org/gnome/shell/extensions/dash-to-dock/"
  "/org/gnome/shell/extensions/ding/"
)

accent="crimson"
custom_dir=""
set_bar=true
set_shell=true

# shellcheck source=lib/i18n.sh
source "$REPO_DIR/lib/i18n.sh"
say()  { printf '\033[1;38;2;255;46;85m::\033[0m %s\n' "$(tr_ "$@")" >&2; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$(tr_ "$@")" >&2; }
fail() { printf '\033[1;31mxx\033[0m %s\n' "$(tr_ "$@")" >&2; exit 1; }

# Not `grep -q`: it exits early, fc-list gets SIGPIPE and pipefail reports failure.
has_font() { fc-list : family | grep -F "$FONT_FAMILY" >/dev/null; }
extension_installed() {
  [[ -d $HOME/.local/share/gnome-shell/extensions/$1 || -d /usr/share/gnome-shell/extensions/$1 ]]
}

parse_args() {
  while (($#)); do
    case $1 in
      --accent) accent=${2:-}; shift ;;
      --no-bar | --keep-bar) set_bar=false ;;
      --no-shell) set_shell=false ;;
      --custom) custom_dir=${2:-}; accent="custom"; shift ;;
      -h | --help) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
      *) fail "unknown option: $1 (see --help)" ;;
    esac
    shift
  done
  if [[ -n $custom_dir ]]; then
    [[ -f $custom_dir/gnome/theme.env ]] || fail "%s is not a Skaynex package" "$custom_dir"
    return
  fi
  local known
  for known in "${ACCENTS[@]}"; do
    [[ $accent == "$known" ]] && return
  done
  fail "unknown accent '%s' (choose: %s)" "$accent" "${ACCENTS[*]}"
}

preflight() {
  [[ $EUID -ne 0 ]] || fail "run this as your user, not root"
  command -v dconf >/dev/null || fail "dconf not found; this installer is for GNOME"
  command -v python3 >/dev/null || fail "Python 3 is needed (sudo apt install python3)"
  [[ ${XDG_CURRENT_DESKTOP:-} == *GNOME* ]] || warn "this does not look like a GNOME session; continuing anyway"
  [[ -f $REPO_DIR/gnome/crimson/theme.env ]] || fail "run this from a Skaynex checkout"
}

# --------------------------------------------------------------------------- #
# Backup, once: uninstall returns to the look you had before Skaynex.
# --------------------------------------------------------------------------- #

# Settings groups added to Skaynex after the first install (dock, sounds…)
# are saved on the first run that manages them, before anything changes them.
backup_new_settings() {
  local path name
  for path in "${MANAGED_DCONF[@]}"; do
    grep -qxF "$path" "$ORIGINAL_BACKUP/dconf/paths" && continue
    name=$(echo "$path" | tr '/' '_')
    dconf dump "$path" >"$ORIGINAL_BACKUP/dconf/$name.ini"
    echo "$path" >>"$ORIGINAL_BACKUP/dconf/paths"
  done
}

backup_original() {
  if [[ -d $ORIGINAL_BACKUP ]]; then
    backup_new_settings
    return 0
  fi
  say "Saving your current look to %s" "${ORIGINAL_BACKUP/#$HOME/~}"
  mkdir -p "$ORIGINAL_BACKUP/dconf" "$ORIGINAL_BACKUP/files"
  local path name
  for path in "${MANAGED_DCONF[@]}"; do
    name=$(echo "$path" | tr '/' '_')
    dconf dump "$path" >"$ORIGINAL_BACKUP/dconf/$name.ini"
    echo "$path" >>"$ORIGINAL_BACKUP/dconf/paths"
  done
  : >"$ORIGINAL_BACKUP/files/present"
  for path in "${MANAGED_FILES[@]}"; do
    if [[ -e $HOME/$path || -L $HOME/$path ]]; then
      mkdir -p "$ORIGINAL_BACKUP/files/$(dirname "$path")"
      cp -a "$HOME/$path" "$ORIGINAL_BACKUP/files/$path"
      echo "$path" >>"$ORIGINAL_BACKUP/files/present"
    fi
  done
  if [[ -L $THEMES_DIR/current ]]; then
    readlink "$THEMES_DIR/current" >"$ORIGINAL_BACKUP/current-theme"
  fi
  [[ -f $HOME/.zshrc ]] && cp "$HOME/.zshrc" "$ORIGINAL_BACKUP/zshrc"
  return 0
}

# --------------------------------------------------------------------------- #
# Themes, icons, terminal profiles
# --------------------------------------------------------------------------- #

SHIPPED_PROFILE_NAMES=("'Skaynex Crimson'" "'Skaynex Ice'" "'Skaynex Emerald'" "'Skaynex Violet'")

# find_profile <name> [custom]: the profile with that name; for the custom slot,
# any Skaynex profile that is not one of the shipped lights, so trying another
# colour or named light renames the one profile instead of adding another.
find_profile() {
  local name=$1 slot=${2:-} id current shipped
  for id in $(dconf list "$TERMINAL_PROFILES/" | grep '^:' | tr -d ':/'); do
    current=$(dconf read "$TERMINAL_PROFILES/:$id/visible-name")
    if [[ $current == "'$name'" ]]; then
      echo "$id"
      return
    fi
    if [[ $slot == custom && $current == "'Skaynex "* ]]; then
      shipped=false
      for known in "${SHIPPED_PROFILE_NAMES[@]}"; do [[ $current == "$known" ]] && shipped=true; done
      if [[ $shipped == false ]]; then
        echo "$id"
        return
      fi
    fi
  done
}

terminal_profile() {
  local source_dir=$1 slot=${2:-} id list
  # shellcheck source=/dev/null
  source "$source_dir/theme.env"
  id=$(find_profile "$TERMINAL_NAME" "$slot")
  if [[ -z $id ]]; then
    id=$(cat /proc/sys/kernel/random/uuid)
    list=$(dconf read "$TERMINAL_PROFILES/list")
    [[ -n $list ]] || list="['$UBUNTU_DEFAULT_PROFILE']"
    dconf write "$TERMINAL_PROFILES/list" "${list%]}, '$id']"
  fi
  local p="$TERMINAL_PROFILES/:$id"
  dconf write "$p/visible-name" "'$TERMINAL_NAME'"
  dconf write "$p/use-theme-colors" false
  dconf write "$p/background-color" "'$TERMINAL_BACKGROUND'"
  dconf write "$p/foreground-color" "'$TERMINAL_FOREGROUND'"
  dconf write "$p/bold-color-same-as-fg" true
  dconf write "$p/bold-is-bright" true
  dconf write "$p/cursor-colors-set" true
  dconf write "$p/cursor-background-color" "'$TERMINAL_CURSOR'"
  dconf write "$p/cursor-foreground-color" "'$TERMINAL_BACKGROUND'"
  dconf write "$p/highlight-colors-set" true
  dconf write "$p/highlight-background-color" "'$TERMINAL_SELECTION'"
  dconf write "$p/highlight-foreground-color" "'#ffffff'"
  dconf write "$p/palette" "$TERMINAL_PALETTE"
  dconf write "$p/use-system-font" false
  if has_font; then
    dconf write "$p/font" "'$FONT_FAMILY 11'"
  else
    dconf write "$p/font" "'Monospace 11'"
  fi
  dconf write "$p/cell-height-scale" 1.1
  dconf write "$p/cursor-shape" "'block'"
  dconf write "$p/cursor-blink-mode" "'on'"
  dconf write "$p/scrollbar-policy" "'never'"
  dconf write "$p/scrollback-unlimited" true
  dconf write "$p/audible-bell" false
  # Glass (from the glass setting), only where Blur my Shell can blur behind the window.
  if extension_installed blur-my-shell@aunetx && ((${TERMINAL_TRANSPARENCY:-0} > 0)); then
    dconf write "$p/use-transparent-background" true
    dconf write "$p/background-transparency-percent" "$TERMINAL_TRANSPARENCY"
  else
    dconf write "$p/use-transparent-background" false
  fi
  echo "$id"
}

# theme_files <gnome files> <target dir> <backgrounds> <terminal profile id>
theme_files() {
  local source=$1 dir=$2 backgrounds=$3 profile=$4
  rm -rf "$dir/backgrounds"
  mkdir -p "$dir/backgrounds"
  cp "$backgrounds"/*.jpg "$dir/backgrounds/"
  cp "$source/gtk.css" "$dir/gnome-gtk.css"
  cp "$source/terminal.css" "$dir/gnome-terminal.css"
  cp "$source/prompt.zsh" "$source/logo.txt" "$dir/"
  sed "s|__THEME_DIR__|$dir|g" "$source/fastfetch.jsonc" >"$dir/fastfetch.jsonc"
  sed -e "s|__THEME_DIR__|$dir|g" -e "s|__TERMINAL_PROFILE__|$profile|g" \
    "$source/theme.env" >"$dir/theme.env"
}

# install_theme <key> <gnome files> <backgrounds>: the night theme, and its
# Frost twin in frost/ (same terminal profile, recoloured by switch.sh).
install_theme() {
  local key=$1 source=$2 backgrounds=$3 dir="$THEMES_DIR/skaynex-$1" profile
  profile=$(terminal_profile "$source" "$([[ $key == custom ]] && echo custom)")
  theme_files "$source" "$dir" "$backgrounds" "$profile"
  rm -rf "$dir/frost"
  if [[ -f $source/frost/theme.env ]] && compgen -G "${backgrounds}-frost/*.jpg" >/dev/null; then
    theme_files "$source/frost" "$dir/frost" "${backgrounds}-frost" "$profile"
  fi
}

link_icons() {
  local source=$1 name
  name=$(basename "$source")
  mkdir -p "$ICONS_DIR"
  if [[ -e $ICONS_DIR/$name && ! -L $ICONS_DIR/$name ]]; then
    warn "keeping your own %s/%s" "${ICONS_DIR/#$HOME/~}" "$name"
    return
  fi
  ln -sfn "$source" "$ICONS_DIR/$name"
}

install_icons() {
  local key
  for key in "${ACCENTS[@]}"; do
    link_icons "$REPO_DIR/icons/Skaynex-${key^}"
    [[ -d $REPO_DIR/icons/Skaynex-${key^}-Frost ]] && link_icons "$REPO_DIR/icons/Skaynex-${key^}-Frost"
  done
  local cur; for cur in "$REPO_DIR"/cursors/Skaynex*; do link_icons "$cur"; done
  mkdir -p "$HOME/.local/share/sounds"
  ln -sfn "$REPO_DIR/sounds/Skaynex" "$HOME/.local/share/sounds/Skaynex"
}

# --------------------------------------------------------------------------- #
# Config links, shell, top bar
# --------------------------------------------------------------------------- #

link_configs() {
  mkdir -p "$HOME/.config/gtk-4.0" "$HOME/.config/gtk-3.0" "$HOME/.config/fastfetch"
  # Leftovers of GTK 4 themes would override Skaynex in dark mode (they are in the backup).
  rm -rf "$HOME/.config/gtk-4.0/gtk-dark.css" "$HOME/.config/gtk-4.0/assets"
  rm -f "$HOME/.config/gtk-4.0/gtk.css"   # a file, not a link: it imports the theme and the Files style
  printf '@import url("file://%s/current/gnome-gtk.css");\n@import url("file://%s/files.css");\n' \
    "$THEMES_DIR" "$THEMES_DIR" >"$HOME/.config/gtk-4.0/gtk.css"
  rm -f "$HOME/.config/gtk-3.0/gtk.css"
  printf '@import url("file://%s/current/gnome-gtk.css");\n@import url("file://%s/current/gnome-terminal.css");\n@import url("file://%s/look.css");\n' \
    "$THEMES_DIR" "$THEMES_DIR" "$THEMES_DIR" >"$HOME/.config/gtk-3.0/gtk.css"
  ln -sfn "$THEMES_DIR/current/fastfetch.jsonc" "$HOME/.config/fastfetch/config.jsonc"
  install -m 755 "$REPO_DIR/gnome/switch.sh" "$THEMES_DIR/switch.sh"
  "$REPO_DIR/bin/skaynex" install-app-entry
  mkdir -p "$(dirname "$BIN_PATH")"
  ln -sfn "$REPO_DIR/bin/skaynex" "$BIN_PATH"
}

setup_shell() {
  [[ $set_shell == true && -f $HOME/.zshrc ]] || return 0
  local zshrc="$HOME/.zshrc"
  if ! grep -qF 'omarchy-themes/current/prompt.zsh' "$zshrc"; then
    printf '\n[[ -f %s/current/prompt.zsh ]] && source %s/current/prompt.zsh %s\n' \
      "$THEMES_DIR" "$THEMES_DIR" "$MARK" >>"$zshrc"
  fi
  if ! grep -qF '$+commands[fastfetch]' "$zshrc"; then
    local greeting='if [[ -o interactive && $SHLVL -eq 1 && -z $TERM_PROGRAM ]] && (( $+commands[fastfetch] )); then fastfetch; fi'
    sed -i "1i $greeting $MARK" "$zshrc"
  fi
}

setup_glass() {
  # Terminal glass: Blur my Shell blurs behind GNOME Terminal only.
  if extension_installed blur-my-shell@aunetx; then
    local apps=/org/gnome/shell/extensions/blur-my-shell/applications whitelist
    whitelist=$(dconf read "$apps/whitelist")
    if [[ $whitelist != *Gnome-terminal* ]]; then
      if [[ -z $whitelist || $whitelist == "@as []" || $whitelist == "[]" ]]; then
        whitelist="['Gnome-terminal', 'org.gnome.Terminal']"
      else
        whitelist="${whitelist%]}, 'Gnome-terminal', 'org.gnome.Terminal']"
      fi
      dconf write "$apps/whitelist" "$whitelist"
    fi
    dconf write "$apps/blur" true
    dconf write "$apps/opacity" 255
    # No panel blur: Blur my Shell draws it as a square behind the bar, which
    # hides the rounded corners Open Bar gives every bar style.
    dconf write /org/gnome/shell/extensions/blur-my-shell/panel/blur false
    # Menus stay blurred, but Blur my Shell must not restyle the quick settings tiles.
    dconf write /org/gnome/shell/extensions/blur-my-shell/popup/preserve-shell-theme true
    # The dock: real blur behind it (its pipeline must have an effect in it).
    dconf write /org/gnome/shell/extensions/blur-my-shell/dash-to-dock/blur true
    dconf write /org/gnome/shell/extensions/blur-my-shell/dash-to-dock/pipeline "'pipeline_default'"
    dconf write /org/gnome/shell/extensions/blur-my-shell/dash-to-dock/static-blur false
  fi

  setup_menus
  setup_dock
  # Top bar glass: a floating pane over the panel blur.
  [[ $set_bar == true ]] && extension_installed openbar@neuromorph || return 0
  say "Shaping the top bar into a floating pane of glass"
  dconf write $OPENBAR/bartype "'Floating'"
  dconf write $OPENBAR/height 32.0
  dconf write $OPENBAR/margin 8.0
  dconf write $OPENBAR/bradius 14.0
  dconf write $OPENBAR/bwidth 1.0
  dconf write $OPENBAR/width-top true
  dconf write $OPENBAR/width-bottom true
  dconf write $OPENBAR/width-left true
  dconf write $OPENBAR/width-right true
  dconf write $OPENBAR/balpha 0.35
  dconf write $OPENBAR/bgalpha 0.55
  dconf write $OPENBAR/neon false
  dconf write $OPENBAR/shadow true
  dconf write $OPENBAR/heffect false
  dconf write $OPENBAR/menu-radius 14.0
  dconf write $OPENBAR/notif-radius 14.0
  dconf write $OPENBAR/qtoggle-radius 12.0
  if has_font; then
    dconf write $OPENBAR/font "'$FONT_FAMILY Bold 10'"
  fi
}

# Every shell menu in Skaynex colours, not only the bar: quick settings, the
# calendar and notifications, the dock's and the app grid's menus, the overview.
# Colours are Skaynex's own (Open Bar's automatic text and highlight are off).
# This is styling, not layout, so it applies with --keep-bar too.
setup_menus() {
  extension_installed openbar@neuromorph || return 0
  local key value
  while read -r key value; do
    dconf write "$OPENBAR/$key" "$value"
  done <<'MENUS'
menustyle true
apply-all-shell true
apply-menu-shell true
apply-menu-notif true
apply-accent-shell true
set-overview true
autofg-bar false
autohg-bar false
autofg-menu false
autohg-menu false
smbgoverride true
mbgalpha 0.94
smbgalpha 0.96
mbalpha 0.55
msalpha 0.92
mhalpha 0.16
mshalpha 0.35
halpha 0.18
menu-radius 14.0
notif-radius 14.0
qtoggle-radius 12.0
MENUS
}

# The dock: a floating pane at the bottom, centred and only as wide as its
# icons, out of the way until wanted. switch.sh paints it (Open Bar glass and
# running dots in the accent); this sets its shape and turns it on.
setup_dock() {
  local dock=/org/gnome/shell/extensions/dash-to-dock key value ext
  for ext in ubuntu-dock@ubuntu.com dash-to-dock@micxgx.gmail.com; do
    extension_installed "$ext" || continue
    while read -r key value; do
      dconf write "$dock/$key" "$value"
    done <<'DOCK'
dock-position 'BOTTOM'
extend-height false
dock-fixed false
intellihide true
autohide true
dash-max-icon-size 44
show-mounts false
show-trash false
show-apps-at-top false
DOCK
    gnome-extensions enable "$ext" 2>/dev/null || true
    return 0
  done
}

main() {
  parse_args "$@"
  preflight
  backup_original
  say "Building the four Skaynex accents from your settings"
  "$REPO_DIR/bin/skaynex" rebuild >/dev/null
  local key
  for key in "${ACCENTS[@]}"; do
    install_theme "$key" "$BUILT_THEMES/skaynex-$key/gnome" "$REPO_DIR/variants/$key/backgrounds"
  done
  install_icons
  if [[ -n $custom_dir ]]; then
    say "Installing your custom accent"
    install_theme custom "$custom_dir/gnome" "$custom_dir/omarchy/backgrounds"
    local icons   # Skaynex-Custom or Skaynex-<Light>, and its -Frost twin
    for icons in "$custom_dir/icons"/*/; do link_icons "${icons%/}"; done
  fi
  link_configs
  "$REPO_DIR/bin/skaynex" icons tiles >/dev/null 2>&1 || warn "could not put your apps on Skaynex tiles (needs PyGObject)"
  setup_shell
  setup_glass
  dconf write /org/gnome/terminal/legacy/default-show-menubar false
  "$THEMES_DIR/switch.sh" "skaynex-$accent"
  "$REPO_DIR/bin/skaynex" mode service || warn "could not start the day/night watcher"
  # switch.sh sets the icon theme from theme.env; nothing else to do.

  local row_format="    %-26s %s\n"
  printf "\n  %s\n\n" "$(tr_ "Skaynex is installed for GNOME.")"
  printf "$row_format" 'skaynex accent ice' "$(tr_ "switch accent (crimson, ice, emerald, violet)")"
  printf "$row_format" 'skaynex accent next' "$(tr_ "cycle accents")"
  printf "$row_format" 'skaynex mode auto' "$(tr_ "Frost by day, night after dark (or: night, frost)")"
  printf "$row_format" './uninstall-gnome.sh' "$(tr_ "back to the look you had before")"
  printf "\n"
  printf "  %s\n" "$(tr_ "Close every GNOME Terminal window and open a new one, and reopen other apps: they read fonts and styles only when they start.")"
  printf "\n"
  has_font || warn "%s is not installed; the prompt icons need it." "$FONT_FAMILY"
}

main "$@"
