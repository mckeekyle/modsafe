"""Per-game configuration: Steam app ids, patch-title rules, and tracked frameworks.

Framework `source` kinds:
  github      -> GitHub releases API (repo)
  github_tags -> GitHub tags + tag commit dates (projects that tag but don't publish releases)
  thunderstore-> Thunderstore public package API (namespace/name)
  manual      -> not tracked automatically (e.g. Nexus-only); shown with a link, excluded from verdict
Minecraft uses dedicated loader sources (see update.py).

Flags:
  agnostic=True     -> version-agnostic tool (mod manager, generic loader); shown as "Not affected by patches"
                       and excluded from the verdict. Everything else is patch-sensitive.
  official_page     -> maintainer page listing the supported runtime (silverlock.org) used as support evidence
  issues_repo       -> GitHub repo searched for post-patch breakage reports (defaults to repo)
  no_issue_tracker  -> True when the repo has GitHub issues disabled (never claim 'no breakage reports')
"""

from status_logic import FRAMEWORKS as CP_FRAMEWORKS

GTA_FRAMEWORKS = [
    {"id": "scripthookv", "name": "Script Hook V", "short": "ScriptHookV", "source": "manual_shv",
     "url": "https://www.dev-c.com/gtav/scripthookv/"},
    {"id": "asi-loader", "name": "Ultimate ASI Loader", "short": "ASI Loader", "source": "github",
     "repo": "ThirteenAG/Ultimate-ASI-Loader", "url": "https://github.com/ThirteenAG/Ultimate-ASI-Loader",
     "agnostic": True, "agnostic_note": "Generic DLL/ASI loader used across many games; not tied to a GTA V build."},
]
GTA_NOTE = ("Single-player only. Never use mods in GTA Online: Script Hook V closes the game when you go online, and "
            "modding Online risks a permanent ban.")


def gta_seo(ed: str) -> dict:
    """Search-phrased titles, meta descriptions and H1s for a GTA V edition's status, mods and install pages
    (worded like post-patch searches: "is it safe to update gta v", "gta 5 mods not working after update").
    build.seo_text() fills {checked} ("Hand-checked, last verified Dec 12, 2026" / "Last checked …"), {patch} ("Title Update 1.73" or "build 1.0.1158.16"), {patch_full}, {verdict}, {n},
    {top}, {fw}, {steps} and {errors}. Page URLs don't change."""
    return {
        "status_title": f"Is it safe to update GTA V {ed}? Mod status after {{patch}}",
        "status_h1": f"Is it safe to update GTA V {ed}? Mod status after the latest patch",
        "status_desc": f"GTA 5 {ed} {{patch_full}}: {{verdict}}. Does Script Hook V work after the latest GTA V update? "
                       "{checked}.",
        "mods_title": f"GTA V {ed} mods that work after {{patch}}: {{n}} essentials",
        "mods_h1": f"GTA V {ed} mods: what works after the latest update",
        "mods_desc": f"{{n}} essential GTA 5 {ed} mods, what each needs, and whether they work after {{patch_full}}. "
                     "Install order: {top}…",
        "guide_title": f"How to install GTA V {ed} mods after {{patch}}",
        "guide_h1": f"How to install GTA V {ed} mods after the latest update",
        "guide_desc": f"How to mod GTA 5 {ed} with {{fw}}: {{steps}} steps, install order, {{errors}} common errors with "
                      "sourced fixes, and what to do when a GTA V update breaks your mods.",
    }


# Search-phrased wording for the next most-searched status pages (owner OK'd 2026-11-29, after the GTA V retitle took
# /gta-v-enhanced/mods/ from 0 to 61 search visits a week). Same placeholders as gta_seo; patch_short/patch_full name
# the patch the way players search for it. Baseline: modsafe_ops/traffic/cyberpunk-skyrim-seo-baseline-2026-11-29.json.
CYBERPUNK_SEO = {
    "patch_short": "Patch {version}",
    "status_title": "Is it safe to update Cyberpunk 2077? Mod status after {patch}",
    "status_h1": "Is it safe to update Cyberpunk 2077? Mod status after the latest patch",
    "status_desc": "Cyberpunk 2077 {patch_full}: {verdict}. Do CET, RED4ext, ArchiveXL and TweakXL work after the latest update? "
                   "{checked}.",
    "mods_title": "Cyberpunk 2077 mods that work after {patch}: {n} essentials",
    "mods_h1": "Cyberpunk 2077 mods: what works after the latest update",
    "mods_desc": "{n} essential Cyberpunk 2077 mods, what each needs, and whether they work after {patch_full}. Install order: {top}…",
    "guide_title": "How to install Cyberpunk 2077 mods after {patch}",
    "guide_h1": "How to install Cyberpunk 2077 mods after the latest update",
    "guide_desc": "How to mod Cyberpunk 2077 with {fw}: {steps} steps, install order, {errors} common errors with sourced fixes, "
                  "and what to do when an update breaks your mods.",
}
# Minecraft (owner asked 2026-12-20). Players search by version number ("minecraft 26.4 mods", "fabric 26.4").
# Baseline: modsafe_ops/traffic/minecraft-seo-baseline-2026-12-20.json.
MINECRAFT_SEO = {
    "patch_short": "{version}",
    "patch_full": "Java Edition {version}",
    "status_title": "Is it safe to update Minecraft? Fabric, Forge & mods on {patch}",
    "status_h1": "Is it safe to update Minecraft? Mod loader status for the latest version",
    "status_desc": "Minecraft {patch_full}: {verdict}. Do Fabric, Forge, NeoForge and Sodium support the latest version yet? "
                   "{checked}.",
    "mods_title": "Minecraft mods that work on {patch}: {n} essentials",
    "mods_h1": "Minecraft mods: what works on the latest version",
    "mods_desc": "{n} essential Minecraft mods, which loader each needs, and whether they support {patch_full}. Install order: {top}…",
    "guide_title": "How to install Minecraft mods on {patch} (Java Edition)",
    "guide_h1": "How to install Minecraft mods on the latest version",
    "guide_desc": "How to mod Minecraft Java with {fw}: {steps} steps, install order, {errors} common errors with sourced fixes, "
                  "and what to do when a new version breaks your mods.",
}
SKYRIM_SEO = {
    "patch_short": "{version}",
    "patch_full": "version {version}",
    "status_title": "Is it safe to update Skyrim SE/AE? SKSE & mod status after {patch}",
    "status_h1": "Is it safe to update Skyrim? Mod status after the latest patch",
    "status_desc": "Skyrim SE/AE {patch_full}: {verdict}. Do SKSE, Engine Fixes and Address Library work after the latest "
                   "update? {checked}.",
    "mods_title": "Skyrim SE/AE mods that work after {patch}: {n} essentials",
    "mods_h1": "Skyrim mods: what works after the latest update",
    "mods_desc": "{n} essential Skyrim SE/AE mods, what each needs, and whether they work after {patch_full}. Install order: {top}…",
    "guide_title": "How to install Skyrim SE/AE mods after {patch}",
    "guide_h1": "How to install Skyrim mods after the latest update",
    "guide_desc": "How to mod Skyrim SE/AE with {fw}: {steps} steps, install order, {errors} common errors with sourced fixes, "
                  "and what to do when an update breaks your mods.",
}


