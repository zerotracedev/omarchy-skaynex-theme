#!/usr/bin/env python3
"""Build docs/preview.html: every bar, dock, menu, cursor and wallpaper side
by side, in the current accent, with the command that applies each one.

Menus are translated from the real GTK CSS in gnome/parts.sh, so what the page
shows is what the desktop gets. Bars and docks are drawn from the same choices
(shape, position, glow, gradient) that parts.sh writes to Open Bar.

    python3 tools/skaynex_preview.py
"""
from __future__ import annotations

import getpass
import html
import re
import socket
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "gnome" / "parts.sh"
OUT = ROOT / "docs" / "preview.html"
THUMBS = ROOT / "docs" / "preview"
THEMES = Path.home() / ".local/share/omarchy-themes"


def theme_env(sub: str = "") -> dict[str, str]:
    env = {}
    path = THEMES / "current" / sub / "theme.env"
    if path.exists():
        for line in path.read_text().splitlines():
            m = re.match(r'^([A-Z_]+)="([^"]*)"', line)
            if m:
                env[m[1]] = m[2]
    return env


def bash_list(name: str) -> list[str]:
    out = subprocess.run(["bash", "-c", f'source "{PARTS}"; printf "%s\\n" "${{{name}[@]}}"'],
                         capture_output=True, text=True, check=True).stdout
    return out.split()


def bash_desc(name: str) -> dict[str, str]:
    out = subprocess.run(["bash", "-c", f'source "{PARTS}"; for k in "${{!{name}[@]}}"; do printf "%s\\t%s\\n" "$k" "${{{name}[$k]}}"; done'],
                         capture_output=True, text=True, check=True).stdout
    return dict(line.split("\t", 1) for line in out.splitlines() if "\t" in line)


def menu_css(name: str) -> str:
    out = subprocess.run(["bash", "-c", f'source "{PARTS}"; menu_{name}'], capture_output=True, text=True, check=True).stdout
    return out


def gtk_to_web(css: str, scope: str, colours: dict[str, str]) -> str:
    for key, value in colours.items():
        css = css.replace(key, value)
    css = re.sub(r"alpha\(([^,()]+),\s*([\d.]+)\)",
                 lambda m: f"color-mix(in srgb, {m[1].strip()} {float(m[2]) * 100:.0f}%, transparent)", css)
    css = re.sub(r"shade\(([^,()]+),\s*([\d.]+)\)",
                 lambda m: f"color-mix(in srgb, {m[1].strip()}, white {max(0, (float(m[2]) - 1) * 18):.0f}%)", css)
    rules = []
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        out = []
        for sel in selectors.split(","):
            sel = sel.strip()
            sel = re.sub(r"^(menu|\.menu|\.context-menu)\b", ".m", sel)
            sel = sel.replace("menuitem", ".mi").replace("separator", ".sep").replace("accelerator", "kbd")
            sel = sel.replace(":disabled", ".dis").replace(" arrow", " .arr")
            sel = sel.replace(".m > .arr", ".m .none")
            out.append(f"{scope} {sel}")
            if ":hover" in sel:   # the resting row shows the hover style until the pointer comes in
                out.append(f"{scope} {sel.replace('.mi:hover', '.mi.hov')}")
        body = body.replace("min-height", "--mh").replace("text-shadow: none", "")
        rules.append(f"{', '.join(dict.fromkeys(out))} {{{body}}}")
    return "\n".join(rules)


# How each bar and dock looks, from the Open Bar keys parts.sh writes.
BAR_CSS = {
    "glass": "", "glass-thick": "border-width:3px;border-radius:16px;height:30px",
    "thin": "height:20px;border-radius:10px;font-size:10px",
    "tall": "height:38px;border-radius:20px;margin:10px",
    "sharp": "border-radius:0",
    "neon": "background:var(--K);border:1.5px solid var(--P);border-radius:8px;box-shadow:0 0 12px var(--P)",
    "neon-islands": "ISL;--ib:var(--K);--ibd:1.5px solid var(--P);--ir:4px;--ig:0 0 10px var(--P)",
    "pill": "ISL;--ib:var(--R);--ir:99px", "outline-islands": "ISL;--ib:transparent;--ibd:1.5px solid var(--S);--ir:14px",
    "aurora": "TRI;--ib:linear-gradient(90deg,var(--B),var(--P));--ibd:1.5px solid var(--S);--ir:18px;--ig:0 0 8px var(--S)",
    "aurora-vertical": "background:linear-gradient(var(--B),var(--P));border:0;border-radius:16px;height:32px",
    "islands": "TRI;--ib:var(--R);--ir:12px", "three-islands": "TRI;--ib:var(--R);--ir:4px;--ibd:1px solid #ffffff30",
    "retro": "FULL;border:0;border-bottom:1px solid var(--P);background:var(--B)",
    "strip": "FULL;border:0;background:linear-gradient(90deg,var(--B),var(--P))",
    "line": "FULL;border:0;border-bottom:2px solid var(--P);background:transparent",
    "ghost": "FULL;border:0;background:transparent;box-shadow:none",
    "candy": "ISL;--ib:var(--candy);--ir:12px",
    "bottom": "BOTTOM;border-radius:20px", "bottom-strip": "BOTTOM;FULL;border:0;border-top:1px solid var(--S)",
}
DOCK_CSS = {
    "glass": "", "pill": "border-radius:99px;--ir:50%", "square": "border-radius:2px;--ir:3px;--dot:sq",
    "neon": "background:var(--K);border:1.5px solid var(--P);box-shadow:0 0 12px var(--P);border-radius:8px;--dot:dash",
    "outline": "background:transparent", "ghost": "background:#0a0c1233;border:0;box-shadow:none",
    "mini": "--is:22px;border-radius:14px", "giant": "--is:40px;border-radius:28px",
    "fixed": "--note:'always visible'", "strip": "left:0;right:0;transform:none;justify-content:center;border-radius:0;bottom:0",
    "left": "LEFT", "left-strip": "LEFT;EDGE;--dot:sq", "right": "RIGHT", "right-strip": "RIGHT;EDGE",
    "top": "TOP;--is:26px", "line": "--dot:dash", "segment": "--dot:seg;border-radius:16px",
    "metro": "--dot:metro;border-radius:6px;background:var(--B)", "box": "background:var(--R);border:0",
    "shadow": "background:transparent;border:0;box-shadow:0 18px 30px #000c",
}


