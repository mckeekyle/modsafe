"""Essential mods lists (data/mods/<slug>.json) and install guides (data/guides/<slug>.md).

Curated by hand; we only ever link to official download pages (Nexus, GitHub, Thunderstore, Modrinth,
flightsim.to, official sites) and never host files. Compat badges are derived from our framework data.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODS_DIR = ROOT / "data" / "mods"
GUIDES_DIR = ROOT / "data" / "guides"
ALLOWED_HOSTS = ("www.nexusmods.com", "nexusmods.com", "github.com", "thunderstore.io", "modrinth.com", "flightsim.to",
                 "smapi.io", "skse.silverlock.org", "fsuipc.com", "www.fsuipc.com", "navigraph.com", "www.navigraph.com",
                 "flybywiresim.com", "docs.flybywiresim.com", "www.flightsimulator.com", "flightsimulator.com", "volanta.app", "fslivetrafficliveries.com",
                 "vpilot.rosscarlson.dev", "headwindsim.net", "www.mobiflight.com", "mod.io", "prismlauncher.org", "www.overwolf.com",
                 "ficsit.app", "steamcommunity.com", "pwmodding.wiki", "www.gta5-mods.com", "openiv.com")
# Severity order for the "worst required framework" compat badge.
RANK = ["Breakage reported", "Not ported yet", "Just patched, wait", "No data", "Check manually", "Likely safe", "Safe",
        "Not affected by patches"]


def load_mods(slug: str) -> dict | None:
    p = MODS_DIR / f"{slug}.json"
    return json.loads(p.read_text()) if p.exists() else None


def load_guide(slug: str) -> str | None:
    p = GUIDES_DIR / f"{slug}.md"
    return p.read_text() if p.exists() else None


def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"\[(.+?)\]\(((?:https?://|/)[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return re.sub(r"(?<![\w*])\*([^\s*][^*<>]*?)\*(?![\w*])", r"<em>\1</em>", s)


def md_to_html(md: str) -> str:
    """Tiny Markdown subset (headings, paragraphs, -/1. lists, bold, code, links): no build dependency."""
    out, lst = [], None
    for line in md.splitlines():
        m_ul, m_ol, m_h = re.match(r"^- (.*)", line), re.match(r"^\d+\. (.*)", line), re.match(r"^(#{1,3}) (.*)", line)
        kind = "ul" if m_ul else "ol" if m_ol else None
        if lst and kind != lst:
            out.append(f"</{lst}>")
            lst = None
        if m_h:
            lvl = len(m_h.group(1)) + 1  # page already has an h1
            slugid = re.sub(r"[^a-z0-9]+", "-", m_h.group(2).lower()).strip("-")
            out.append(f'<h{lvl} id="{slugid}">{_inline(m_h.group(2))}</h{lvl}>')
        elif kind:
            if not lst:
                out.append(f"<{kind}>")
                lst = kind
            out.append(f"<li>{_inline((m_ul or m_ol).group(1))}</li>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
    if lst:
        out.append(f"</{lst}>")
    return "\n".join(out)


def md_plain(t: str) -> str:
    """Markdown inline -> plain text (for JSON-LD and meta text): keep link text, drop **, ` and URLs."""
    return re.sub(r"\*\*|`|(?<![\w*])\*(?=[^\s*])|(?<=[^\s*])\*(?![\w*])", "", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t))


