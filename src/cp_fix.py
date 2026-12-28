"""/guides/cyberpunk-2077-mods-not-working/: how to repair a broken Cyberpunk 2077 mod setup after a patch.
Tool versions and statuses are live (data/games/cyberpunk-2077.json); patch-specific facts are hand-checked in
data/manual/cyberpunk-fix.json and are hidden, with a notice, once a newer patch is out."""
from __future__ import annotations

import json
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "manual" / "cyberpunk-fix.json"
SLUG = "cyberpunk-2077"
PATH = "/guides/cyberpunk-2077-mods-not-working/"
LINK_TEXT = "Fix Cyberpunk mods after a patch"


def esc(s: object) -> str:
    return escape(str(s), quote=True)


def load() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def fmt(d: str) -> str:
    x = date.fromisoformat(d[:10])
    return f"{x:%b} {x.day}, {x.year}"


def is_current(d: dict, game_data: dict) -> bool:
    """True while the live patch is the one the hand-checked facts are about."""
    return str(game_data["game"]["latest_patch"].get("version")) == d["patch"]


def h1(d: dict, game_data: dict) -> str:
    return (f"Cyberpunk 2077 mods not working after {d['patch']}? How to fix them" if is_current(d, game_data)
            else "Cyberpunk 2077 mods not working after a patch? How to fix them")


def description(d: dict, game_data: dict) -> str:
    when = f"Patch {d['patch']}" if is_current(d, game_data) else "a patch"
    return (f"Cyberpunk 2077 crashing or ignoring mods after {when}? Update the six core tools in order, clear the script cache, "
            "find the broken mod, or roll back.")


def frameworks(d: dict, game_data: dict) -> list[dict]:
    by = {f["id"]: f for f in game_data["frameworks"]}
    return [by[i] for i in d["order"] if i in by]


def faq(d: dict, game_data: dict) -> list[dict]:
    out = []
    if is_current(d, game_data):
        out.append({"q": f"Why did Patch {d['patch']} break my Cyberpunk 2077 mods?",
                    "a": f"RED4ext, which most big mods depend on, hooks into the game's code, and Patch {d['patch']} changed that code. "
                         "RED4ext 1.31.1 and older can't start on it, so every mod that needs RED4ext stops too. "
                         "Support arrived in RED4ext 1.32.0 on Dec 14, 2026."})
    out += [
        {"q": "Does reinstalling Cyberpunk 2077 remove mods?",
         "a": "No. Reinstalling through Steam, GOG or Epic leaves mod files behind. Turn mods off in your mod manager, or move the mod "
              "folders out of the game folder, then verify the game files."},
        {"q": "Will removing mods break my save?",
         "a": "It can. Some mods store data in the save, including New Game Plus - Native and weather mods with custom weather, and the "
              "save may crash until they're back. Copy your saves before you change anything."},
        {"q": "Can I go back to an older Cyberpunk 2077 patch?",
         "a": "On Steam and GOG, yes. Steam lists old versions under Properties > Game Versions & Betas, and GOG Galaxy has a version "
              "picker under Manage installation > Configure. The Epic launcher has no rollback option."},
        {"q": "Do I still need cybercmd?",
         "a": "No. RED4ext has included what it did since version 1.13, and the modding wiki says the two can't be used together. Uninstall cybercmd."},
    ]
    return out


def _src(d: dict, key: str, text: str) -> str:
    return f'<a href="{esc(d["sources"][key])}" rel="noopener external">{esc(text)}</a>'


