#!/usr/bin/env python3
"""Skaynex translations: extract, merge, compile and check, in plain Python.

    python3 tools/i18n.py extract     po/skaynex.pot from the Python tools and shell scripts
    python3 tools/i18n.py update      add new messages to every po/<lang>.po (keeps translations)
    python3 tools/i18n.py compile     locale/<lang>/LC_MESSAGES/skaynex.mo for every language
    python3 tools/i18n.py check       every translation keeps its placeholders (%s, {name})
    python3 tools/i18n.py same <lang>  exit 0 if locale/<lang> matches po/<lang>.po
    python3 tools/i18n.py all         extract, update, compile, check
    python3 tools/i18n.py desktop "Name" "Comment"   Name[xx]= / Comment[xx]= lines for a .desktop file

What is translated: Python messages in _() and N_(); shell messages given to
say, note, warn, fail, tr_ and trn_ (lib/i18n.sh), which are printf formats;
and the help text at the top of bin/skaynex. No gettext tools are needed.
"""

from __future__ import annotations

import ast
import re
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PO_DIR = ROOT / "po"
LOCALE_DIR = ROOT / "locale"
DOMAIN = "skaynex"

PYTHON_SOURCES = ("tools/skaynex_settings.py", "tools/skaynex_doctor.py")
SHELL_SOURCES = ("bin/skaynex", "install.sh", "install-hyprland.sh", "install-gnome.sh", "install-plymouth.sh",
                 "uninstall.sh", "uninstall-hyprland.sh", "uninstall-gnome.sh")
SHELL_CALL = re.compile(r'(?<![\w-])(?:say|note|warn|fail|tr_|trn_) "')
HELP_LINES = (2, 29)  # bin/skaynex's help text, as usage() prints it


@dataclass
class Message:
    msgid: str
    msgstr: str = ""
    places: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# Extracting
# --------------------------------------------------------------------------- #

def python_messages(path: Path) -> list[tuple[str, int]]:
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("_", "N_")
                and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            found.append((node.args[0].value, node.lineno))
    return found


def bash_string(line: str, start: int) -> str:
    """The value of the double-quoted bash string whose content starts at `start`."""
    out, i = [], start
    while i < len(line):
        char = line[i]
        if char == "\\" and i + 1 < len(line):
            following = line[i + 1]
            out.append(following if following in '"\\$`' else char + following)
            i += 2
            continue
        if char == '"':
            return "".join(out)
        out.append(char)
        i += 1
    raise ValueError(f"unterminated string: {line.strip()}")


def shell_messages(path: Path) -> list[tuple[str, int]]:
    found = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.lstrip().startswith("#"):
            continue
        for match in SHELL_CALL.finditer(line):
            text = bash_string(line, match.end())
            if re.search("[A-Za-z]", text) and "$" not in text:
                found.append((text, number))
    return found


def help_text() -> str:
    lines = (ROOT / "bin/skaynex").read_text(encoding="utf-8").splitlines()[HELP_LINES[0] - 1:HELP_LINES[1]]
    # As bash's $(...) gives it to gettext: without trailing newlines.
    return "\n".join(re.sub(r"^# ?", "", line) for line in lines).rstrip("\n")


def extract() -> dict[str, Message]:
    messages: dict[str, Message] = {}

    def add(text: str, place: str) -> None:
        messages.setdefault(text, Message(text)).places.append(place)

    for name in PYTHON_SOURCES:
        for text, line in python_messages(ROOT / name):
            add(text, f"{name}:{line}")
    for name in SHELL_SOURCES:
        for text, line in shell_messages(ROOT / name):
            add(text, f"{name}:{line}")
    add(help_text(), "bin/skaynex:2")
    for text in ("Skaynex Settings", "Accent, glass, motion, corners and wallpapers"):
        add(text, "bin/skaynex (launcher entry)")
    return messages


# --------------------------------------------------------------------------- #
# PO files
# --------------------------------------------------------------------------- #

def po_quote(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    if "\n" not in escaped:
        return f'"{escaped}"'
    pieces = escaped.split("\n")
    return '""\n' + "\n".join(f'"{piece}\\n"' for piece in pieces[:-1]) + f'\n"{pieces[-1]}"'


def po_unquote(text: str) -> str:
    out, i = [], 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(text[i + 1], text[i + 1]))
            i += 2
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def read_po(path: Path) -> tuple[str, dict[str, Message]]:
    """(header msgstr, messages)."""
    header, messages = "", {}
    msgid = msgstr = None
    current = None
    places: list[str] = []

    def finish() -> None:
        nonlocal header
        if msgid is None:
            return
        if msgid == "":
            header = msgstr or ""
        else:
            messages[msgid] = Message(msgid, msgstr or "", list(places))

    for raw in path.read_text(encoding="utf-8").splitlines() + [""]:
        line = raw.strip()
        if not line:
            finish()
            msgid = msgstr = current = None
            places = []
        elif line.startswith("#:"):
            places.append(line[2:].strip())
        elif line.startswith("#"):
            continue
        elif line.startswith("msgid "):
            msgid, current = po_unquote(line[7:-1]), "id"
        elif line.startswith("msgstr "):
            msgstr, current = po_unquote(line[8:-1]), "str"
        elif line.startswith('"'):
            piece = po_unquote(line[1:-1])
            if current == "id":
                msgid += piece
            else:
                msgstr += piece
    return header, messages


