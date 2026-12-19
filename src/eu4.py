"""/guides/eu4-mods/: a one-time guide to Europa Universalis IV mods that work on its final patch. EU4 isn't a tracked
game (its Steam build hasn't changed since October 2024), so there's no verdict. Data: data/manual/eu4-mods.json."""
from __future__ import annotations

import json
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "manual" / "eu4-mods.json"
PATH = "/guides/eu4-mods/"
H1 = "EU4 mods that work on 1.37.5"


def esc(s: object) -> str:
    return escape(str(s), quote=True)


def load() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def fmt(d: str) -> str:
    x = date.fromisoformat(d)
    return f"{x:%b} {x.day}, {x.year}"


def mods(d: dict) -> list[dict]:
    return [m for g in d["groups"] for m in g["mods"]]


def workshop_url(mod_id: str) -> str:
    return f"https://steamcommunity.com/sharedfiles/filedetails/?id={mod_id}"


def title(d: dict) -> str:
    return f"EU4 mods that work in 2026: {len(mods(d))} picks for patch {d['final_patch']['version']}"


def description(d: dict) -> str:
    return (f"{len(mods(d))} Europa Universalis IV mods for {d['final_patch']['version']}, the final patch: Anbennar, Extended Timeline, "
            "MEIOU and more. How to install them, and fixes.")


def claim_badge(m: dict) -> str:
    """What the evidence is, in words: never a ModSafe verdict."""
    if m["claim"] == "updated":
        return '<span class="badge likely">Updated since the final patch</span>'
    return f'<span class="badge ok">Author lists {esc(m["claim"])}</span>'


def card(n: int, m: dict) -> str:
    note = f'<p class="mod-note">{esc(m["note"])}</p>' if m.get("note") else ""
    return f"""<article class="mod-card" id="mod-{esc(m['id'])}">
<div class="mod-top"><span class="mod-n">{n}</span><div><h3>{esc(m['name'])}</h3></div></div>
<p>{esc(m['summary'])}</p>
{note}
<p class="mod-why muted">Last updated {esc(fmt(m['updated']))}. About {m['subscribers'] // 1000:,},000 subscribers.</p>
<div class="mod-foot">{claim_badge(m)}<a class="dl" href="{esc(workshop_url(m['id']))}" rel="noopener external">Steam Workshop ↗</a></div>
</article>"""


def faq(d: dict) -> list[dict]:
    p = d["final_patch"]
    return [
        {"q": "What is the latest version of EU4?",
         "a": f"{p['version']}. Steam's public build hasn't changed since {fmt(p['date'])} (checked {fmt(d['verified'])})."},
        {"q": "Will an EU4 update break my mods?",
         "a": "It's unlikely. There has been no update since October 2024, and Europa Universalis V is now out. Individual mods still get "
              "their own updates, and those can break a save, so finish a campaign before updating a big mod if you can."},
        {"q": "Do EU4 mods disable achievements?",
         "a": "Mods that change gameplay do. Paradox says you can play Ironman with any mods, but achievements only unlock in an unmodified "
              "game. Some interface and graphics mods say they're achievement-safe. The new-game screen tells you whether "
              "achievements are available."},
        {"q": "Do EU4 mods work in EU5?",
         "a": "No. They're different games, so you need mods made for EU5. ModSafe tracks EU5 mods at modsafe.app/europa-universalis-v/."},
        {"q": "A mod says it's for an older version. Can I still use it?",
         "a": "Often, yes, if it only changes graphics or music. A gameplay or map mod built for an older version can crash or remove "
              "newer content. The safer option is to run the EU4 version it was made for: Steam offers old versions back to "
              f"{d['oldest_branch']} under Properties > Game Versions & Betas."},
    ]