def thumb(src: Path, name: str, size=(320, 180)) -> str:
    THUMBS.mkdir(parents=True, exist_ok=True)
    dest = THUMBS / name
    if not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src).convert("RGB")
        im.thumbnail((size[0] * 2, size[1] * 2))
        im.save(dest, quality=82)
    return f"preview/{name}"


def bar_html(name: str) -> str:
    spec = BAR_CSS.get(name, "")
    flags = {f for f in ("ISL", "TRI", "FULL", "BOTTOM") if f in spec}
    style = ";".join(p for p in spec.split(";") if p not in flags)
    cls = " ".join(f.lower() for f in flags)
    left = '<span class="ws"><i></i><i></i><i class="on"></i><i></i></span>'
    return (f'<div class="bar {cls}" style="{style}"><span class="isl">{left}</span>'
            f'<span class="isl">15:35</span><span class="isl">▾ ◉ ⏻</span></div>')


def dock_html(name: str) -> str:
    spec = DOCK_CSS.get(name, "")
    flags = {f for f in ("LEFT", "RIGHT", "TOP", "EDGE") if f in spec}
    style = ";".join(p for p in spec.split(";") if p not in flags)
    dot = re.search(r"--dot:(\w+)", spec)
    cls = " ".join(f.lower() for f in flags) + (f" dot-{dot[1]}" if dot else "")
    icons = "".join(f'<i class="c{n}{" run" if n < 3 else ""}"></i>' for n in range(1, 6))
    return f'<div class="dock {cls}" style="{style}">{icons}</div>'


MENU_ITEMS = [("New Folder", ""), ("Paste", "", "dis"), ("Select All", "Ctrl+A"), None, ("Arrange Icons", ""),
              ("Arrange By…", "›"), None, ("Open in Terminal", ""), ("Change Background…", ""), ("Display Settings", "")]


def menu_html() -> str:
    rows = []
    for i, item in enumerate(MENU_ITEMS):
        if item is None:
            rows.append('<div class="sep"></div>')
            continue
        extra = " dis" if len(item) > 2 else ""
        hover = " hov" if i == 4 else ""
        rows.append(f'<div class="mi{extra}{hover}"><span>{item[0]}</span><kbd>{item[1]}</kbd></div>')
    return f'<div class="m">{"".join(rows)}</div>'


ANSI = re.compile(r"\x1b\[([0-9;]*)m")


def ansi_to_html(text: str) -> str:
    """Starship's output (24-bit colour SGR) as HTML spans."""
    text = text.replace("\\[", "").replace("\\]", "").replace("%{", "").replace("%}", "")
    out, fg, bg, bold, pos = [], None, None, False, 0

    def flush(chunk: str) -> None:
        if not chunk:
            return
        st = []
        if fg: st.append(f"color:{fg}")
        if bg: st.append(f"background:{bg}")
        if bold: st.append("font-weight:700")
        out.append(f'<span style="{";".join(st)}">{html.escape(chunk)}</span>' if st else html.escape(chunk))

    for m in ANSI.finditer(text):
        flush(text[pos:m.start()])
        pos = m.end()
        codes = [int(c) for c in m.group(1).split(";") if c] or [0]
        i = 0
        while i < len(codes):
            c = codes[i]
            if c == 0: fg = bg = None; bold = False
            elif c == 1: bold = True
            elif c == 22: bold = False
            elif c in (38, 48) and i + 4 < len(codes) and codes[i + 1] == 2:
                col = "#%02x%02x%02x" % tuple(codes[i + 2:i + 5])
                if c == 38: fg = col
                else: bg = col
                i += 4
            elif c == 39: fg = None
            elif c == 49: bg = None
            i += 1
    flush(text[pos:])
    return "".join(out)