def _tools_table(d: dict, game_data: dict, badge, tag, current: bool) -> str:
    rows = []
    for n, f in enumerate(frameworks(d, game_data), 1):
        first = d["first_support"].get(f["id"])
        need = (f'<br><span class="muted">{esc(d["patch"])} needs {esc(first.lstrip("v"))}+</span>' if first
                else f'<br><span class="muted">{esc(d["patch"])} not mentioned</span>') if current else ""
        rows.append(f'<tr><td>{n}. <a href="{esc(f.get("release_url") or f["url"])}" rel="noopener external">{esc(f["name"])}</a></td>'
                    f'<td><code>{esc(tag(f.get("release_tag")))}</code><br><span class="muted">{esc(fmt(f["release_published_at"])) if f.get("release_published_at") else ""}</span>{need}</td>'
                    f'<td>{badge(f["status"])}</td></tr>')
    return ('<div class="table-wrap"><table><thead><tr><th>Tool</th><th>Newest version</th><th>Status</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def _known(d: dict) -> str:
    p = esc(d["patch"])
    return f"""<div class="sec-head"><h2 id="known">Known problems on {p}</h2></div>
<article class="panel guide">
<p class="muted">Checked {esc(fmt(d['verified']))}. These come from the tools' own bug trackers.</p>
<h3>"Could not attach the hook for init scripts. Detour error code: 6"</h3>
<p>That's an old RED4ext on the new patch. Version 1.31.1 fails this way on {p}. Update to 1.32.2 or newer. Source: {_src(d, "red4ext_251", "RED4ext issue #171")}.</p>
<h3>The game runs, but redscript mods do nothing</h3>
<p>If you use REDmod or the in-game mod.io mods, RED4ext 1.32.1 could skip redscript mods without showing an error. Version 1.32.2 (Dec 19) fixes it, and a player who reported it says it now works. Version 1.32.3 (Dec 20) fixes a script-loading problem for people who don't have redscript installed, so get the newest one. Sources: {_src(d, "red4ext_1322", "RED4ext 1.32.2 release notes")}, {_src(d, "red4ext_1323", "1.32.3 release notes")}, {_src(d, "red4ext_redmod", "issue #176")}.</p>
<h3>Crash at the main menu with Cyber Engine Tweaks and mod.io mods</h3>
<p>This one is still open, and three players have reported crashes like it. One player's game crashed about 70 to 80 seconds after launch when mod.io mods were on. Two others on CET 1.39.2 crash at the main menu or after pressing Continue. The developer thinks mixing mod.io mods with other mods is the likely cause. CET 1.40.0, released on Dec 28, includes a change that improves mod.io support, so update to it first. Nobody in those reports has said yet whether it helps. If you still crash, turn off your mod.io mods in the game's Mods menu. Sources: {_src(d, "cet_1400", "CET 1.40.0")}, {_src(d, "cet_modio", "CET issue #1098")}, {_src(d, "cet_crash2", "#1106")}, {_src(d, "cet_crash3", "#1108")}, {_src(d, "cet_modio_pr", "merged change #1116")}.</p>
<h3>Crash on launch with only Cyber Engine Tweaks installed, on a newer Intel PC</h3>
<p>Two players traced this to Intel's Binary Optimization Tool. Turning it off for Cyberpunk in the Intel Application Optimization app (Advanced Mode) fixed it for both. Sources: {_src(d, "cet_ibot", "CET issue #1110")}, {_src(d, "cet_ibot2", "#1112")}.</p>
<h3>The tools are current, but one mod still says it's incompatible</h3>
<p>Mods that include their own RED4ext plugin have to be updated by their author for {p}. Reinstalling RED4ext won't help. Update that mod, or remove it until its author does. Source: {_src(d, "red4ext_plugins", "RED4ext issue #178")}.</p>
<h3>Which redscript version should I use?</h3>
<p>Start with the newest, 1.0.6 (Dec 25). It fixes several script-compiling bugs, but its notes don't mention {p}. One player said the version before it, 1.0.5, fails on {p} while 1.0.4 works. The developer hasn't confirmed that, and we found no report yet on whether 1.0.6 changes it. Try 1.0.4 only if scripts still won't compile after step 4. Sources: {_src(d, "redscript_106", "redscript 1.0.6 release notes")}, {_src(d, "redscript_251", "issue #236")}.</p>
</article>"""


def _rollback(d: dict, branches: list[dict], current: bool) -> str:
    prev = next((b for b in branches if b["label"] == f"Patch {d['previous']}"), None)
    steam = "pick the version you want"
    extra = ""
    if current and prev:
        steam = f'pick <code>{esc(prev["branch"])}</code> (Patch {esc(d["previous"])})'
        names = {"red4ext": "RED4ext", "cet": "CET", "archive-xl": "ArchiveXL", "tweak-xl": "TweakXL", "codeware": "Codeware"}
        olds = ", ".join(f"{names[k]} {v.lstrip('v')}" for k, v in d["last_for_previous"].items())
        extra = (f"<p><strong>Use the older tools too.</strong> RED4ext 1.32.0 and newer won't run on Patch {esc(d['previous'])}. "
                 f"The last releases before {esc(d['patch'])} support were {esc(olds)}. "
                 f'Source: {_src(d, "red4ext_1320", "RED4ext 1.32.0 release notes")} and each tool\'s GitHub releases.</p>')
    return f"""<div class="sec-head"><h2 id="rollback">If you'd rather go back a patch</h2></div>
<article class="panel guide">
<p>Use this if a mod you can't play without hasn't been updated yet. Copy your saves first, because a save made on a newer patch may not load on an older one.</p>
<ul>
<li><strong>Steam:</strong> right-click the game → <strong>Properties → Game Versions &amp; Betas</strong> and {steam}.</li>
<li><strong>GOG Galaxy:</strong> open the settings button next to Play → <strong>Manage installation → Configure</strong>, turn off automatic updates and choose the version.</li>
<li><strong>Epic:</strong> there's no way to go back in the launcher. Turn mods off until they're updated.</li>
</ul>
{extra}
<p class="muted">Source: {_src(d, "downgrade", "REDmodding wiki: downgrading and preventing updates")}. To avoid this next time, see <a href="/guides/stop-steam-auto-updates/">how to stop Steam auto-updating a game</a>.</p>
</article>"""


def body(d: dict, game_data: dict, faq_html: str, badge, tag, branches: list[dict]) -> str:
    current = is_current(d, game_data)
    label = game_data["game"]["latest_patch"]["label"]
    p = d["patch"]
    if current:
        lede = (f"Patch {p} (released {fmt(d['patch_date'])}) stopped RED4ext from starting, and most big mods need it. Versions made "
                "for the patch are out now. Update the core tools first, then look for a broken mod.")
        notice = ""
    else:
        lede = "Most crashes after a patch come from outdated core tools. Update those first, then look for a broken mod."
        notice = (f'<p class="note"><strong>{esc(label)} is newer than this guide\'s last check (Patch {esc(p)}).</strong> The steps still apply, '
                  f'but the tools may not support it yet. <a href="/{SLUG}/">See the live status</a> before you update.</p>')
    known_tab = '<a href="#known">Known problems</a>' if current else ""
    return f"""
<p class="crumbs"><a href="/">Home</a> › <a href="/guides/">Guides</a> › Fix Cyberpunk mods</p>
<section class="page-hero"><h1>{esc(h1(d, game_data))}</h1>
<p class="lede">{esc(lede)}</p>
<p class="muted">For the PC version. Steps and known problems checked {esc(fmt(d['verified']))}; the versions in the table update on their own.</p>{notice}</section>
<nav class="tabs" aria-label="On this page"><a href="#versions">Versions</a><a href="#steps">Fix it</a>{known_tab}<a href="#logs">Log files</a><a href="#rollback">Go back a patch</a><a href="#faq-heading">FAQ</a></nav>
<div class="sec-head"><h2 id="versions">The versions you need</h2><a href="/{SLUG}/">Live status →</a></div>
<section class="panel guide">
<p>Install them in this order. Cyber Engine Tweaks, ArchiveXL, TweakXL and Codeware all need RED4ext.</p>
{_tools_table(d, game_data, badge, tag, current)}
<p class="muted">You only need the tools your mods ask for. Get them from their GitHub or Nexus Mods pages, not from re-upload sites.</p>
</section>
<div class="sec-head"><h2 id="steps">Fix it step by step</h2></div>
<article class="panel guide">
<p>Start the game after each step, and stop when it works.</p>
<h3>1. Back up your saves</h3>
<p>Copy the folder <code>Saved Games\\CD Projekt Red\\Cyberpunk 2077</code> from your Windows user folder to somewhere safe.</p>
<h3>2. Update the core tools</h3>
<p>Download a fresh copy of each tool you use from the table above, even if you think you have it, and let it replace the old one. In Vortex, deploy your mods afterwards. If you have <strong>cybercmd</strong>, remove it, because it can't be used alongside RED4ext.</p>
<h3>3. Test with only the core tools</h3>
<p>Turn off every other mod and start the game.</p>
<ul>
<li><strong>It works:</strong> one of your other mods is the problem. Go to step 5.</li>
<li><strong>It still fails:</strong> go to step 4.</li>
</ul>
<h3>4. Clear the script cache and repair the game</h3>
<ol>
<li>In the game's install folder, open <code>r6</code> and delete the whole <code>cache</code> folder. The next step restores the game's own files.</li>
<li>Verify the game files. On Steam: <strong>Properties → Installed Files → Verify integrity of game files</strong>. On GOG and Epic it's under <strong>Manage installation</strong> or <strong>Manage</strong>.</li>
<li>Install redscript again.</li>
</ol>
<p>If the game still won't start, turn off the core tools as well. If it fails with no mods at all, the problem is the game or the PC, not your mods.</p>
<h3>5. Update your other mods, then find the broken one</h3>
<ol>
<li>Update every mod, and check each one's requirements on its page.</li>
<li>Keep the core tools on (and Virtual Atelier, if you use store mods). Turn off half of the rest and start the game.</li>
<li>If the problem is gone, the broken mod is in the half you turned off. If not, it's in the half still on.</li>
<li>Repeat with that half until one mod is left. Even with hundreds of mods this takes about 10 rounds.</li>
</ol>
<p>Check the broken mod's page for an update or a report from other players. If there isn't a fix, leave it off.</p>
<p class="muted">Sources: {_src(d, "after_update", "REDmodding wiki: after a game update")}, {_src(d, "troubleshooting", "REDmodding wiki: troubleshooting")}.</p>
</article>
{_known(d) if current else ""}
<div class="sec-head"><h2 id="logs">Which log file to check</h2></div>
<article class="panel guide">
<p>The logs often name the mod that failed. Open them in Notepad and look near the bottom for <code>error</code>. All paths start in the game's install folder.</p>
<div class="table-wrap"><table><thead><tr><th>Tool</th><th>Log file</th></tr></thead><tbody>
<tr><td>RED4ext</td><td><code>red4ext\\logs\\</code> (open the newest file)</td></tr>
<tr><td>redscript</td><td><code>r6\\logs\\redscript_rCURRENT.log</code></td></tr>
<tr><td>Cyber Engine Tweaks</td><td><code>bin\\x64\\plugins\\cyber_engine_tweaks\\cyber_engine_tweaks.log</code></td></tr>
<tr><td>ArchiveXL</td><td><code>red4ext\\plugins\\ArchiveXL\\ArchiveXL.log</code></td></tr>
<tr><td>TweakXL</td><td><code>red4ext\\plugins\\TweakXL\\TweakXL.log</code></td></tr>
</tbody></table></div>
<ul>
<li><strong>No RED4ext log at all:</strong> RED4ext isn't installed correctly. Check that its files are in the game folder, not in a folder inside it.</li>
<li><strong>The RED4ext log stops at "Loading plugin from …":</strong> the mod named on that line is crashing. Update it or remove it.</li>
<li><strong>A "compilation failed" pop-up:</strong> start with the mods it lists. Having the same mod installed twice is a common cause, so delete every copy and install it once.</li>
</ul>
<p class="muted">Sources: {_src(d, "logs", "REDmodding wiki: log files")}, {_src(d, "troubleshooting", "REDmodding wiki: troubleshooting")}.</p>
</article>
{_rollback(d, branches, current)}
<div class="sec-head"><h2 id="faq-heading">FAQ</h2></div>
<section class="faq-list" aria-labelledby="faq-heading">{faq_html}</section>
<p class="disclaimer">Compiled from the tools' release notes, their bug trackers and the REDmodding wiki. ModSafe isn't affiliated with CD PROJEKT RED.</p>
<section class="links" aria-label="Related pages"><a href="/{SLUG}/">📊 Cyberpunk status</a> <a href="/{SLUG}/mods/">🧩 Essential mods</a> <a href="/{SLUG}/install/">📘 Install guide</a> <a href="/{SLUG}/history/">📜 Patch history</a> <a href="/guides/">📚 All guides</a></section>
"""
