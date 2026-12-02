# shellcheck shell=bash
# Translations for Skaynex's shell scripts. Source it after REPO_DIR is set.
#
#   tr_ "Skaynex %s is ready" "$name"   prints the message in the user's language
#
# Messages are printf formats: values go in as arguments, so translators see
# whole sentences. Catalogues live in $REPO_DIR/locale (built from po/ by
# tools/i18n.py). Without gettext, or for an untranslated message, English.
export TEXTDOMAIN=skaynex
export TEXTDOMAINDIR="${REPO_DIR:?}/locale"

tr_() {
  local message=$1
  shift
  if command -v gettext >/dev/null 2>&1; then
    message=$(gettext -- "$message" 2>/dev/null) || message=$1
  fi
  # shellcheck disable=SC2059  # the message is the format, by design
  printf -- "$message" "$@"
}

# The same, then a newline.
trn_() {
  tr_ "$@"
  printf '\n'
}

# A translated text printed as is (no printf formatting), e.g. the help text.
t_() {
  if command -v gettext >/dev/null 2>&1; then
    gettext -- "$1" 2>/dev/null || printf '%s' "$1"
  else
    printf '%s' "$1"
  fi
}