def prompt_samples(day: bool = False) -> list[tuple[str, str, str]]:
    """Each Skaynex prompt as starship really draws it, then the saved one back."""
    term = ROOT / "gnome" / "terminal.sh"
    state = Path.home() / ".config/skaynex/prompt"
    keep = state.read_text().strip() if state.exists() else ""
    names = subprocess.run(["bash", "-c", f'source <(sed -n "/^PROMPTS=/p;/^declare -A PROMPT_DESC/,/^)/p" "{term}"); '
                            'for k in "${PROMPTS[@]}"; do printf "%s\\t%s\\n" "$k" "${PROMPT_DESC[$k]}"; done'],
                           capture_output=True, text=True).stdout.splitlines()
    samples = []
    cwd = str(ROOT)
    for line in names:
        name, desc = line.split("\t", 1)
        mode_env = {**__import__("os").environ, "SKAYNEX_MODE": "frost" if day else "night"}
        if subprocess.run([str(term), "prompt", name], capture_output=True, env=mode_env).returncode:
            continue
        env = {**__import__("os").environ, "STARSHIP_SHELL": ""}
        left = subprocess.run(["starship", "prompt", "--status", "0", "--path", cwd, "--terminal-width", "64"],
                              capture_output=True, text=True, env=env).stdout
        right = subprocess.run(["starship", "prompt", "--right", "--status", "0", "--path", cwd, "--terminal-width", "64"],
                               capture_output=True, text=True, env=env).stdout
        body = ansi_to_html(left.lstrip("\n"))
        if right.strip():
            body = f'<span class="rp">{ansi_to_html(right.strip())}</span>' + body
        # The page is published: show a neutral user and machine, not the builder's.
        for real, shown in ((getpass.getuser(), "user"), (socket.gethostname(), "skaynex")):
            body = re.sub(rf"\b{re.escape(real)}\b", shown, body)
        samples.append((name, desc, body + '<span class="cur">▌</span>'))
    if keep:
        subprocess.run([str(term), "prompt", keep], capture_output=True)   # back to the light in use
    return samples


FILES_STYLES = {
    "mac": "Apple style: traffic lights on the left, grey selection, accent icons",
    "glass": "accent-tinted sidebar, a lit edge on the chosen place",
    "card": "the files sit in a floating card",
    "island": "the sidebar floats as an island, pill rows",
    "neon": "accent outline and glow on what is chosen",
    "minimal": "flat and quiet, only the text takes the accent",
    "compact": "small rows, more on screen",
    "roomy": "big rows and big tiles",
}


def files_html(style: str) -> str:
    places = ["Recent", "Starred", "Home", "Documents", "Downloads", "Pictures", "Trash"]
    side = "".join(f'<div class="row{" sel" if p == "Home" else ""}"><i></i>{p}</div>' for p in places)
    names = ["Android", "Desktop", "Documents", "Downloads", "Projects", "Music", "go", "models"]
    grid = "".join(f'<div class="tile{" sel" if n == "Projects" else ""}"><div class="fold"></div><span>{n}</span></div>' for n in names)
    ctl = '<span class="ctl"><b class="c"></b><b class="mi"></b><b class="ma"></b></span>'
    return (f'<div class="fw fs-{style}"><div class="side"><div class="sh">{ctl if style == "mac" else ""}Files</div>{side}</div>'
            f'<div class="main"><div class="hb"><span class="path">⌂ Home</span>{"" if style == "mac" else ctl}</div>'
            f'<div class="grid2">{grid}</div></div></div>')


QUICK_STYLES = {
    "glass": "glass panel, rounded tiles", "pill": "every tile a pill",
    "square": "sharp corners", "card": "tiles as raised cards",
    "neon": "what is on glows with a neon outline", "outline": "outlines only, nothing filled",
    "aurora": "what is on is a gradient", "ios": "like Apple's control centre, very round",
    "material": "tonal tiles, pill buttons", "minimal": "no backgrounds, only colour",
    "filled": "every tile tinted with the accent", "compact": "small and tight",
    "large": "big tiles and buttons", "underline": "an accent line under what is on",
}


def quick_html(style: str = "glass") -> str:
    tiles = [("Wired", "", 1), ("Power Mode", "Performance", 1), ("Night Light", "", 0), ("Dark Style", "", 1),
             ("Bluetooth", "", 0), ("Do Not Disturb", "", 0)]
    t = "".join(f'<div class="qt{" on" if on else ""}"><b>{a}</b>{f"<small>{b}</small>" if b else ""}</div>' for a, b, on in tiles)
    return (f'<div class="qs qs-{style}"><div class="qtop"><i>◫</i><i>⚙</i><span></span><i>🔒</i><i>⏻</i></div>'
            '<div class="qsl"><span>🔊</span><div class="bar"><div></div></div></div>'
            f'<div class="qgrid">{t}</div></div>')


PROMPTS_CACHE: dict = {}