def guide_parts(md: str) -> dict:
    """Split guide into title, intro and the ordered '## Steps' list (for HowTo JSON-LD)."""
    title = re.search(r"^# (.+)$", md, re.M).group(1)
    body = re.sub(r"^# .+\n", "", md, count=1, flags=re.M)
    steps_block = re.search(r"^## Steps\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    steps = []
    for line in (steps_block.group(1) if steps_block else "").splitlines():
        m = re.match(r"^\d+\. \*\*(.+?)\*\*\s*(.*)", line)
        if m:
            steps.append({"name": md_plain(m.group(1)).rstrip("."), "text": md_plain(m.group(2))})
    intro = body.strip().split("\n\n")[0]
    return {"title": title, "body": body, "steps": steps, "intro": md_plain(intro)}


# Hand-checked player reports for one exact game version (mods JSON "build_check"), and the badge each one gets.
CHECK_STATUS = {"works": "Likely safe", "mixed": "Check manually", "broken": "Breakage reported"}


def build_check(mod: dict, game_data: dict) -> dict | None:
    """The mod's hand-check, only while the game is still on the version it was made for."""
    c = mod.get("build_check")
    version = ((game_data.get("game") or {}).get("latest_patch") or {}).get("version")
    return c if c and version and c.get("build") == version and c.get("status") in CHECK_STATUS else None


# What a published build for the exact game version says about a mod (Minecraft; update.py looks each one up on Modrinth).
BUILD_STATUS = {"release": ("Safe", "Has a release build for {v} on Modrinth."),
                "beta": ("Likely safe", "Only a beta or alpha build for {v} is on Modrinth."),
                "none": ("Not ported yet", "No build for {v} on Modrinth yet.")}


def _and(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _rank(status: str) -> int:
    return RANK.index(status) if status in RANK else 0


def compat(mod: dict, game_data: dict, mods: dict | None = None) -> tuple[str, str]:
    """(status, explanation) from our framework data: the mod's own status if it is a tracked framework,
    else the worst status among the frameworks it requires (untracked ones count as 'Check manually'),
    else 'Check manually'. A framework that supports the patch doesn't prove that a mod built on it works, so an
    inherited status is never better than 'Likely safe'. With `mods` (the whole list), a hand-check on a mod this one
    requires counts too."""
    c = build_check(mod, game_data)
    if c:
        return CHECK_STATUS[c["status"]], c["text"]
    fws = {f["id"]: f for f in game_data.get("frameworks", [])}
    if mod.get("framework_id") in fws:
        f = fws[mod["framework_id"]]
        if not f.get("tracked", True):
            return f["status"], "Not tracked automatically (no public release feed); check its mod page after a patch."
        return f["status"], f"Tracked framework: {f['status']} for the latest patch."
    # Version-agnostic loaders (e.g. BepInExPack) say nothing about whether the mod itself survived a patch.
    # Untracked requirements (e.g. Address Library, Nexus-only) count as "Check manually": a mod is only as
    # verified as its least-verified dependency, so it can't be "Safe" while one of them is unchecked.
    req = [fws[r] if fws[r].get("tracked", True) else {**fws[r], "status": "Check manually"}
           for r in mod.get("requires", []) if r in fws and fws[r]["status"] != "Not affected by patches"]
    for r in (mods or {}).get("mods", []):
        rc = build_check(r, game_data) if r["id"] in mod.get("requires", []) and r["id"] not in fws else None
        if rc:
            req.append({"short": r["name"], "status": CHECK_STATUS[rc["status"]]})
    own = (game_data.get("mod_builds") or {}).get(mod.get("id"))
    if own in BUILD_STATUS:
        st, why = BUILD_STATUS[own]
        why = why.format(v=game_data["game"]["latest_patch"]["label"])
        worst = min(req, key=lambda f: _rank(f["status"]), default=None)
        if worst and _rank(worst["status"]) < _rank(st):
            return worst["status"], f"{why} But it needs {worst['short']} ({worst['status']})."
        return st, why
    if not req:
        return "Check manually", "Doesn't depend on a tracked framework; check its page after big patches."
    worst = min(req, key=lambda f: _rank(f["status"]))
    if worst["status"] == "Safe":
        return "Likely safe", (f"{_and([f['short'] for f in req])} {'supports' if len(req) == 1 else 'support'} the latest patch. "
                               "That doesn't prove this mod works on it too, so check its page.")
    return worst["status"], "Needs " + ", ".join(f["short"] for f in req) + f"; weakest link: {worst['short']} ({worst['status']})."
