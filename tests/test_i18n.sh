#!/bin/bash
# Translations: the template is up to date, every language is complete and
# keeps its placeholders, the catalogues are built, and both the shell
# scripts and the Python tools speak the user's language.
#
#   bash tests/test_i18n.sh

set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
failures=0
check() {
  local description=$1; shift
  if "$@"; then printf '  ok    %s\n' "$description"; else printf '  FAIL  %s\n' "$description"; failures=$((failures + 1)); fi
}

SANDBOX=$(mktemp -d)
trap 'rm -rf "$SANDBOX"' EXIT
cp -r "$REPO_DIR/po" "$SANDBOX/po"
(cd "$REPO_DIR" && python3 tools/i18n.py extract >/dev/null)
check "po/skaynex.pot is up to date (run: python3 tools/i18n.py all)" \
  diff -q -I '^#:' "$SANDBOX/po/skaynex.pot" "$REPO_DIR/po/skaynex.pot"
check "every language complete, placeholders kept" bash -c "cd '$REPO_DIR' && python3 tools/i18n.py check"
check "at least 25 languages" test "$(find "$REPO_DIR/po" -name '*.po' | wc -l)" -ge 25
for po in "$REPO_DIR"/po/*.po; do
  lang=$(basename "$po" .po)
  [[ -f $REPO_DIR/locale/$lang/LC_MESSAGES/skaynex.mo ]] || { check "$lang compiled" false; continue; }
  # Compare contents, not timestamps: a fresh clone gives every file a new mtime.
  python3 "$REPO_DIR/tools/i18n.py" same "$lang" ||
    check "$lang catalogue matches its .po (run: python3 tools/i18n.py compile)" false
done

# Python reads the catalogues directly; the shell needs a real locale for LANGUAGE.
check "Python speaks German" bash -c "cd '$REPO_DIR/tools' && test \"\$(LANGUAGE=de python3 -c 'from skaynex_i18n import _; print(_(\"Glass and motion\"))')\" != 'Glass and motion'"
check "Python speaks Japanese" bash -c "cd '$REPO_DIR/tools' && test \"\$(LANGUAGE=ja python3 -c 'from skaynex_i18n import _; print(_(\"Glass and motion\"))')\" != 'Glass and motion'"
check "Python stays English without a catalogue" bash -c "cd '$REPO_DIR/tools' && test \"\$(LANGUAGE=xx python3 -c 'from skaynex_i18n import _; print(_(\"Glass and motion\"))')\" = 'Glass and motion'"
if command -v gettext >/dev/null && locale -a 2>/dev/null | grep -qiE '^(en_US|C)\.utf-?8$'; then
  base=$(locale -a | grep -iE '^en_US\.utf-?8$' | head -1); base=${base:-C.UTF-8}
  out=$(env -i PATH=/usr/bin:/bin HOME="$SANDBOX" LANG="$base" LANGUAGE=tr "$REPO_DIR/bin/skaynex" mode bogus 2>&1)
  check "the skaynex command speaks Turkish ($out)" test "$out" != "skaynex: usage: skaynex mode auto|night|frost"
  out=$(env -i PATH=/usr/bin:/bin HOME="$SANDBOX" LANG="$base" "$REPO_DIR/bin/skaynex" mode bogus 2>&1)
  check "and English by default" test "$out" = "skaynex: usage: skaynex mode auto|night|frost"
fi

echo
if ((failures)); then echo "$failures check(s) failed"; exit 1; fi
echo "all checks passed"