def write_po(path: Path, header: str, messages: dict[str, Message]) -> None:
    out = ['msgid ""', "msgstr " + po_quote(header), ""]
    for message in messages.values():
        for place in message.places:
            out.append(f"#: {place}")
        if "%s" in message.msgid or "%%" in message.msgid:
            out.append("#, c-format")
        out.append("msgid " + po_quote(message.msgid))
        out.append("msgstr " + po_quote(message.msgstr))
        out.append("")
    path.write_text("\n".join(out), encoding="utf-8")


def pot_header() -> str:
    return ("Project-Id-Version: skaynex\n"
            "Content-Type: text/plain; charset=UTF-8\n"
            "Content-Transfer-Encoding: 8bit\n")


def languages() -> list[str]:
    return sorted(path.stem for path in PO_DIR.glob("*.po"))


def update(template: dict[str, Message]) -> None:
    for lang in languages():
        path = PO_DIR / f"{lang}.po"
        header, existing = read_po(path)
        merged = {msgid: Message(msgid, existing[msgid].msgstr if msgid in existing else "", message.places)
                  for msgid, message in template.items()}
        write_po(path, header or pot_header() + f"Language: {lang}\n", merged)


# --------------------------------------------------------------------------- #
# MO files
# --------------------------------------------------------------------------- #

def write_mo(path: Path, header: str, messages: dict[str, Message]) -> None:
    pairs = {"": header}
    pairs.update({m.msgid: m.msgstr for m in messages.values() if m.msgstr})
    keys = sorted(pairs)
    ids = [key.encode("utf-8") for key in keys]
    strs = [pairs[key].encode("utf-8") for key in keys]
    count = len(keys)
    ids_offset = 7 * 4
    strs_offset = ids_offset + count * 8
    data_offset = strs_offset + count * 8
    table_ids, table_strs, blob = [], [], b""
    for encoded in ids:
        table_ids.append((len(encoded), data_offset + len(blob)))
        blob += encoded + b"\0"
    for encoded in strs:
        table_strs.append((len(encoded), data_offset + len(blob)))
        blob += encoded + b"\0"
    out = struct.pack("<7I", 0x950412DE, 0, count, ids_offset, strs_offset, 0, 0)
    out += b"".join(struct.pack("<2I", *entry) for entry in table_ids)
    out += b"".join(struct.pack("<2I", *entry) for entry in table_strs)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(out + blob)


def compiled_matches(lang: str) -> bool:
    """Whether locale/<lang> holds exactly what po/<lang>.po compiles to."""
    import tempfile
    header, messages = read_po(PO_DIR / f"{lang}.po")
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / f"{DOMAIN}.mo"
        write_mo(fresh, header, messages)
        current = LOCALE_DIR / lang / "LC_MESSAGES" / f"{DOMAIN}.mo"
        return current.exists() and fresh.read_bytes() == current.read_bytes()


def compile_all() -> None:
    for lang in languages():
        header, messages = read_po(PO_DIR / f"{lang}.po")
        write_mo(LOCALE_DIR / lang / "LC_MESSAGES" / f"{DOMAIN}.mo", header, messages)


# --------------------------------------------------------------------------- #
# Checks
# --------------------------------------------------------------------------- #

def placeholders(text: str) -> tuple[int, list[str]]:
    return text.replace("%%", "").count("%s"), sorted(re.findall(r"\{(\w+)\}", text))


def check() -> int:
    problems = 0
    template = extract()
    for lang in languages():
        _, messages = read_po(PO_DIR / f"{lang}.po")
        missing = [m for m in template if not messages.get(m) or not messages[m].msgstr]
        for message in messages.values():
            if message.msgstr and placeholders(message.msgid) != placeholders(message.msgstr):
                print(f"{lang}: placeholders differ in {message.msgid[:60]!r}")
                problems += 1
        if missing:
            print(f"{lang}: {len(missing)} untranslated")
    return problems


def desktop_lines(name: str, comment: str) -> str:
    lines = []
    for lang in languages():
        _, messages = read_po(PO_DIR / f"{lang}.po")
        for key, text in (("Name", name), ("Comment", comment)):
            translated = messages.get(text)
            if translated and translated.msgstr:
                lines.append(f"{key}[{lang}]={translated.msgstr}")
    return "\n".join(lines)


def main() -> int:
    command = sys.argv[1] if len(sys.argv) > 1 else "all"
    if command == "same":
        return 0 if compiled_matches(sys.argv[2]) else 1
    if command == "desktop":
        print(desktop_lines(sys.argv[2], sys.argv[3]))
        return 0
    if command in ("extract", "all"):
        template = extract()
        PO_DIR.mkdir(exist_ok=True)
        write_po(PO_DIR / f"{DOMAIN}.pot", pot_header(), template)
        print(f"po/{DOMAIN}.pot: {len(template)} messages")
    if command in ("update", "all"):
        update(extract())
    if command in ("compile", "all"):
        compile_all()
        print(f"compiled {len(languages())} languages into locale/")
    if command in ("check", "all"):
        return 1 if check() else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