def main(day: bool = False) -> None:
    sub = "frost" if day else ""
    env = theme_env(sub) or theme_env()
    P = env.get("TERMINAL_CURSOR", "#ff2e55")
    S = env.get("DOCK_DOTS", "#ff7a93")
    B = env.get("TERMINAL_BACKGROUND", "#0a0c12")
    T = env.get("TERMINAL_FOREGROUND", "#e8ebf3")
    h = P.lstrip("#")
    lum = sum(w * ((c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4)
              for w, c in zip((0.2126, 0.7152, 0.0722), (int(h[i:i + 2], 16) for i in (0, 2, 4))))
    on_accent = "#0a0c12" if lum > 0.32 else "#ffffff"
    # Same tokens and values as gnome/looks.sh (long names first: @B before @BG is not an issue here).
    colours = {"@P": P, "@S": S, "@B": B, "@T": T, "@H": on_accent,
               "@X": T if day else "#ffffff", "@K": "#ffffff" if day else "#030305",
               "@R": "#e3e7ef" if day else "#151925", "@L": "#d3d8e2" if day else "#1c2030"}
    name = env.get("NAME", "Skaynex")

    walls = sorted((THEMES / "current" / sub / "backgrounds").glob("*.jpg"))
    tag = "d" if day else "n"
    bg = thumb(walls[0], f"bg-desk-{tag}.jpg", (640, 360)) if walls else ""
    try:
        cur = subprocess.run(["dconf", "read", "/org/gnome/desktop/background/" + ("picture-uri" if day else "picture-uri-dark")],
                             capture_output=True, text=True).stdout.strip().strip("'").removeprefix("file://")
        if cur and Path(cur).exists():
            bg = thumb(Path(cur), f"bg-desk-{tag}.jpg", (640, 360))
    except OSError:
        pass

    sections = []

    def section(key: str, title: str, sub: str, cards: list[str]) -> None:
        sections.append(f'<section id="{key}"><h2>{title}<small>{sub}</small></h2><div class="grid">{"".join(cards)}</div></section>')

    def card(cmd: str, label: str, desc: str, body: str, kind: str) -> str:
        return (f'<div class="card {kind}" data-cmd="{html.escape(cmd)}"><div class="stage">{body}</div>'
                f'<div class="cap"><b>{html.escape(label)}</b><span>{html.escape(desc)}</span>'
                f'<code>{html.escape(cmd)}</code></div></div>')

    bars, bdesc = bash_list("BARS"), bash_desc("BAR_DESC")
    section("bar", "Top bar", "20 styles · skaynex bar &lt;name&gt;",
            [card(f"skaynex bar {n}", n, bdesc.get(n, ""), bar_html(n), "k-bar") for n in bars])

    docks, ddesc = bash_list("DOCKS"), bash_desc("DOCK_DESC")
    section("dock", "Dock", "20 styles · skaynex dock &lt;name&gt;",
            [card(f"skaynex dock {n}", n, ddesc.get(n, ""), dock_html(n), "k-dock") for n in docks])

    menus, mdesc = bash_list("MENUS"), bash_desc("MENU_DESC")
    menu_styles = [gtk_to_web(menu_css(n), f'.card[data-cmd="skaynex menu {n}"]', colours) for n in menus]
    section("menu", "Right-click menu", "20 styles · skaynex menu &lt;name&gt; · hover to try",
            [card(f"skaynex menu {n}", n, mdesc.get(n, ""), menu_html(), "k-menu") for n in menus])

    cursor_cards = []
    for path in sorted((ROOT / "docs").glob("cursors*.png")):
        slug = path.stem.removeprefix("cursors").lstrip("-") or "glass"
        src = thumb(path, f"cur-{slug}.png", (1400, 120))
        cursor_cards.append(card(f"skaynex cursor {slug}", slug, "15 cursor shapes", f'<img class="cur" src="{src}" alt="">', "k-cur"))
    section("cursor", "Cursor", f"{len(cursor_cards)} styles · skaynex cursor &lt;name&gt; [size]", cursor_cards)

    wall_cards = [card(f"skaynex bg {i}", f"{i}", w.stem, f'<img class="wall" src="{thumb(w, f"bg-{tag}{i}.jpg")}" alt="">', "k-bg")
                  for i, w in enumerate(walls, 1)]
    section("bg", "Wallpaper", f"{len(walls)} pairs · skaynex bg &lt;number&gt;", wall_cards)

    section("files", "Files", "8 styles · skaynex files &lt;name&gt; · then reopen Files",
            [card(f"skaynex files {n}", n, d, files_html(n), "k-files") for n, d in FILES_STYLES.items()])
    section("quick", "Quick settings", f"{len(QUICK_STYLES)} styles · skaynex shell &lt;name&gt; · coloured by your accent",
            [card(f"skaynex shell {n}", n, d, quick_html(n), "k-quick") for n, d in QUICK_STYLES.items()])
    prompts = PROMPTS_CACHE.setdefault(day, prompt_samples(day))
    section("term", "Terminal prompt", f"{len(prompts)} styles · skaynex term prompt &lt;name&gt; · real Starship output",
            [card(f"skaynex term prompt {n}", n, d, f'<pre class="term">{b}</pre>', "k-term") for n, d, b in prompts])

    # Long placeholders first: @@S is a prefix of @@SECTIONS, @@B of @@BG.
    page = TEMPLATE.replace("@@SECTIONS", "\n".join(sections)).replace("@@ONACC", on_accent).replace("@@GLASS", "84%" if day else "60%").replace("@@SHADE", "#1a2a4a33" if day else "#0008").replace("@@DEEP", "#ffffff" if day else "#000").replace("@@RAISED", "#e3e7ef" if day else "color-mix(in srgb,@@B,white 7%)").replace("@@MENUCSS", "\n".join(menu_styles)) \
        .replace("@@NAME", html.escape(name)).replace("@@BG", bg) \
        .replace("@@P", P).replace("@@S", S).replace("@@B", B).replace("@@T", T)
    out = OUT.with_name("preview-frost.html") if day else OUT
    other = "preview.html" if day else "preview-frost.html"
    page = page.replace("@@OTHERLABEL", "☾ Night" if day else "☀ Frost").replace("@@OTHER", other)
    if day:
        page = page.replace("body{margin:0;background:#05060a", "body{margin:0;background:#f4f6fa").replace("background:#05060aee", "background:#f4f6faee") \
            .replace(".card{border:1px solid #1c2030;border-radius:14px;overflow:hidden;background:#0b0d14", ".card{border:1px solid #d3d8e2;border-radius:14px;overflow:hidden;background:#ffffff") \
            .replace("border-bottom:1px solid #1c2030", "border-bottom:1px solid #d3d8e2").replace("#sel{margin-left:auto;font:12px \"JetBrainsMono Nerd Font\",monospace;background:#11141c;border:1px solid #1c2030", "#sel{margin-left:auto;font:12px \"JetBrainsMono Nerd Font\",monospace;background:#ffffff;border:1px solid #d3d8e2")
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Skaynex · style preview</title>
<style>
:root{--P:@@P;--S:@@S;--B:@@B;--T:@@T;--R:@@RAISED;--K:@@DEEP;--H:@@ONACC;--glass:@@GLASS;--shade:@@SHADE;
 --candy:linear-gradient(90deg,#ff6b6b,#f9a03f,#6bcB77,#4d96ff,#b48cff)}
*{box-sizing:border-box}
body{margin:0;background:#05060a;color:var(--T);font:14px/1.45 Inter,system-ui,sans-serif}
header.top{position:sticky;top:0;z-index:20;background:#05060aee;backdrop-filter:blur(10px);border-bottom:1px solid #1c2030;padding:14px 26px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
header.top h1{margin:0;font-size:18px}header.top h1 em{font-style:normal;color:var(--S)}
nav{display:flex;flex-wrap:wrap;gap:4px 14px}nav a{color:#9aa3b8;text-decoration:none;font-size:13px;white-space:nowrap}nav a:hover{color:var(--S)}
#sel{margin-left:auto;font:12px "JetBrainsMono Nerd Font",monospace;background:#11141c;border:1px solid #1c2030;border-radius:10px;padding:8px 12px;max-width:100%}
#sel b{color:var(--S)}
main{padding:10px 26px 60px}
h2{font-size:20px;margin:34px 0 14px}h2 small{font-size:12px;color:#9aa3b8;font-weight:400;margin-left:10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.card{border:1px solid #1c2030;border-radius:14px;overflow:hidden;background:#0b0d14;cursor:pointer;transition:border-color .15s,transform .15s}
.card:hover{border-color:color-mix(in srgb,var(--S) 60%,transparent);transform:translateY(-2px)}
.card.on{border-color:var(--P);box-shadow:0 0 0 1px var(--P)}
.stage{position:relative;height:170px;background:url(@@BG) center/cover;overflow:hidden}
.k-menu .stage{height:390px}.k-cur .stage{height:auto;background:#2b303e;padding:10px}.k-bg .stage{height:auto}
.cap{padding:10px 12px;display:grid;gap:2px}.cap b{font-size:14px}.cap span{font-size:12px;color:#9aa3b8}
.cap code{font:11.5px "JetBrainsMono Nerd Font",monospace;color:var(--S)}
img.cur{width:100%;display:block}img.wall{width:100%;display:block;aspect-ratio:16/9;object-fit:cover}
/* bar */
.bar{position:absolute;left:8px;right:8px;top:8px;height:26px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;
 font:11px "JetBrainsMono Nerd Font",monospace;background:color-mix(in srgb,var(--B) var(--glass),transparent);border:1px solid color-mix(in srgb,var(--S) 40%,transparent);border-radius:14px;box-shadow:0 4px 12px var(--shade);backdrop-filter:blur(8px)}
.ws{display:flex;gap:4px;align-items:center}.ws i{width:5px;height:5px;border-radius:9px;background:currentColor;opacity:.4}.ws i.on{width:14px;opacity:1}
.bar.full{left:0;right:0;top:0;border-radius:0}.bar.bottom{top:auto;bottom:8px}.bar.full.bottom{bottom:0}
.bar.isl,.bar.tri{background:none!important;border:0!important;box-shadow:none;padding:0;backdrop-filter:none}
.bar.isl .isl,.bar.tri .isl{display:flex;align-items:center;gap:6px;height:100%;padding:0 11px;background:var(--ib);border:var(--ibd,0);border-radius:var(--ir);box-shadow:var(--ig,none)}
.bar.isl .isl:nth-child(3){margin-left:6px}
/* dock */
.dock{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);display:flex;gap:7px;padding:7px;
 background:color-mix(in srgb,var(--B) var(--glass),transparent);border:1px solid color-mix(in srgb,var(--S) 40%,transparent);border-radius:22px;box-shadow:0 8px 20px var(--shade);backdrop-filter:blur(8px)}
.dock i{width:var(--is,30px);height:var(--is,30px);border-radius:var(--ir,9px);position:relative;display:block}
.dock .c1{background:linear-gradient(135deg,#ff5c7a,#b8173a)}.dock .c2{background:linear-gradient(135deg,#62a8ff,#2a4fb8)}.dock .c3{background:linear-gradient(135deg,#3ee6a0,#138a5c)}.dock .c4{background:linear-gradient(135deg,#ffcf6b,#d27b12)}.dock .c5{background:linear-gradient(135deg,#b48cff,#5b34c4)}
.dock i.run::after{content:"";position:absolute;left:50%;bottom:-5px;width:4px;height:3px;border-radius:9px;background:var(--S);transform:translateX(-50%)}
.dock.dot-sq i.run::after{border-radius:0;width:4px;height:4px}.dock.dot-dash i.run::after{width:14px;height:2px;background:var(--P)}
.dock.dot-seg i.run::after{width:70%;height:2px}.dock.dot-metro i.run::after{width:100%;height:3px;border-radius:0;bottom:-7px}
.dock.left,.dock.right{flex-direction:column;--is:20px;gap:5px;padding:5px;top:50%;bottom:auto;transform:translateY(-50%)}.dock.left{left:8px}.dock.right{left:auto;right:8px}
.dock.left i.run::after,.dock.right i.run::after{left:-5px;top:50%;bottom:auto;transform:translateY(-50%);width:3px;height:6px}
.dock.right i.run::after{left:auto;right:-5px}
.dock.edge{top:0;bottom:0;transform:none;border-radius:0;justify-content:center}.dock.edge.left{left:0}.dock.edge.right{right:0}
.dock.top{top:20px;bottom:auto}
.dock[style*="left:0"]{transform:none}
/* menu (base, then each style from gnome/parts.sh) */
.k-menu .m{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);min-width:210px;font-size:12.5px;color:var(--T);animation:mi .25s ease-out}
@keyframes mi{from{opacity:0;transform:translate(-50%,-46%) scale(.96)}}
.m .mi{display:flex;justify-content:space-between;align-items:center;cursor:default}
.m .mi kbd{font:inherit;font-size:11px;opacity:.5}.m .mi.dis{opacity:.4}
.m .sep{height:1px;margin:4px 8px;background:#ffffff14}
@@MENUCSS

/* files window */
.k-files .stage,.k-quick .stage{height:auto;padding:14px}
.fw{display:flex;height:250px;border-radius:12px;overflow:hidden;font-size:11.5px;background:var(--B);color:var(--T);box-shadow:0 10px 30px #0008;border:1px solid color-mix(in srgb,var(--T) 10%,transparent)}
.fw .side{width:118px;padding:8px 0;background:color-mix(in srgb,var(--B),var(--T) 5%)}
.fw .sh{font-weight:700;padding:2px 12px 8px;display:flex;gap:8px;align-items:center}
.fw .row{display:flex;gap:7px;align-items:center;padding:5px 10px;margin:1px 6px;border-radius:7px}
.fw .row i{width:10px;height:10px;border-radius:3px;background:color-mix(in srgb,var(--T) 55%,transparent)}
.fw .main{flex:1;display:flex;flex-direction:column}
.fw .hb{display:flex;justify-content:space-between;align-items:center;padding:7px 10px;border-bottom:1px solid color-mix(in srgb,var(--T) 8%,transparent)}
.fw .path{padding:3px 10px;border-radius:8px;background:color-mix(in srgb,var(--T) 7%,transparent)}
.fw .grid2{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;padding:10px}
.fw .tile{display:flex;flex-direction:column;align-items:center;gap:4px;padding:6px;border-radius:12px}
.fw .fold{width:40px;height:30px;border-radius:5px;background:linear-gradient(color-mix(in srgb,var(--P) 50%,#fff 10%),color-mix(in srgb,var(--P) 30%,var(--B)));box-shadow:inset 0 2px #fff4}
.fw .ctl{display:flex;gap:5px}.fw .ctl b{width:11px;height:11px;border-radius:9px;background:color-mix(in srgb,var(--T) 25%,transparent)}
.fs-mac .ctl b.c{background:#ff5f57}.fs-mac .ctl b.mi{background:#febc2e}.fs-mac .ctl b.ma{background:#28c840}
.fs-mac .row i{background:var(--P)}.fs-mac .row.sel{background:color-mix(in srgb,var(--T) 12%,transparent)}
.fs-mac .tile.sel{background:color-mix(in srgb,var(--T) 10%,transparent)}.fs-mac .tile.sel span{background:var(--P);color:var(--H);border-radius:5px;padding:0 5px}
.fs-glass .side{background:linear-gradient(color-mix(in srgb,var(--P) 14%,var(--B)),var(--B) 70%)}.fs-glass .row.sel{background:color-mix(in srgb,var(--P) 20%,transparent);box-shadow:inset 3px 0 var(--P)}
.fs-glass .tile.sel{background:color-mix(in srgb,var(--P) 22%,transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--P) 50%,transparent)}
.fs-card .main{background:color-mix(in srgb,var(--B),var(--T) 3%);margin:0 8px 8px 0;border-radius:14px;box-shadow:0 2px 10px #0004}
.fs-card .row.sel{background:var(--P);color:var(--H)}.fs-card .tile.sel{background:color-mix(in srgb,var(--P) 25%,transparent)}
.fs-island .side{background:transparent;padding:6px}.fs-island .side{box-shadow:none}
.fs-island .side{position:relative}.fs-island .side::before{content:"";position:absolute;inset:6px;border-radius:16px;background:color-mix(in srgb,var(--B),var(--T) 7%);box-shadow:0 4px 14px #0005;z-index:0}
.fs-island .side>*{position:relative;z-index:1}.fs-island .row{border-radius:99px}.fs-island .row.sel{background:var(--P);color:var(--H)}.fs-island .tile{border-radius:16px}.fs-island .tile.sel{background:color-mix(in srgb,var(--P) 22%,transparent)}
.fs-neon .row.sel{color:var(--S);box-shadow:inset 0 0 0 1px var(--P),0 0 10px color-mix(in srgb,var(--P) 50%,transparent)}
.fs-neon .tile.sel{box-shadow:inset 0 0 0 1px var(--P),0 0 12px color-mix(in srgb,var(--P) 55%,transparent)}.fs-neon .hb{border-color:color-mix(in srgb,var(--P) 50%,transparent)}
.fs-minimal .side{background:var(--B)}.fs-minimal .row.sel{color:var(--S);font-weight:700}.fs-minimal .tile.sel span{color:var(--S)}.fs-minimal .hb{border:0}
.fs-compact{font-size:10px}.fs-compact .row{padding:3px 8px}.fs-compact .row.sel{background:color-mix(in srgb,var(--P) 25%,transparent)}
.fs-compact .grid2{grid-template-columns:repeat(6,1fr)}.fs-compact .fold{width:30px;height:22px}.fs-compact .tile.sel{background:color-mix(in srgb,var(--P) 25%,transparent)}
.fs-roomy{font-size:12.5px}.fs-roomy .row{padding:8px 12px;border-radius:12px}.fs-roomy .row.sel{background:var(--P);color:var(--H)}
.fs-roomy .grid2{grid-template-columns:repeat(3,1fr);gap:10px}.fs-roomy .fold{width:52px;height:40px}.fs-roomy .tile.sel{background:color-mix(in srgb,var(--P) 22%,transparent)}.fs-roomy .tile:nth-child(n+7){display:none}
/* quick settings */
.qs{max-width:330px;margin:auto;padding:14px;border-radius:26px;background:color-mix(in srgb,var(--B) 94%,transparent);border:1px solid color-mix(in srgb,var(--T) 8%,transparent);box-shadow:0 12px 36px #0007;color:var(--T);font-size:12px}
.qtop{display:flex;gap:8px;margin-bottom:12px}.qtop span{flex:1}.qtop i{font-style:normal;width:34px;height:34px;border-radius:99px;display:grid;place-items:center;background:color-mix(in srgb,var(--T) 7%,transparent)}
.qsl{display:flex;gap:10px;align-items:center;margin-bottom:12px}.qsl .bar{flex:1;height:6px;border-radius:9px;background:color-mix(in srgb,var(--T) 12%,transparent);position:relative}
.qsl .bar div{width:60%;height:100%;border-radius:9px;background:var(--P);position:relative}.qsl .bar div::after{content:"";position:absolute;right:-8px;top:-6px;width:16px;height:16px;border-radius:99px;background:var(--T);box-shadow:0 0 0 2px var(--P)}
.qgrid{display:grid;grid-template-columns:1fr 1fr;gap:9px}.qt{border-radius:16px;padding:10px 12px;min-height:44px;background:color-mix(in srgb,var(--T) 6%,transparent);display:flex;flex-direction:column;justify-content:center}
.qt small{opacity:.75}.qt.on{background:var(--P);color:var(--H);box-shadow:0 4px 14px color-mix(in srgb,var(--P) 35%,transparent)}

.qs-pill .qt{border-radius:99px;padding-left:16px}.qs-pill{border-radius:30px}
.qs-square,.qs-square .qt,.qs-square .qtop i{border-radius:4px}.qs-square .qgrid{gap:6px}
.qs-card .qt{box-shadow:0 3px 8px var(--shade);border:1px solid color-mix(in srgb,var(--T) 8%,transparent)}
.qs-neon{border-radius:12px;border-color:color-mix(in srgb,var(--P) 60%,transparent);box-shadow:0 0 24px color-mix(in srgb,var(--P) 30%,transparent)}
.qs-neon .qt{border-radius:8px}.qs-neon .qt.on{background:color-mix(in srgb,var(--P) 12%,transparent);color:var(--P);border:1px solid var(--P);box-shadow:0 0 12px color-mix(in srgb,var(--P) 40%,transparent)}
.qs-outline .qt,.qs-outline .qtop i{background:transparent;border:1px solid color-mix(in srgb,var(--T) 12%,transparent)}.qs-outline .qt.on{background:transparent;color:var(--P);border:2px solid var(--P);box-shadow:none}
.qs-aurora{background:linear-gradient(color-mix(in srgb,var(--B) 94%,transparent),color-mix(in srgb,var(--P) 18%,var(--B)))}.qs-aurora .qt{border-radius:18px}.qs-aurora .qt.on{background:linear-gradient(90deg,var(--P),color-mix(in srgb,var(--P) 55%,transparent))}
.qs-ios{border-radius:34px;padding:18px}.qs-ios .qt{border-radius:24px;min-height:56px}.qs-ios .qtop i{width:42px;height:42px}.qs-ios .qt.on{box-shadow:none}
.qs-material .qt{border-radius:99px;background:color-mix(in srgb,var(--P) 10%,transparent);padding-left:16px}.qs-material .qt.on{box-shadow:none}
.qs-minimal .qt,.qs-minimal .qtop i{background:transparent}.qs-minimal .qt.on{background:transparent;color:var(--P);box-shadow:none}
.qs-filled{background:color-mix(in srgb,var(--P) 8%,var(--B))}.qs-filled .qt,.qs-filled .qtop i{background:color-mix(in srgb,var(--P) 16%,transparent)}
.qs-compact{padding:10px;border-radius:18px;font-size:11px}.qs-compact .qt{min-height:32px;border-radius:10px;padding:6px 10px}.qs-compact .qgrid{gap:6px}
.qs-large{padding:20px;border-radius:32px;font-size:13.5px}.qs-large .qt{min-height:60px;border-radius:20px}.qs-large .qgrid{gap:14px}
.qs-underline .qt{border-radius:10px}.qs-underline .qt.on{background:color-mix(in srgb,var(--T) 11%,transparent);color:var(--T);box-shadow:inset 0 -3px var(--P)}
.qs-material .qt.on,.qs-filled .qt.on{background:var(--P);color:var(--H)}
/* terminal */
.k-term .stage{height:auto;background:var(--B);padding:0}
pre.term{margin:0;padding:16px 14px;min-height:96px;font:12.5px/1.5 "JetBrainsMono Nerd Font Mono","JetBrainsMono Nerd Font",monospace;color:var(--T);white-space:pre;overflow:hidden;position:relative}
pre.term .rp{position:absolute;right:14px;bottom:16px}pre.term .cur{color:var(--P)}
</style></head><body>
<header class="top"><h1>Skaynex <em>styles</em> · @@NAME</h1>
<nav><a href="index.html">← Skaynex</a><a href="@@OTHER" style="color:var(--P);font-weight:600">@@OTHERLABEL</a><a href="#bar">Bar</a><a href="#dock">Dock</a><a href="#menu">Menu</a><a href="#cursor">Cursor</a><a href="#bg">Wallpaper</a><a href="#files">Files</a><a href="#quick">Quick settings</a><a href="#term">Terminal</a></nav>
<div id="sel">Click cards → your picks become one command here</div></header>
<main>@@SECTIONS</main>
<script>
// The resting row shows the hover look until the pointer enters the menu.
document.querySelectorAll('.k-menu .m').forEach(m=>m.addEventListener('mouseenter',()=>m.querySelectorAll('.hov').forEach(h=>h.classList.remove('hov'))));
// selection → one command line
const pick={};
document.querySelectorAll('.card').forEach(c=>c.addEventListener('click',()=>{
  const cmd=c.dataset.cmd, kind=cmd.split(' ')[1];
  document.querySelectorAll(`.card[data-cmd^="skaynex ${kind} "]`).forEach(x=>x.classList.remove('on'));
  c.classList.add('on'); pick[kind]=cmd;
  const line=Object.values(pick).join(' && ');
  document.getElementById('sel').innerHTML='<b>Command:</b> '+line+' <small>(copied)</small>';
  navigator.clipboard?.writeText(line).catch(()=>{});
}));
</script></body></html>
"""

if __name__ == "__main__":
    main(day=False)
    main(day=True)