GAMES = [
    {
        "slug": "cyberpunk-2077",
        "seo": CYBERPUNK_SEO,
        "genre": "RPG",
        "name": "Cyberpunk 2077",
        "short": "Cyberpunk",
        "developer": "CD PROJEKT RED",
        "steam_appid": 1091500,
        "patch_rule": {
            "include": r"\b(patch|update)\s+\(?v?\d+\.\d+",
            "exclude": r"\b(coming|incoming|revealed|tomorrow|development update|insight|beta|sneak peek|redstreams)\b",
            "version": r"(?:patch|update)\s+\(?v?(\d+\.\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "Patch {v}",
        },
        "frameworks": [dict(fw, source="github") for fw in CP_FRAMEWORKS],
        "wiki": "https://wiki.redmodding.org/cyberpunk-2077-modding",
        "blurb": "Script and native frameworks (CET, RED4ext, redscript, ArchiveXL, TweakXL, Codeware) usually break on every official patch until their authors ship updates.",
    },
    {
        "slug": "skyrim-se",
        "seo": SKYRIM_SEO,
        "genre": "RPG",
        "name": "Skyrim Special Edition",
        "short": "Skyrim SE/AE",
        "developer": "Bethesda Game Studios",
        "steam_appid": 489830,
        "patch_rule": {
            "include": r"\bupdate\s+\d+\.\d+|\d+\.\d+(?:\.\d+)?\s+update",
            "exclude": r"\bbeta\b|upcoming|a look at",
            "version": r"\b(\d+\.\d+(?:\.\d+)?)\b",
            "require_version": True,
            "label": "{v}",
        },
        "frameworks": [
            {"id": "skse64", "name": "Skyrim Script Extender (SKSE64)", "short": "SKSE64", "source": "github_tags",
             "repo": "ianpatt/skse64", "url": "https://skse.silverlock.org/", "official_page": "https://skse.silverlock.org/"},
            {"id": "engine-fixes", "name": "SSE Engine Fixes", "short": "Engine Fixes", "source": "github",
             "repo": "aers/EngineFixesSkyrim64", "url": "https://github.com/aers/EngineFixesSkyrim64"},
            {"id": "papyrus-extender", "name": "powerofthree's Papyrus Extender", "short": "PapyrusExt", "source": "github",
             "repo": "powerof3/PapyrusExtenderSSE", "url": "https://github.com/powerof3/PapyrusExtenderSSE"},
            {"id": "crash-logger", "name": "Crash Logger SSE AE VR", "short": "CrashLogger", "source": "github",
             "repo": "alandtse/CrashLoggerSSE", "url": "https://github.com/alandtse/CrashLoggerSSE"},
            {"id": "address-library", "name": "Address Library for SKSE Plugins", "short": "Address Lib", "source": "manual",
             "url": "https://www.nexusmods.com/skyrimspecialedition/mods/32444",
             "note": "Distributed on Nexus Mods only; ModSafe does not scrape Nexus. Check the mod page."},
        ],
        "wiki": "https://skse.silverlock.org/",
        "blurb": "Every runtime bump breaks SKSE64 and native SKSE plugins (DLLs) until SKSE, Address Library and plugin authors catch up.",
        # Short SE vs AE explainer (Dec 13 review). Sourced: UESP patch history, Bethesda's Anniversary Edition news.
        "explainer": {
            "id": "se-vs-ae",
            "title": "Skyrim SE vs AE: which one do you have?",
            "paras": [
                "Special Edition (SE) is the 2016 64-bit remaster. Anniversary Edition (AE) is the same game plus a bundle "
                "of Creation Club content, sold as a paid upgrade since November 11, 2021.",
                "On that day Bethesda also updated every Steam copy to version 1.6, whether or not you bought the upgrade. "
                "So when a mod page says \u201cAE\u201d it usually means the game version (1.6 and later, now 1.7), not the "
                "upgrade. \u201cSE\u201d files are for 1.5.97, the last version before that update.",
                "SKSE64, Address Library and SKSE plugins (DLL mods) have separate files for 1.5.97 and for 1.6+. Pick the "
                "one matching your game: right-click SkyrimSE.exe, then Properties > Details > Product version. This page "
                "tracks the current Steam version, so if you stay on 1.5.97 new patches don't affect you.",
            ],
            "sources": [("UESP: Special Edition patch history", "https://en.uesp.net/wiki/Skyrim:Special_Edition_Patch"),
                        ("PC Gamer: Skyrim updated to 1.6 with the Anniversary Edition", "https://www.pcgamer.com/bethesda-is-working-on-a-patch-for-the-skyrim-anniversary-edition-update/")],
        },
    },
    {
        "slug": "fallout-4",
        "genre": "RPG",
        "name": "Fallout 4",
        "short": "Fallout 4",
        "developer": "Bethesda Game Studios",
        "steam_appid": 377160,
        "patch_rule": {
            "include": r"\b(update|patch|hotfix)\b",
            "exclude": r"creation kit|upcoming|announc|getting free|texture pack|trailer|mods update|creation club|celebrate|arrives|free update|shelter",
            "version": r"\b(1\.\d+\.\d+)\b",
            "label": "{v}",
            "label_noversion": "Update {date}",
        },
        "frameworks": [
            {"id": "f4se", "name": "Fallout 4 Script Extender (F4SE)", "short": "F4SE", "source": "github_tags",
             "repo": "ianpatt/f4se", "url": "https://f4se.silverlock.org/", "official_page": "https://f4se.silverlock.org/"},
            {"id": "address-library-f4", "name": "Address Library for F4SE Plugins", "short": "Address Lib", "source": "manual",
             "url": "https://www.nexusmods.com/fallout4/mods/47327",
             "note": "Distributed on Nexus Mods only; ModSafe does not scrape Nexus. Check the mod page."},
            {"id": "addictol", "name": "Addictol (replaces Buffout 4)", "short": "Addictol", "source": "manual",
             "url": "https://www.nexusmods.com/fallout4/mods/84214",
             "note": "Distributed on Nexus Mods. Buffout 4 NG's author says it doesn't support Anniversary Edition and points to Addictol instead."},
        ],
        "wiki": "https://f4se.silverlock.org/",
        "blurb": "Bethesda's recent Fallout 4 updates (next-gen, Anniversary Edition and follow-up patches) break F4SE and DLL plugins until they are rebuilt.",
    },
    {
        "slug": "baldurs-gate-3",
        "genre": "RPG",
        "name": "Baldur's Gate 3",
        "short": "BG3",
        "developer": "Larian Studios",
        "steam_appid": 1086940,
        "patch_rule": {
            "include": r"^(?:hotfix|patch|room temperature fix)\s*#?\s*\d+.*now live|^the final patch",
            "exclude": r"console only",
            "version": r"^((?:hotfix|patch|room temperature fix)\s*#?\s*\d+)",
            "label": "{v}",
            "label_noversion": "{title}",
        },
        "frameworks": [
            {"id": "bg3se", "name": "BG3 Script Extender", "short": "BG3SE", "source": "github",
             "repo": "Norbyte/bg3se", "url": "https://github.com/Norbyte/bg3se"},
            {"id": "bg3mm", "name": "BG3 Mod Manager", "short": "BG3MM", "source": "github",
             "repo": "LaughingLeader/BG3ModManager", "url": "https://github.com/LaughingLeader/BG3ModManager",
             "agnostic": True, "agnostic_note": "A load-order/mod manager that edits files outside the game binary; game patches don't break it."},
        ],
        "wiki": "https://bg3.community/",
        "blurb": "Larian warns mods may break with each patch or hotfix; Script Extender mods need a matching BG3SE build.",
    },
    {
        "slug": "stardew-valley",
        "genre": "Farming sim",
        "name": "Stardew Valley",
        "short": "Stardew",
        "developer": "ConcernedApe",
        "steam_appid": 413150,
        "patch_rule": {
            "include": r"\b(patch|update|available|hotfix|bug fix)\b",
            "exclude": r"\b(?:announced|sneak peek|release date|message|award|merch|sale|anniversary|nominat)",
            "version": r"\b(1\.\d+(?:\.\d+)?)\b",
            "require_version": True,
            "label": "{v}",
        },
        "frameworks": [
            {"id": "smapi", "name": "SMAPI (Stardew Modding API)", "short": "SMAPI", "source": "github",
             "repo": "Pathoschild/SMAPI", "url": "https://smapi.io/"},
        ],
        "extra_links": [("SMAPI mod compatibility list", "https://smapi.io/mods")],
        "wiki": "https://stardewvalleywiki.com/Modding:Index",
        "blurb": "SMAPI must support the current game version; per-mod status is tracked by the official SMAPI compatibility list.",
    },
    {
        "slug": "lethal-company",
        "genre": "Co-op horror",
        "name": "Lethal Company",
        "short": "Lethal Co.",
        "developer": "Zeekerss",
        "steam_appid": 1966720,
        "patch_rule": {
            "include": r"\bv(?:ersion)?\s?\d+\b",
            "exclude": r"\bbeta\b|anniversary|nominat|goty",
            "version": r"\bv(?:ersion)?\s?(\d+)\b",
            "require_version": True,
            "label": "v{v}",
            "mention": r"(?<![\w.])(?:v|version\s?){v}\b",
        },
        "frameworks": [
            {"id": "bepinexpack", "name": "BepInExPack", "short": "BepInEx", "source": "thunderstore",
             "package": "BepInEx/BepInExPack", "url": "https://thunderstore.io/c/lethal-company/p/BepInEx/BepInExPack/",
             "agnostic": True, "agnostic_note": "Generic Unity/Mono plugin loader, not built against a specific Lethal Company version."},
            {"id": "lethallib", "name": "LethalLib", "short": "LethalLib", "source": "github",
             "repo": "EvaisaDev/LethalLib", "url": "https://thunderstore.io/c/lethal-company/p/Evaisa/LethalLib/"},
            {"id": "lethallevelloader", "name": "LethalLevelLoader", "short": "LLL", "source": "thunderstore",
             "package": "IAmBatby/LethalLevelLoader", "issues_repo": "pacoito123/LC_LethalLevelLoader", "url": "https://thunderstore.io/c/lethal-company/p/IAmBatby/LethalLevelLoader/"},
            {"id": "morecompany", "name": "MoreCompany", "short": "MoreCompany", "source": "thunderstore",
             "package": "notnotnotswipez/MoreCompany", "issues_repo": "notnotnotswipez/MoreCompany", "url": "https://thunderstore.io/c/lethal-company/p/notnotnotswipez/MoreCompany/"},
        ],
        "wiki": "https://thunderstore.io/c/lethal-company/",
        "blurb": "Game version bumps (v50, v70, v80…) regularly break level, item and lobby mods built on BepInEx.",
    },
    {
        "slug": "repo",
        "genre": "Co-op horror",
        "name": "R.E.P.O.",
        "short": "R.E.P.O.",
        "developer": "semiwork",
        "steam_appid": 3241660,
        # Patch posts are titled "R.E.P.O. v0.5.1" / "R.E.P.O. v0.5.0 - The Sunstone Update"; everything else
        # (dev videos, Q&As, award votes) has no version.
        "patch_rule": {
            "include": r"^r\.e\.p\.o\.\s+v\d+\.\d+",
            "exclude": r"\bbeta\b",
            "version": r"^r\.e\.p\.o\.\s+v(\d+(?:\.\d+)+)",
            "require_version": True,
            "label": "v{v}",
            "mention": r"(?<![\w.])v?{v}(?![\w.])",
        },
        "frameworks": [
            {"id": "bepinexpack-repo", "name": "BepInExPack", "short": "BepInEx", "source": "thunderstore",
             "package": "BepInEx/BepInExPack", "url": "https://thunderstore.io/c/repo/p/BepInEx/BepInExPack/",
             "agnostic": True, "agnostic_note": "Generic Unity/Mono plugin loader, not built against a specific R.E.P.O. version."},
            {"id": "repolib", "name": "REPOLib", "short": "REPOLib", "source": "github",
             "repo": "ZehsTeam/REPOLib", "url": "https://thunderstore.io/c/repo/p/Zehs/REPOLib/"},
            {"id": "morehead", "name": "MoreHead", "short": "MoreHead", "source": "thunderstore",
             "package": "YMC_MHZ/MoreHead", "issues_repo": "Masaicker/repo-MoreHead", "url": "https://thunderstore.io/c/repo/p/YMC_MHZ/MoreHead/"},
            {"id": "moreupgrades", "name": "MoreUpgrades", "short": "MoreUpgrades", "source": "thunderstore",
             "package": "BULLETBOT/MoreUpgrades", "issues_repo": "BULL3TB0T/REPO-MoreUpgrades", "url": "https://thunderstore.io/c/repo/p/BULLETBOT/MoreUpgrades/"},
        ],
        "wiki": "https://thunderstore.io/c/repo/",
        "blurb": "Each numbered update (v0.4, v0.5…) can break REPOLib and the content and upgrade mods built on it until they ship a fix.",
    },
    {
        "slug": "gta-v-legacy",
        "seo": gta_seo("Legacy"),
        "genre": "Action",
        "name": "Grand Theft Auto V Legacy",
        "short": "GTA V Legacy",
        "developer": "Rockstar Games",
        "kind": "manual",
        "manual_file": "data/manual/gta-v.json",
        "edition": "legacy",
        "exe": "GTA5.exe",
        "edition_hint": "The original 2015 PC version. GTA5.exe › Properties › Details shows product version 1.0.3xxx.",
        "hub": "gta-v",
        "steam_appid": 271590,
        "steam_appids": {"legacy": 271590},
        "frameworks": GTA_FRAMEWORKS,
        "note": GTA_NOTE,
        "wiki": "https://www.dev-c.com/gtav/scripthookv/",
        "blurb": ("The original 2015 PC edition (Steam: Grand Theft Auto V Legacy, GTA5.exe, current builds 1.0.3xxx). Every "
                  "Legacy title update breaks Script Hook V, and every .asi script that depends on it, until Alexander "
                  "Blade ships a build for the new executable."),
    },
    {
        "slug": "gta-v-enhanced",
        # The mods list is hand-checked per build (data/mods build_check); "that work" is only claimed while that holds.
        "seo": {**gta_seo("Enhanced"),
                "mods_title": "GTA V Enhanced mods after {patch}: what still works?",
                "mods_title_checked": "GTA V Enhanced mods that work on {patch}: {n} checked",
                "mods_h1": "GTA V Enhanced mods: what works after the latest update",
                "mods_desc": "{n} GTA 5 Enhanced mods checked against {patch_full}: which work, which are hit and miss, and which are "
                             "broken, with player reports as sources."},
        "genre": "Action",
        "name": "Grand Theft Auto V Enhanced",
        "short": "GTA V Enhanced",
        "developer": "Rockstar Games",
        "kind": "manual",
        "manual_file": "data/manual/gta-v.json",
        "edition": "enhanced",
        "exe": "GTA5_Enhanced.exe",
        "edition_hint": "March 2025 next-gen version with ray tracing settings. Its exe shows product version 1.0.8xx or later (1.0.1158.x now).",
        "hub": "gta-v",
        "steam_appid": 3240220,
        "steam_appids": {"enhanced": 3240220},
        "frameworks": GTA_FRAMEWORKS,
        "note": GTA_NOTE,
        "wiki": "https://www.dev-c.com/gtav/scripthookv/",
        "blurb": ("The March 2025 next-gen PC edition (Steam: Grand Theft Auto V Enhanced, GTA5_Enhanced.exe, builds 1.0.8xx to 1.0.11xx) "
                  "with ray tracing and DirectStorage. Rockstar ships Enhanced-only PC builds, so Script Hook V and "
                  "Enhanced-ready .asi scripts can lag behind Legacy."),
    },
    {
        "slug": "starfield",
        "name": "Starfield",
        "short": "Starfield",
        "developer": "Bethesda Game Studios",
        "genre": "RPG",
        "steam_appid": 1716740,
        "patch_rule": {
            "include": r"\bupdate\s+\d+\.\d+",
            "exclude": r"\bbeta\b|everything|coming",
            "version": r"\b(\d+\.\d+\.\d+)\b",
            "require_version": True,
            "label": "{v}",
        },
        "frameworks": [
            {"id": "sfse", "name": "Starfield Script Extender (SFSE)", "short": "SFSE", "source": "github_tags",
             "repo": "ianpatt/sfse", "url": "https://sfse.silverlock.org/", "official_page": "https://sfse.silverlock.org/"},
            {"id": "address-library-sf", "name": "Address Library for SFSE Plugins", "short": "Address Lib", "source": "manual",
             "url": "https://www.nexusmods.com/starfield/mods/3256",
             "note": "Distributed on Nexus Mods only; ModSafe does not scrape Nexus. Check the mod page."},
        ],
        "wiki": "https://sfse.silverlock.org/",
        "blurb": "Every Starfield runtime update breaks SFSE and native SFSE plugins until they're rebuilt for the new executable.",
    },
    {
        "slug": "elden-ring",
        "name": "Elden Ring",
        "short": "Elden Ring",
        "developer": "FromSoftware",
        "genre": "Action RPG",
        "steam_appid": 1245620,
        "patch_rule": {
            "include": r"patch notes version\s+\d+\.\d+",
            "exclude": r"\b(?:nightreign|coming)\b",
            "version": r"version\s+(\d+\.\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "{v}",
        },
        "frameworks": [
            {"id": "seamless-coop", "name": "Seamless Co-op", "short": "Seamless Co-op", "source": "github",
             "repo": "yuiamoroll/EldenRingSeamlessCoopRelease", "url": "https://github.com/yuiamoroll/EldenRingSeamlessCoopRelease",
             "no_issue_tracker": True},  # repo renamed from LukeYui/…; GitHub issues are disabled
            {"id": "me3", "name": "Mod Engine 3 (me3)", "short": "me3", "source": "github",
             "repo": "garyttierney/me3", "url": "https://github.com/garyttierney/me3"},
        ],
        "note": "Only use mods offline or with Seamless Co-op. Playing modded online with official matchmaking can get you soft-banned.",
        "wiki": "https://github.com/garyttierney/me3",
        "blurb": "Elden Ring patches regularly break Seamless Co-op (each release targets specific game versions, and all players need the same one) and DLL mods loaded through Mod Engine or me3.",
    },
    {
        "slug": "valheim",
        "name": "Valheim",
        "short": "Valheim",
        "developer": "Iron Gate",
        "genre": "Survival",
        "steam_appid": 892970,
        "patch_rule": {
            "include": r"^(?:patch|hotfix)\s+\d+\.\d+",
            "exclude": r"public test|\bptb\b",
            "version": r"(\d+\.\d+\.\d+)",
            "require_version": True,
            "label": "{v}",
        },
        "frameworks": [
            {"id": "bepinexpack-valheim", "name": "BepInExPack Valheim", "short": "BepInEx", "source": "thunderstore",
             "package": "denikson/BepInExPack_Valheim", "url": "https://thunderstore.io/c/valheim/p/denikson/BepInExPack_Valheim/"},
            {"id": "jotunn", "name": "Jötunn (mod library)", "short": "Jötunn", "source": "github",
             "repo": "Valheim-Modding/Jotunn", "url": "https://github.com/Valheim-Modding/Jotunn"},
        ],
        "wiki": "https://thunderstore.io/c/valheim/",
        "blurb": "Valheim updates (and the 1.0 release) break BepInEx plugins that patch game code; Jötunn-based mods wait on Jötunn.",
    },
    {
        "slug": "terraria",
        "name": "Terraria",
        "short": "Terraria",
        "developer": "Re-Logic",
        "genre": "Sandbox",
        "steam_appid": 105600,
        "patch_rule": {
            "include": r"\bterraria\s+\d+\.\d+\.\d+.*(?:out now|available|launch(?:es|ed)?\b)",
            "exclude": r"console only|mobile only",
            "version": r"(\d+\.\d+\.\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "{v}",
        },
        "frameworks": [
            {"id": "tmodloader", "name": "tModLoader", "short": "tModLoader", "source": "github",
             "repo": "tModLoader/tModLoader", "url": "https://github.com/tModLoader/tModLoader"},
        ],
        "wiki": "https://github.com/tModLoader/tModLoader/wiki",
        "blurb": "tModLoader is a separate Steam app built on Terraria's code; after a Terraria update, mods work again once tModLoader ports to the new version.",
    },
    {
        "slug": "rimworld",
        "name": "RimWorld",
        "short": "RimWorld",
        "developer": "Ludeon Studios",
        "genre": "Colony sim",
        "steam_appid": 294100,
        "patch_rule": {
            "include": r"^update\s+\d+\.\d+(?:\.\d+)?\b.*(?:released|improves|out)",
            "exclude": r"announcing|coming",
            "version": r"(\d+\.\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "{v}",
            # RimWorld mods declare compatibility per major.minor (About.xml supportedVersions), so an explicit
            # "RimWorld 1.6" release covers 1.6.x builds.
            "series_depth": 2,
        },
        "frameworks": [
            {"id": "harmony", "name": "Harmony", "short": "Harmony", "source": "github",
             "repo": "pardeike/Harmony", "url": "https://github.com/pardeike/Harmony",
             "agnostic": True, "agnostic_note": "Generic .NET runtime patching library, not tied to a RimWorld build."},
            {"id": "hugslib", "name": "HugsLib", "short": "HugsLib", "source": "github",
             "repo": "UnlimitedHugs/RimworldHugsLib", "url": "https://github.com/UnlimitedHugs/RimworldHugsLib"},
        ],
        "wiki": "https://rimworldwiki.com/wiki/Modding",
        "blurb": "Major RimWorld versions (1.5, 1.6) broke most mods until authors updated; Ludeon says most mods work unchanged on 1.7 (new Waylith engine).",
    },
    {
        "slug": "bannerlord",
        "name": "Mount & Blade II: Bannerlord",
        "short": "Bannerlord",
        "developer": "TaleWorlds",
        "genre": "Strategy RPG",
        "steam_appid": 261550,
        "patch_rule": {
            "include": r"\bpatch\b.*\bBL\s*v\d",
            "exclude": r"\bbeta\b",
            "version": r"BL\s*v(\d+\.\d+\.\d+)",
            "require_version": True,
            "label": "BL v{v}",
            "mention": r"(?<![\w.])v?{v}\b",
        },
        "frameworks": [
            {"id": "blse", "name": "Bannerlord Software Extender (BLSE)", "short": "BLSE", "source": "github",
             "repo": "BUTR/Bannerlord.BLSE", "url": "https://github.com/BUTR/Bannerlord.BLSE"},
            {"id": "harmony-bl", "name": "Harmony", "short": "Harmony", "source": "github",
             "repo": "pardeike/Harmony", "url": "https://github.com/pardeike/Harmony",
             "agnostic": True, "agnostic_note": "Generic .NET runtime patching library, not tied to a Bannerlord build."},
        ],
        "wiki": "https://docs.bannerlordmodding.com/",
        "blurb": "Bannerlord patches (and the War Sails expansion) frequently break mods; BLSE and the BUTR stack update to match.",
    },
    {
        "slug": "minecraft",
        "genre": "Sandbox",
        "name": "Minecraft: Java Edition",
        "short": "Minecraft",
        "seo": MINECRAFT_SEO,
        "developer": "Mojang Studios",
        "kind": "minecraft",
        "frameworks": [
            {"id": "fabric-loader", "name": "Fabric Loader", "short": "Fabric", "source": "mc_fabric", "url": "https://fabricmc.net/"},
            {"id": "fabric-api", "name": "Fabric API", "short": "Fabric API", "source": "mc_modrinth", "project": "fabric-api", "loader": "fabric",
             "url": "https://modrinth.com/mod/fabric-api"},
            {"id": "forge", "name": "Minecraft Forge", "short": "Forge", "source": "mc_forge", "url": "https://files.minecraftforge.net/"},
            {"id": "neoforge", "name": "NeoForge", "short": "NeoForge", "source": "mc_neoforge", "url": "https://neoforged.net/"},
            {"id": "sodium", "name": "Sodium", "short": "Sodium", "source": "mc_modrinth", "project": "sodium", "loader": "fabric", "url": "https://modrinth.com/mod/sodium"},
            {"id": "iris", "name": "Iris Shaders", "short": "Iris", "source": "mc_modrinth", "project": "iris", "loader": "fabric", "url": "https://modrinth.com/mod/iris"},
            {"id": "lithium", "name": "Lithium", "short": "Lithium", "source": "mc_modrinth", "project": "lithium", "loader": "fabric", "url": "https://modrinth.com/mod/lithium"},
        ],
        "wiki": "https://minecraft.wiki/w/Java_Edition",
        "blurb": "Each Java release needs new Fabric/Forge/NeoForge builds, and every mod must be ported to the new version.",
    },
    {
        "slug": "steam-deck",
        "name": "Steam Deck (SteamOS)",
        "short": "Steam Deck",
        "kind_label": "platform",
        "developer": "Valve",
        "genre": "Platform",
        "steam_appid": 1675200,
        "patch_rule": {
            # Stable-channel posts are titled exactly "SteamOS 3.8.28"; Beta/Preview posts carry a suffix.
            "include": r"^SteamOS\s+\d+\.\d+(?:\.\d+)?\s*$",
            "exclude": r"beta|preview|client",
            "version": r"(\d+\.\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "SteamOS {v}",
        },
        "news_include": r"steamos|steam deck",  # skip the frequent Steam client beta posts
        "channels": [
            {"name": "Beta", "include": r"^SteamOS\s+\d+\.\d+(?:\.\d+)?\s+Beta\b"},
            {"name": "Preview", "include": r"^SteamOS\s+\d+\.\d+(?:\.\d+)?\s+Preview\b"},
        ],
        "frameworks": [
            {"id": "decky-loader", "name": "Decky Loader", "short": "Decky", "source": "github",
             "repo": "SteamDeckHomebrew/decky-loader", "url": "https://github.com/SteamDeckHomebrew/decky-loader",
             # Shared tracker also covers Steam Frame (SteamOS "0.x VR") and pre-release/dev builds; those don't apply to
             # the stable release on Steam Deck.
             "issues_exclude_re": r"(?i)\bsteam ?frame\b|^\[bug\][^\n]*\bframe\b|steamvr|SteamOS version\s+\S+\s+VR\b"
                                  r"|Decky Loader Version\s+v?\d[\w.]*-(?:pre|dev)"},
            {"id": "decky-steamgriddb", "name": "SteamGridDB (Decky plugin)", "short": "SteamGridDB", "source": "decky_store",
             "package": "SteamGridDB", "url": "https://github.com/SteamGridDB/decky-steamgriddb", "issues_repo": "SteamGridDB/decky-steamgriddb",
             "agnostic": True, "agnostic_note": "Plugin runs inside Decky Loader; it follows Steam client UI changes, not SteamOS builds, and updates via the Decky store."},
            {"id": "decky-cssloader", "name": "CSS Loader (Decky plugin)", "short": "CSS Loader", "source": "decky_store",
             "package": "CSS Loader", "url": "https://github.com/DeckThemes/SDH-CssLoader",
             "agnostic": True, "agnostic_note": "Plugin runs inside Decky Loader; themes can drift with Steam client UI changes, not SteamOS builds."},
            {"id": "decky-protondb", "name": "ProtonDB Badges (Decky plugin)", "short": "ProtonDB Badges", "source": "decky_store",
             "package": "ProtonDB Badges", "url": "https://github.com/bschelst/protondb-decky",
             "agnostic": True, "agnostic_note": "Plugin runs inside Decky Loader; it follows Steam client UI changes, not SteamOS builds."},
            {"id": "decky-powertools", "name": "PowerTools (Decky plugin)", "short": "PowerTools", "source": "decky_store",
             "package": "PowerTools", "url": "https://gitlab.com/NGnius/PowerTools",
             "agnostic": True, "agnostic_note": "Plugin runs inside Decky Loader; hardware-level settings rarely depend on the SteamOS point release. Unmaintained: the last Decky store release (2.0.3) was June 2024, so newer SteamOS features may not be covered."},
        ],
        "wiki": "https://decky.xyz/",
        "blurb": "SteamOS and Steam client updates can break Decky Loader's injection into the Steam UI; plugins wait on Decky.",
    },
    {
        "slug": "msfs-2024",
        "name": "Microsoft Flight Simulator 2024",
        "short": "MSFS 2024",
        "developer": "Asobo Studio / Microsoft",
        "genre": "Simulation",
        "steam_appid": 2537590,
        "patch_rule": {
            # Sim Updates change the SDK/avionics and break add-ons; World/City Updates are scenery only.
            "include": r"^(?:release notes\s*-\s*)?sim update \d+(?:\.\d+)?\b",
            "exclude": r"\bbeta\b|preview|world update|city update",
            "version": r"sim update (\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "Sim Update {v}",
            "mention": r"\b(?:SU\s?{v}|sim update {v})\b",
        },
        "news_include": r"sim update|world update|city update|release notes|aircraft",
        "frameworks": [
            {"id": "fbw-a32nx", "name": "FlyByWire A32NX (freeware)", "short": "FBW A32NX", "source": "github",
             "repo": "flybywiresim/aircraft", "tag_prefix": "v2024.", "url": "https://flybywiresim.com/",
             "issues_repo": "flybywiresim/aircraft"},
            {"id": "fsuipc7", "name": "FSUIPC7", "short": "FSUIPC7", "source": "fsuipc", "url": "https://fsuipc.com/"},
            {"id": "mobiflight", "name": "MobiFlight Connector (SimConnect/WASM)", "short": "MobiFlight", "source": "github",
             "repo": "MobiFlight/MobiFlight-Connector", "url": "https://www.mobiflight.com/"},
            {"id": "navigraph", "name": "Navigraph Navdata Center", "short": "Navigraph", "source": "manual",
             "agnostic": True, "url": "https://navigraph.com/downloads",
             "agnostic_note": "Installs AIRAC navigation data into the Community folder; it follows the 28-day AIRAC cycle, not sim patches.",
             "manual_note": "No public release feed; check navigraph.com/downloads after a Sim Update."},
        ],
        "wiki": "https://docs.flightsimulator.com/",
        "blurb": "Sim Updates change avionics and the SDK; Community-folder aircraft and SimConnect/WASM tools often need updates. World Updates are scenery only.",
    },
    {
        "slug": "msfs-2020",
        "name": "Microsoft Flight Simulator (2020)",
        "short": "MSFS 2020",
        "developer": "Asobo Studio / Microsoft",
        "genre": "Simulation",
        "steam_appid": 1250410,
        "patch_rule": {
            # Sim Updates change the SDK/avionics and break add-ons; World/City Updates are scenery only.
            "include": r"^(?:release notes\s*-\s*)?sim update \d+(?:\.\d+)?\b",
            "exclude": r"\bbeta\b|preview|world update|city update",
            "version": r"sim update (\d+(?:\.\d+)?)",
            "require_version": True,
            "label": "Sim Update {v}",
            "mention": r"\b(?:SU\s?{v}|sim update {v})\b",
        },
        "news_include": r"sim update|world update|city update|release notes|aircraft",
        "frameworks": [
            {"id": "fbw-a32nx", "name": "FlyByWire A32NX (freeware)", "short": "FBW A32NX", "source": "github",
             "repo": "flybywiresim/aircraft", "tag_prefix": "v2020.", "url": "https://flybywiresim.com/",
             "issues_repo": "flybywiresim/aircraft"},
            {"id": "fsuipc7", "name": "FSUIPC7", "short": "FSUIPC7", "source": "fsuipc", "url": "https://fsuipc.com/"},
            {"id": "mobiflight", "name": "MobiFlight Connector (SimConnect/WASM)", "short": "MobiFlight", "source": "github",
             "repo": "MobiFlight/MobiFlight-Connector", "url": "https://www.mobiflight.com/"},
            {"id": "navigraph", "name": "Navigraph Navdata Center", "short": "Navigraph", "source": "manual",
             "agnostic": True, "url": "https://navigraph.com/downloads",
             "agnostic_note": "Installs AIRAC navigation data into the Community folder; it follows the 28-day AIRAC cycle, not sim patches.",
             "manual_note": "No public release feed; check navigraph.com/downloads after a Sim Update."},
        ],
        "wiki": "https://docs.flightsimulator.com/",
        "blurb": "MSFS 2020 still gets occasional Sim Updates; add-ons built for 2020 need their 2020 builds.",
    },
    {
        "slug": "doom-the-dark-ages",
        "name": "DOOM: The Dark Ages",
        "short": "DOOM TDA",
        "developer": "id Software",
        "genre": "Shooter",
        "steam_appid": 3017860,
        # No version numbers in Steam news: the patch is Steam's public build (api.steamcmd.net / PICS), and the
        # verdict compares its date with the dated entries in the Atlan patcher's supported-build config.
        "kind": "atlan",
        "platform_note": "Steam only.",
        "frameworks": [
            {"id": "atlan-mod-loader", "name": "Atlan Mod Loader", "short": "Atlan", "source": "atlan",
             "release_source": "github_asset", "repo": "FlavorfulGecko5/EntityAtlan", "tag": "ModLoader",
             "config_url": "https://dcealopez.es/AtlanPatcher.txt",
             "url": "https://github.com/FlavorfulGecko5/EntityAtlan/releases/tag/ModLoader"},
        ],
        "wiki": "https://wiki.eternalmods.com/books/dark-ages-modding/page/installing-mods-doom-the-dark-ages",
        "note": ("Steam only. Even when the loader supports the current build, individual mods can still break after "
                 "an update. If the game crashes on startup, delete modloader_cache.bin and rerun the mod loader."),
        "blurb": "Each DOOM: The Dark Ages update needs a new supported-build entry for the Atlan patcher; mods themselves can still break after updates.",
    },
    {
        "slug": "satisfactory",
        "name": "Satisfactory",
        "short": "Satisfactory",
        "developer": "Coffee Stain Studios",
        "genre": "Factory sim",
        "steam_appid": 526870,
        # Stable-branch posts only ("1.2 Update Fixes v1.2.4.1", "Satisfactory 1.2 Update out now!"). Experimental
        # (test-branch) posts are excluded; the Steam check reads the public branch only. Feature updates can ship
        # without a version in the title or notes ("Crossplay is now available in Satisfactory!", 2026-11-04);
        # those are labelled by date, like Fallout 4's.
        "patch_rule": {
            "include": r"^\d+\.\d+\s+(?:update\s+)?fixes\s+v\d|^satisfactory\s+\d+\.\d+\s+(?:update\s+)?out now|^fics\*?mas\s+(?:update|hotfix)\s+v\d"
                       r"|^satisfactory update v\d"
                       r"|\bis now available in satisfactory\b",
            "exclude": r"experimental|\bptb\b|board game|anniversary",
            "version": r"(?:^.*\bv(?=\d)|^(?:satisfactory\s+)?)(\d+(?:\.\d+)+)",
            "label": "{v}",
            "label_noversion": "Update {date}",
        },
        "frameworks": [
            {"id": "sml", "name": "Satisfactory Mod Loader (SML)", "short": "SML", "source": "ficsit_sml",
             "issues_repo": "satisfactorymodding/SatisfactoryModLoader", "url": "https://ficsit.app/mod/SML"},
            {"id": "smm", "name": "Satisfactory Mod Manager (SMM)", "short": "SMM", "source": "github",
             "repo": "satisfactorymodding/SatisfactoryModManager", "url": "https://github.com/satisfactorymodding/SatisfactoryModManager",
             "agnostic": True, "agnostic_note": "Installs mods and picks SML versions for you; it isn't built against a game version."},
        ],
        "extra_links": [("ficsit.app (Satisfactory Mod Repository)", "https://ficsit.app/"),
                        ("Satisfactory Modding documentation", "https://docs.ficsit.app/satisfactory-modding/latest/index.html")],
        "wiki": "https://docs.ficsit.app/satisfactory-modding/latest/index.html",
        "note": ("ModSafe tracks the stable branch (SMM and ficsit.app still call it Early Access); Experimental needs its own SML build. "
                 "Every player in a multiplayer session needs the same mods."),
        "blurb": "Major Satisfactory updates (1.1, 1.2) change the game's code, so SML and C++ mods must be rebuilt; the smaller fix patches usually keep working.",
    },
    {
        "slug": "palworld",
        "name": "Palworld",
        "short": "Palworld",
        "developer": "Pocketpair",
        "genre": "Survival crafting",
        "steam_appid": 1623730,
        # Patch posts are titled "v1.0.5: Bug fixes", "Update v0.6.8: Halloween!..." or "Palworld v1.0 - Official
        # Release Changelog", or named updates "Palworld: Side by Side Is Out Now" (version from the body).
        # Polls, bundles and trailers are excluded.
        "patch_rule": {
            "include": r"^(?:update\s+)?v\d+\.\d+|^palworld\s+v\d+\.\d+|^palworld:\s.+\bis out now\b",
            "exclude": r"popularity poll|bundle|trailer|sale",
            "version": r"v(\d+(?:\.\d+)+)",
            # Named updates ("Palworld: Side by Side Is Out Now") give the version only in the body:
            # "Today, we are excited to release Palworld v1.1: SIDE BY SIDE".
            "version_body": r"\brelease palworld v(\d+(?:\.\d+)+)",
            "require_version": True,
            "label": "v{v}",
        },
        "frameworks": [
            # Okaetsu (pwmodding.wiki) publishes the Palworld build of UE4SS; its repo has issues turned off, so the
            # same maintainer's PalSchema tracker (where Palworld UE4SS crashes get reported) is searched instead.
            {"id": "ue4ss", "name": "UE4SS (Palworld build)", "short": "UE4SS", "source": "github",
             "repo": "Okaetsu/RE-UE4SS", "exclude_tag": r"^experimental-", "issues_repo": "Okaetsu/PalSchema",
             "issues_note": "(Searched the PalSchema tracker; this UE4SS fork has no issue tracker of its own.)",
             "url": "https://github.com/Okaetsu/RE-UE4SS/releases/latest"},
            {"id": "palschema", "name": "PalSchema", "short": "PalSchema", "source": "github",
             "repo": "Okaetsu/PalSchema", "url": "https://github.com/Okaetsu/PalSchema/releases/latest"},
        ],
        "extra_links": [("Palworld Modding Docs (pwmodding.wiki)", "https://pwmodding.wiki/"),
                        ("Pocketpair mod usage guidelines", "https://guideline.palworldgame.com/palworld-mod-guideline"),
                        ("Palworld Steam Workshop", "https://steamcommunity.com/app/1623730/workshop/")],
        "wiki": "https://pwmodding.wiki/",
        "note": ("Tracks the Steam PC version. Pocketpair forbids mods on official servers. "
                 "Workshop mods ship their own UE4SS copy, so never also keep a manual dwmapi.dll install."),
        "blurb": "Palworld patches often move the game's code and data, which breaks UE4SS, PalSchema and pak mods until they are updated.",
    },
    {
        "slug": "monster-hunter-wilds",
        "name": "Monster Hunter Wilds",
        "short": "MH Wilds",
        "developer": "Capcom",
        "genre": "Action RPG",
        "steam_appid": 2246340,
        # Capcom titles every patch post "Update Summary (Ver.1.042.00.02)"; combined posts list the main game first
        # ("Ver.1.042.00.01 / Demo Version 1.0.1"). Maintenance notices and "Introducing Update" previews don't match.
        "patch_rule": {
            "include": r"^update summary",
            "exclude": r"maintenance|introducing",
            "version": r"Ver\.?\s*(\d+\.\d+(?:\.\d+)*)",
            "require_version": True,
            "label": "Ver.{v}",
        },
        "frameworks": [
            # REFramework ships as nightlies; since Sept 2026 one REFramework.zip covers every RE Engine game, so a new
            # nightly is not evidence of a Wilds fix. The shared praydog/REFramework tracker is filtered to Wilds issues.
            {"id": "reframework", "name": "REFramework (nightly)", "short": "REFramework", "source": "github",
             "repo": "praydog/REFramework-nightly", "issues_repo": "praydog/REFramework",
             "issues_title_re": r"(?i)wilds|\bmhws?\b",
             "crash_query": "wilds",
             "issues_note": "(Searched praydog/REFramework issues that mention Wilds; the nightly repo has no tracker of its own.)",
             "newer_note": ("Each nightly is one build for every RE Engine game, so a newer nightly doesn't prove a Wilds fix."),
             "url": "https://github.com/praydog/REFramework-nightly/releases/latest"},
            {"id": "fluffy-mm", "name": "Fluffy Mod Manager", "short": "Fluffy MM", "source": "manual",
             "agnostic": True, "url": "https://www.nexusmods.com/site/mods/818",
             "agnostic_note": ("Copies pak and loose-file mods into the game folder and doesn't hook the game, so patches don't "
                               "break the manager itself; the mods it installs can still need updates."),
             "manual_note": "No public release feed; check the Nexus page for a new version after a big title update."},
        ],
        "extra_links": [("REFramework documentation", "https://cursey.github.io/reframework-book/"),
                        ("Monster Hunter Wilds mods on Nexus Mods", "https://www.nexusmods.com/games/monsterhunterwilds/mods"),
                        ("Capcom: Preparation for Update & A Message on Mods",
                         "https://store.steampowered.com/news/app/2246340/view/1818752592134430")],
        "wiki": "https://cursey.github.io/reframework-book/",
        "note": ("Tracks the Steam PC version. Capcom doesn't support mods: after a title update, mods can stop the game "
                 "launching until they are updated."),
        "blurb": "Wilds title updates often change the game's data files and code, which breaks REFramework scripts and armor/pak mods until they are updated.",
    },
    {
        "slug": "europa-universalis-v",
        "name": "Europa Universalis V",
        "short": "EU5",
        "developer": "Paradox Tinto",
        "genre": "Grand strategy",
        "steam_appid": 3450310,
        # Live posts are titled "Update 1.4 "Rio Salado" is out now!", "Hotfix 1.4.6", "Patch 1.2.5 Out Now" or
        # "Europa Universalis V - 1.0.5 Patch Notes". Open-beta posts, surveys, previews and Tinto Talks are excluded.
        "patch_rule": {
            "include": r"^(?:update|patch|hotfix)\s+\d+\.\d+|^europa universalis v\s*-\s*\d+\.\d+(?:\.\d+)*\s+patch notes",
            "exclude": r"beta|testing branch|survey|preview|release date|feature video|thoughts|tinto",
            "version": r"(\d+\.\d+(?:\.\d+)*)",
            "require_version": True,
            "label": "{v}",
        },
        # Workshop mods declare supported_game_version per major series ("1.4.*"); a series change (1.3 -> 1.4) is the
        # update that breaks mods. The verdict compares each key mod's Workshop update time and version tags with the
        # date that series went live (keyless ISteamRemoteStorage/GetPublishedFileDetails).
        "kind": "workshop",
        "frameworks": [
            {"id": "cmf", "name": "Community Mod Framework (CMF)", "short": "CMF", "source": "workshop",
             "workshop_id": "3692202776", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3692202776",
             "issues_repo": "Europa-Universalis-5-Modding-Co-op/community-mod-framework",
             # Hand-checked user reports from the Workshop comments (no API). Shown only while the mod still has no
             # update since this series went live; never counted as confirmed breakage.
             "reports_note": {"series": "1.4", "checked": "2026-10-30",
                              "text": "Workshop comments since 1.4 went live report CMF breaking some interface graphics on "
                                      "1.4.5 and the country-selection bonus icons (a UI function it calls was removed in 1.4)."}},
            {"id": "glorp-ui", "name": "Glorp UI", "short": "Glorp UI", "source": "workshop",
             "workshop_id": "3601047146", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3601047146"},
            {"id": "cheat-menu-pro", "name": "Cheat Menu Pro", "short": "Cheat Menu Pro", "source": "workshop",
             "workshop_id": "3600272327", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3600272327"},
            {"id": "better-road-builder", "name": "Better Road Builder", "short": "Road Builder", "source": "workshop",
             "workshop_id": "3605677866", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3605677866"},
            {"id": "construction-manager", "name": "Construction Manager", "short": "Construction Mgr", "source": "workshop",
             "workshop_id": "3736668860", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3736668860"},
            {"id": "thick-borders", "name": "Thick borders", "short": "Thick borders", "source": "workshop",
             "workshop_id": "3602694948", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3602694948"},
            {"id": "free-console-access", "name": "Free Console Access", "short": "Console Access", "source": "workshop",
             "workshop_id": "3600131257", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3600131257"},
            {"id": "national-destinies", "name": "National Destinies - Formables Content", "short": "National Destinies",
             "source": "workshop", "workshop_id": "3668193813",
             "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3668193813"},
            {"id": "basileia-romaion", "name": "Basileia Romaion 1337", "short": "BR 1337", "source": "workshop",
             "workshop_id": "3618199037", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3618199037"},
            {"id": "meiou", "name": "MEIOU and Taxes", "short": "MEIOU", "source": "workshop",
             "workshop_id": "3735059838", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3735059838"},
        ],
        "extra_links": [("Europa Universalis V Steam Workshop", "https://steamcommunity.com/app/3450310/workshop/"),
                        ("EU5 wiki: installing and using mods", "https://eu5.paradoxwikis.com/Mod"),
                        ("Community Mod Framework on GitHub",
                         "https://github.com/Europa-Universalis-5-Modding-Co-op/community-mod-framework")],
        "wiki": "https://eu5.paradoxwikis.com/Modding",
        "note": ("Tracks the Steam PC version's public branch; open-beta branches are ignored. Major updates (1.3 → 1.4) "
                 "break most mods until they're updated; Steam keeps one branch per older version for rollbacks."),
        "blurb": ("Each EU5 major update (1.1, 1.2, 1.3, 1.4) changes the script and interface files Workshop mods "
                  "build on, so mods need an update for the new version; hotfixes within a version rarely break them."),
    },
    {
        "slug": "total-war-warhammer-3",
        "name": "Total War: WARHAMMER III",
        "short": "WARHAMMER III",
        "developer": "Creative Assembly",
        "genre": "Strategy",
        "steam_appid": 1142710,
        # Posts are titled "Patch 9.0.5", "Hotfix 9.0.1", "Crossplay Patch 7.2.1", "Patch 8.1 Now Live" or
        # "Bhashiva Character Pack & Update 8.0 Out Now!". Big content updates can be titled by DLC only ("Lords of the
        # End Times is OUT NOW!" = Update 9.0): those go in data/manual/silent-patches.json with the Steam post as source.
        # Teasers ("... coming with Update 9.0"), "Hotfix 7.0.3 BETA" and the "Mod Manager Update" (no version) are skipped.
        "patch_rule": {
            "include": r"^(?:total war: warhammer iii\s*-\s*)?(?:crossplay\s+)?(?:patch|hotfix)\s+\d+\.\d+"
                       r"|\bupdate\s+\d+\.\d+\b.*\b(?:out now|now live|live now)\b",
            "exclude": r"\bbeta\b|coming|preview|what's included|survey",
            "version": r"(\d+\.\d+(?:\.\d+)*)",
            "require_version": True,
            "label": "Patch {v}",
        },
        # Steam Workshop mods carry no game-version tags, and hotfixes regularly break script and database mods, so
        # every patch counts: a key mod is "ready" once it has a Workshop update on/after the current patch went live.
        "kind": "workshop",
        "workshop_series_depth": 3,
        "frameworks": [
            {"id": "mct", "name": "Mod Configuration Tool (MCT)", "short": "MCT", "source": "workshop",
             "workshop_id": "2927955021", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2927955021"},
            {"id": "mixer", "name": "MIXER - Mixu's Unlocker", "short": "MIXER", "source": "workshop",
             "workshop_id": "2859968660", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2859968660"},
            {"id": "sfo", "name": "SFO: Grimhammer III", "short": "SFO", "source": "workshop",
             "workshop_id": "2792731173", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2792731173"},
            {"id": "radious", "name": "Radious Total War Mod (Part 1)", "short": "Radious", "source": "workshop",
             "workshop_id": "2791750313", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2791750313"},
            {"id": "iee", "name": "Immortal Empires Expanded", "short": "IEE", "source": "workshop",
             "workshop_id": "3007996493", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3007996493"},
            {"id": "mixu-ll", "name": "Mixu's Legendary Lords", "short": "Mixu's LL", "source": "workshop",
             "workshop_id": "2802810577", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2802810577"},
            {"id": "recruit-defeated-ll", "name": "Recruit Defeated Legendary Lords", "short": "Recruit Defeated LL",
             "source": "workshop", "workshop_id": "2854819509",
             "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2854819509"},
            {"id": "better-camera", "name": "Better Camera Mod", "short": "Better Camera", "source": "workshop",
             "workshop_id": "2789858755", "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2789858755"},
        ],
        "extra_links": [("Total War: WARHAMMER III Steam Workshop", "https://steamcommunity.com/app/1142710/workshop/")],
        "wiki": "https://github.com/chadvandy/tw_modding_backup",
        "note": ("Tracks the Steam PC version's public branch. Steam keeps rollback branches (last_release, last_update, "
                 "last_patch) under Properties › Betas for when a patch breaks your mods."),
        "blurb": ("Creative Assembly patches WARHAMMER III often (9.0 to 9.0.5 in six weeks), and even hotfixes can break "
                  "script and database mods until their authors push a Workshop update."),
    },
    {
        "slug": "schedule-i",
        "genre": "Simulation",
        "name": "Schedule I",
        "short": "Schedule I",
        "developer": "TVGS",
        "steam_appid": 3164500,
        # Live posts are titled "v0.4.7: Special Customers" or "Patch v0.4.6f13"; each has an "… Open Beta" post first,
        # which is skipped, as are community votes and merch posts.
        "patch_rule": {
            "include": r"^v\d+\.\d+\.\d+(?:f\d+)?\s*:|^patch\s+v\d+\.\d+",
            "exclude": r"\bbeta\b",
            "version": r"v(\d+\.\d+\.\d+(?:f\d+)?)",
            "require_version": True,
            "label": "v{v}",
            "mention": r"(?<![\w.])v?{v}(?![\w.])",
        },
        "frameworks": [
            {"id": "melonloader-s1", "name": "MelonLoader", "short": "MelonLoader", "source": "thunderstore",
             "package": "LavaGang/MelonLoader", "url": "https://thunderstore.io/c/schedule-i/p/LavaGang/MelonLoader/",
             "agnostic": True, "agnostic_note": ("Generic Unity mod loader; it rebuilds its IL2CPP assemblies for each new "
                                                 "game build itself, so it isn't tied to a Schedule I version.")},
            {"id": "s1api", "name": "S1API", "short": "S1API", "source": "github",
             "repo": "ifBars/S1API", "url": "https://thunderstore.io/c/schedule-i/p/ifBars/S1API_Forked/"},
            {"id": "cartel-enforcer", "name": "Cartel Enforcer", "short": "Cartel Enforcer", "source": "thunderstore",
             "package": "XO_WithSauce/Cartel_Enforcer_IL2CPP", "issues_repo": "XOWithSauce/schedule-cartelenforcer",
             "url": "https://thunderstore.io/c/schedule-i/p/XO_WithSauce/Cartel_Enforcer_IL2CPP/"},
            {"id": "nacops", "name": "NACops", "short": "NACops", "source": "thunderstore",
             "package": "XO_WithSauce/NACops_IL2CPP", "issues_repo": "XOWithSauce/schedule-nacops",
             "url": "https://thunderstore.io/c/schedule-i/p/XO_WithSauce/NACops_IL2CPP/"},
        ],
        "wiki": "https://thunderstore.io/c/schedule-i/",
        "note": ("Tracks the default (IL2CPP) public branch. Mods are built for IL2CPP, Mono (Steam's 'alternate' branch) "
                 "or both: pick the matching build of each mod."),
        "blurb": ("Each Schedule I update (v0.4.7, v0.4.8…) changes the game code MelonLoader mods hook into, so many mods "
                  "break until their authors ship a rebuild; Steam keeps a default-previous branch for rollbacks."),
    },
]

# GTA V used to be one page covering both PC editions. /gta-v/ is now a short hub that links to the two edition
# pages; this combined record still refreshes so existing /gta-v/status.json, /gta-v/feed.xml, /badge/gta-v.*
# and the api/v1 "gta-v" entry (marked deprecated) keep working for clients that rely on them.
COMPAT_GAMES = [
    {
        "slug": "gta-v",
        "genre": "Action",
        "name": "Grand Theft Auto V",
        "short": "GTA V",
        "developer": "Rockstar Games",
        "kind": "manual",
        "manual_file": "data/manual/gta-v.json",
        "compat": True,
        "editions": ["gta-v-legacy", "gta-v-enhanced"],
        "steam_appid": 271590,
        "steam_appids": {"legacy": 271590, "enhanced": 3240220},
        "frameworks": GTA_FRAMEWORKS,
        "note": GTA_NOTE,
        "wiki": "https://www.dev-c.com/gtav/scripthookv/",
        "blurb": "Every GTA V title update breaks Script Hook V (and every .asi script that depends on it) until Alexander Blade ships a new build for the new executable version.",
    },
]
# Hub pages: slug -> edition slugs (a short "which edition do I have?" page at /<hub>/).
HUBS = {g["slug"]: g["editions"] for g in COMPAT_GAMES if g.get("editions")}
ALL_GAMES = GAMES + COMPAT_GAMES  # everything ./update refreshes

GAMES_BY_SLUG = {g["slug"]: g for g in ALL_GAMES}
