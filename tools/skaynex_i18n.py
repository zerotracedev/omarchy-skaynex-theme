"""Translations for Skaynex's Python tools (the shell scripts use lib/i18n.sh).

    from skaynex_i18n import _
    _("Glass and motion")

The language follows LANGUAGE, LC_ALL, LC_MESSAGES and LANG, as everywhere on
Linux. Catalogues are built from po/ into locale/ by tools/i18n.py; anything
untranslated stays English.
"""

from __future__ import annotations

import gettext
from pathlib import Path

DOMAIN = "skaynex"
LOCALE_DIR = Path(__file__).resolve().parent.parent / "locale"

_translation = gettext.translation(DOMAIN, LOCALE_DIR, fallback=True)


def _(message: str) -> str:
    return _translation.gettext(message)


def N_(message: str) -> str:
    """Marks a message for translation where it is defined; translate it with _() where shown."""
    return message