def body(d: dict, faq_html: str, eu5_badge: str) -> str:
    p, s, n, secs = d["final_patch"], d["sources"], 0, []
    for g in d["groups"]:
        cards = []
        for m in g["mods"]:
            n += 1
            cards.append(card(n, m))
        secs.append(f'<div class="sec-head"><h2 id="{esc(g["id"])}">{esc(g["title"])}</h2></div>\n<p class="muted">{esc(g["intro"])}</p>\n'
                    f'<section class="mod-grid">{"".join(cards)}</section>')
    old = "".join(f'<tr><td><a href="{esc(workshop_url(m["id"]))}" rel="noopener external">{esc(m["name"])}</a></td>'
                  f'<td>{esc(fmt(m["updated"]))}</td><td>{("Its title says " + esc(m["title_version"])) if m.get("title_version") else "See its Workshop page"}</td></tr>'
                  for m in d["outdated"])
    tabs = "".join(f'<a href="#{esc(g["id"])}">{esc(g["title"])}</a>' for g in d["groups"])
    return f"""
<p class="crumbs"><a href="/">Home</a> › <a href="/guides/">Guides</a> › EU4 mods</p>
<section class="page-hero"><h1>{esc(H1)}</h1>
<p class="lede">Europa Universalis IV's last update was {esc(p['version'])} on {esc(fmt(p['date']))}, so mods made for it should keep working.
Here are {n} popular ones that list {esc(p['series'])} support or have been updated since, plus how to install them.</p>
<p class="muted">Checked {esc(fmt(d['verified']))} against each mod's Steam Workshop listing. We haven't play-tested them.</p></section>
<nav class="tabs" aria-label="On this page">{tabs}<a href="#install">Install</a><a href="#fixes">Fixes</a><a href="#outdated">Outdated mods</a><a href="#faq-heading">FAQ</a></nav>
{"".join(secs)}
<div class="sec-head"><h2 id="install">How to install EU4 mods</h2></div>
<article class="panel guide">
<ol>
<li>Close the game and the Paradox Launcher.</li>
<li>Click <strong>Subscribe</strong> on the mod's Steam Workshop page, along with anything listed under its required items, and let Steam finish downloading.</li>
<li>Start EU4 from Steam. In the launcher, open <strong>Playsets</strong> and create a new one.</li>
<li>Add the mod to that playset and switch it on. Subscribed mods aren't added for you.</li>
<li>Make that playset the active one, then press <strong>Play</strong>.</li>
</ol>
<p>Keep a separate playset for each big overhaul, and an empty one for normal achievement runs. Start a new campaign after adding a gameplay mod instead of loading an old save.</p>
</article>
<div class="sec-head"><h2 id="fixes">If a mod doesn't show up or the game crashes</h2></div>
<article class="panel guide">
<ul>
<li><strong>Nothing changed in game:</strong> check that the right playset is active and the mod is switched on inside it.</li>
<li><strong>The game crashes or text is missing:</strong> switch everything off, then turn mods back on one at a time. Two mods that change the same thing are the usual cause.</li>
<li><strong>Mods are missing from the launcher:</strong> Paradox says antivirus or ransomware protection is the usual cause, so allow the game and launcher through it.</li>
<li><strong>Still missing:</strong> Paradox's reset is to unsubscribe from your mods, then delete the <code>mod</code> folder, <code>mods_registry.json</code> and <code>launcher-v2.sqlite</code> from EU4's folder in <code>Documents\\Paradox Interactive</code>, and subscribe again. This also clears your playsets. Don't delete the <code>save games</code> folder.</li>
</ul>
<p class="muted">Source: <a href="{esc(s['launcher'])}" rel="noopener external">Paradox Support: mods or playsets not showing up</a>.</p>
</article>
<div class="sec-head"><h2 id="outdated">Popular mods not updated for {esc(p['series'])}</h2></div>
<section class="panel guide">
<p>These still rank among the most-subscribed, but their last update came before {esc(p['series'])} launched on {esc(fmt(p['series_date']))}. They may crash or misbehave on the current version.</p>
<div class="table-wrap"><table><thead><tr><th>Mod</th><th>Last updated</th><th>EU4 version</th></tr></thead><tbody>{old}</tbody></table></div>
<p>To play one, run the EU4 version it was made for: in Steam, right-click EU4 → <strong>Properties → Game Versions &amp; Betas</strong> and pick it from the list, which goes back to {esc(d['oldest_branch'])}. Saves from a newer version may not load.</p>
</section>
<div class="sec-head"><h2 id="eu5">Playing EU5 too?</h2></div>
<section class="panel"><p><a href="/europa-universalis-v/">Europa Universalis V</a> {eu5_badge} still gets regular patches that can break mods. ModSafe checks it every few hours: <a href="/europa-universalis-v/">is it safe to update?</a> · <a href="/europa-universalis-v/mods/">essential EU5 mods</a></p></section>
<div class="sec-head"><h2 id="faq-heading">EU4 mods FAQ</h2></div>
<section class="faq-list" aria-labelledby="faq-heading">{faq_html}</section>
<p class="disclaimer">Sources: each mod's Steam Workshop listing, <a href="{esc(p['source'])}" rel="noopener external">Steam's public app info for EU4</a>, <a href="{esc(s['achievements'])}" rel="noopener external">Paradox's developer diary on Ironman and achievements</a>. ModSafe isn't affiliated with Paradox Interactive.</p>
<section class="links" aria-label="Related pages"><a href="/guides/">📚 All guides</a> <a href="/europa-universalis-v/">🎮 EU5 mod status</a> <a href="/games/">🎮 All games</a></section>
"""
