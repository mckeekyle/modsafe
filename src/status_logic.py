"""
Status determination for Cyberpunk 2077 core framework mod compatibility.

Statuses (honest, evidence-based):
- 'Updated for latest patch': release notes explicitly mention the current patch version
- 'Likely OK': latest release is newer than the patch date, but notes do not name the patch
- 'Unknown / check': release is older than the patch, or evidence is insufficient
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any, Optional


STATUS_UPDATED = "Updated for latest patch"
STATUS_LIKELY = "Likely OK"
STATUS_UNKNOWN = "Unknown / check"

# Official CDPR Steam community announcements that look like patch drops.
PATCH_TITLE_RE = re.compile(
    r"(?i)^(?:patch|update)\s+(\d+\.\d+(?:\.\d+)?)\b"
    r"|^(?:edgerunners update\s*\(patch\s+(\d+\.\d+(?:\.\d+)?)\))"
)

# Match a game version mentioned in release notes (e.g. "2.31", "patch 2.3").
def patch_mention_pattern(version: str) -> re.Pattern[str]:
    # Escape dots; allow optional "patch "/"update " prefix; word boundaries.
    esc = re.escape(version)
    return re.compile(
        rf"(?i)(?:(?:patch|update|game(?:\s+version)?|for)\s+)?\b{esc}\b"
    )


def parse_iso(ts: Optional[str]) -> Optional[datetime]:
    if not ts:
        return None
    # GitHub uses Z; Steam unix handled elsewhere.
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(ts)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def extract_patch_version_from_title(title: str) -> Optional[str]:
    """Return version string from an official patch announcement title, or None."""
    if not title:
        return None
    m = PATCH_TITLE_RE.match(title.strip())
    if not m:
        # Also accept "Update 2.2 is live!" style
        m2 = re.search(r"(?i)\b(?:patch|update)\s+(\d+\.\d+(?:\.\d+)?)\b", title)
        if m2 and not re.search(r"(?i)\b(coming|revealed|tomorrow|notes)\b", title):
            # "Update 2.1 Patch Notes" / "coming" are pre-announcements — still useful
            # for version identity, but for "latest live patch" we prefer live titles.
            return m2.group(1)
        if m2:
            return m2.group(1)
        return None
    return m.group(1) or m.group(2)


def is_live_patch_announcement(title: str) -> bool:
    """True if the title looks like a patch that is live / released, not a teaser."""
    t = title.lower()
    if re.search(r"\b(coming|revealed|tomorrow|development update|insight)\b", t):
        return False
    if re.search(r"\b(list of changes|patch notes)\b", t) and "is live" not in t and "is now" not in t:
        # Pre-release notes posts — still count as identifying a version if same day,
        # but prefer "is live" / "Patch X.Y" alone.
        if re.match(r"(?i)^(patch|update)\s+\d+", title.strip()):
            return True
        return False
    return bool(re.search(r"(?i)\b(patch|update)\s+\d+\.\d+", title))


def select_latest_game_patch(news_items: list[dict[str, Any]]) -> Optional[dict[str, Any]]:
    """
    From Steam news items (preferably steam_community_announcements), pick the
    most recent live patch announcement.
    """
    candidates: list[dict[str, Any]] = []
    for item in news_items:
        title = item.get("title") or ""
        version = extract_patch_version_from_title(title)
        if not version:
            continue
        if not is_live_patch_announcement(title):
            continue
        date_unix = item.get("date")
        if date_unix is None:
            continue
        published = datetime.fromtimestamp(int(date_unix), tz=timezone.utc)
        candidates.append(
            {
                "version": version,
                "title": title,
                "published_at": published.isoformat().replace("+00:00", "Z"),
                "published_unix": int(date_unix),
                "url": item.get("url") or "",
                "gid": item.get("gid") or "",
                "summary": (item.get("contents") or "")[:500],
            }
        )

    if not candidates:
        return None

    # Prefer higher semantic version when dates are close; primarily sort by date.
    def version_key(v: str) -> tuple:
        parts = []
        for p in v.split("."):
            try:
                parts.append(int(p))
            except ValueError:
                parts.append(0)
        return tuple(parts)

    candidates.sort(key=lambda c: (c["published_unix"], version_key(c["version"])), reverse=True)
    return candidates[0]


def list_game_patches(news_items: list[dict[str, Any]], limit: int = 20) -> list[dict[str, Any]]:
    """Unique patch versions from news, newest first."""
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    # Collect then sort
    raw: list[dict[str, Any]] = []
    for item in news_items:
        title = item.get("title") or ""
        version = extract_patch_version_from_title(title)
        if not version or not is_live_patch_announcement(title):
            continue
        date_unix = item.get("date")
        if date_unix is None:
            continue
        published = datetime.fromtimestamp(int(date_unix), tz=timezone.utc)
        raw.append(
            {
                "version": version,
                "title": title,
                "published_at": published.isoformat().replace("+00:00", "Z"),
                "published_unix": int(date_unix),
                "url": item.get("url") or "",
            }
        )
    raw.sort(key=lambda c: c["published_unix"], reverse=True)
    for c in raw:
        if c["version"] in seen:
            continue
        seen.add(c["version"])
        out.append(c)
        if len(out) >= limit:
            break
    return out


def notes_mention_patch(notes: str, patch_version: str) -> bool:
    """True if release body/name clearly references this patch version."""
    if not notes or not patch_version:
        return False
    # Prefer explicit "patch 2.31" / "support for 2.31" style; bare version match
    # is allowed but we require nearby support/patch context when version is short.
    text = notes
    pat = patch_mention_pattern(patch_version)
    if not pat.search(text):
        # Try parent version: notes may say "2.3" when patch is "2.31" only if
        # we are checking exact — do NOT fuzzy-match 2.3 for 2.31.
        return False
    # Extra honesty: require that a match for a minor like "2.3" isn't only
    # matching inside "2.31". The word-boundary pattern already handles that
    # for \b2\.3\b vs 2.31.
    return True


_TEST_TAG_RE = re.compile(r"[-_.+](?:test|testing|sign|nightly|ci)\d*$", re.I)
_TEST_NAME_RE = re.compile(r"\btest(?:ing)?\s+(?:release|build)\b|\bfor\s+(?:testing|validat\w*)\b|\bdo not use\b", re.I)


def is_effectively_prerelease(r: dict[str, Any]) -> bool:
    """True for GitHub prereleases and for "stable" releases that are really
    test/CI builds (e.g. MobiFlight's "Test Release for validating Code
    Signing", tag 11.3.1.1-sign01), which must not count as post-patch support."""
    if r.get("prerelease"):
        return True
    tag = (r.get("tag_name") or "").strip()
    name = (r.get("name") or "").strip()
    return bool(_TEST_TAG_RE.search(tag) or _TEST_NAME_RE.search(name))


def pick_latest_stable_release(releases: list[dict[str, Any]]) -> Optional[dict[str, Any]]:
    """Prefer the newest non-prerelease; fall back to newest including prereleases."""
    stables = [r for r in releases if not is_effectively_prerelease(r) and not r.get("draft")]
    pool = stables if stables else [r for r in releases if not r.get("draft")]
    if not pool:
        return None

    def key(r: dict[str, Any]) -> datetime:
        return parse_iso(r.get("published_at")) or datetime.fromtimestamp(0, tz=timezone.utc)

    pool = sorted(pool, key=key, reverse=True)
    return pool[0]


def determine_framework_status(
    *,
    release_published_at: Optional[str],
    release_notes: str,
    release_tag: str,
    patch_version: str,
    patch_published_at: str,
    mention_fn=None,
) -> dict[str, Any]:
    """
    Decide status for one framework relative to the latest game patch.

    Returns dict with status, reasons, and evidence flags.
    """
    release_dt = parse_iso(release_published_at)
    patch_dt = parse_iso(patch_published_at)
    combined_notes = f"{release_tag or ''}\n{release_notes or ''}"
    if mention_fn is not None:
        mentions = bool(mention_fn(combined_notes))
    else:
        mentions = notes_mention_patch(combined_notes, patch_version) if patch_version else False
    patch_version = patch_version or "(unnumbered)"

    newer_than_patch = False
    if release_dt and patch_dt:
        newer_than_patch = release_dt >= patch_dt

    # A match through a declared range/series ("v1.4.x", "Update to RimWorld 1.6") never names the exact build.
    nums = re.findall(r"\d+(?:\.\d+)*", patch_version)
    via_range = bool(mentions and nums and nums[-1] not in combined_notes)
    if mentions and newer_than_patch:
        status = STATUS_UPDATED
        reason = (
            f"Latest release notes declare support for a version series/range that includes {patch_version}, "
            f"and the release is on/after the patch date." if via_range else
            f"Latest release notes mention patch {patch_version} "
            f"and the release is on/after the patch date."
        )
    elif mentions and not newer_than_patch:
        # Notes cover the patch but are dated earlier (series support, scheduled release or wrong clock) —
        # still treat as updated if explicit support exists.
        status = STATUS_UPDATED
        reason = (
            f"Release notes declare support for a version series/range that includes {patch_version}, "
            f"even though the release predates this build." if via_range else
            f"Release notes mention patch {patch_version}, "
            f"even though the release timestamp is before the patch announcement."
        )
    elif newer_than_patch:
        status = STATUS_LIKELY
        reason = (
            f"Latest release is newer than patch {patch_version}, "
            f"but notes do not explicitly mention that version."
        )
    else:
        status = STATUS_UNKNOWN
        if release_dt and patch_dt:
            reason = (
                f"Latest release predates patch {patch_version}; "
                f"compatibility is unverified — check the project page."
            )
        else:
            reason = "Insufficient date or version evidence to assess compatibility."

    return {
        "status": status,
        "reason": reason,
        "mentions_patch": mentions,
        "newer_than_patch": newer_than_patch,
    }


def status_for_patch_history(
    *,
    releases: list[dict[str, Any]],
    patch_version: str,
    patch_published_at: str,
    mention_fn=None,
    line_tag: Optional[str] = None,
) -> dict[str, Any]:
    """
    For a historical patch, find the best matching release evidence:
    prefer a release that mentions the patch; else the first release on/after the patch.

    Also returns timing facts for the history page: ``first_release_tag``/``first_release_at`` (earliest stable
    release on/after the patch, whether or not it names it) and ``data_from`` (oldest release in the fetched list,
    so the page can tell "no release" apart from "older than the release data we have"). ``line_tag`` (the current
    stable tag) skips mentions on a separate maintenance line, e.g. tModLoader's 1.3-legacy v0.11.x builds.
    """
    patch_dt = parse_iso(patch_published_at)
    mentioned = []
    after = []
    data_from = None
    for r in releases:
        if r.get("draft"):
            continue
        tag = r.get("tag_name") or ""
        body = r.get("body") or ""
        pub = r.get("published_at")
        notes = f"{tag}\n{body}"
        hit = mention_fn(notes) if mention_fn is not None else notes_mention_patch(notes, patch_version)
        in_line = line_tag is None or same_release_line(tag, line_tag)
        if hit and in_line:
            mentioned.append(r)
        rdt = parse_iso(pub)
        if rdt and (data_from is None or rdt < data_from):
            data_from = rdt
        if patch_dt and rdt and rdt >= patch_dt and in_line and not is_effectively_prerelease(r):
            after.append(r)
    after.sort(key=lambda r: parse_iso(r.get("published_at")) or datetime.fromtimestamp(0, tz=timezone.utc))
    timing = {
        "first_release_tag": after[0].get("tag_name") if after else None,
        "first_release_at": after[0].get("published_at") if after else None,
        "data_from": data_from.isoformat().replace("+00:00", "Z") if data_from else None,
        "first_mention_tag": None,
        "first_mention_at": None,
    }
    # Earliest release that names the patch, published no earlier than 2 days before it (prep releases for an
    # announced patch count; a years-older release that happens to contain the version string does not).
    if patch_dt:
        lead = patch_dt - timedelta(days=2)
        named = sorted((r for r in mentioned if not is_effectively_prerelease(r)
                        and (parse_iso(r.get("published_at")) or lead - timedelta(days=1)) >= lead),
                       key=lambda r: parse_iso(r.get("published_at")))
        if named:
            timing["first_mention_tag"] = named[0].get("tag_name")
            timing["first_mention_at"] = named[0].get("published_at")

    if mentioned:
        # Newest mention
        mentioned.sort(
            key=lambda r: parse_iso(r.get("published_at"))
            or datetime.fromtimestamp(0, tz=timezone.utc),
            reverse=True,
        )
        r = mentioned[0]
        return {
            "status": STATUS_UPDATED,
            "release_tag": r.get("tag_name"),
            "release_published_at": r.get("published_at"),
            "mentions_patch": True,
            **timing,
        }

    if after:
        after.sort(
            key=lambda r: parse_iso(r.get("published_at"))
            or datetime.fromtimestamp(0, tz=timezone.utc),
        )
        r = after[0]  # earliest after patch
        return {
            "status": STATUS_LIKELY,
            "release_tag": r.get("tag_name"),
            "release_published_at": r.get("published_at"),
            "mentions_patch": False,
            **timing,
        }

    return {
        "status": STATUS_UNKNOWN,
        "release_tag": None,
        "release_published_at": None,
        "mentions_patch": False,
        **timing,
    }


FRAMEWORKS = [
    {
        "id": "cet",
        "name": "Cyber Engine Tweaks",
        "short": "CET",
        "repo": "maximegmd/CyberEngineTweaks",
        "url": "https://github.com/maximegmd/CyberEngineTweaks",
    },
    {
        "id": "red4ext",
        "name": "RED4ext",
        "short": "RED4ext",
        "repo": "WopsS/RED4ext",
        "url": "https://github.com/WopsS/RED4ext",
    },
    {
        "id": "redscript",
        "name": "redscript",
        "short": "redscript",
        "repo": "jac3km4/redscript",
        "url": "https://github.com/jac3km4/redscript",
    },
    {
        "id": "archive-xl",
        "name": "ArchiveXL",
        "short": "ArchiveXL",
        "repo": "psiberx/cp2077-archive-xl",
        "url": "https://github.com/psiberx/cp2077-archive-xl",
    },
    {
        "id": "tweak-xl",
        "name": "TweakXL",
        "short": "TweakXL",
        "repo": "psiberx/cp2077-tweak-xl",
        "url": "https://github.com/psiberx/cp2077-tweak-xl",
    },
    {
        "id": "codeware",
        "name": "Codeware",
        "short": "Codeware",
        "repo": "psiberx/cp2077-codeware",
        "url": "https://github.com/psiberx/cp2077-codeware",
    },
]


def determine_with_lineage(
    *,
    release_published_at: Optional[str],
    release_notes: str,
    release_tag: str,
    patch_version: str,
    patch_published_at: str,
    lineage_mention_tags: list[str],
    mention_fn=None,
) -> dict[str, Any]:
    """
    Like determine_framework_status, but if the latest notes omit the version while
    a post-patch release in the same project declared support, treat as Updated
    when the latest release is still on/after the patch.
    """
    base = determine_framework_status(
        release_published_at=release_published_at,
        release_notes=release_notes,
        release_tag=release_tag,
        patch_version=patch_version,
        patch_published_at=patch_published_at,
        mention_fn=mention_fn,
    )
    if base["status"] == STATUS_UPDATED:
        return base
    if base["newer_than_patch"] and lineage_mention_tags:
        return {
            "status": STATUS_UPDATED,
            "reason": (
                f"Latest release is on/after patch {patch_version}; "
                f"an earlier post-patch release ({', '.join(lineage_mention_tags)}) "
                f"explicitly mentioned that version."
            ),
            "mentions_patch": True,
            "newer_than_patch": True,
        }
    return base


# ---------------------------------------------------------------------------
# Multi-game helpers
# ---------------------------------------------------------------------------

def detect_patch(title: str, rule: dict[str, Any], body: str = "") -> Optional[dict[str, Any]]:
    """
    Generic Steam-announcement patch detector driven by a per-game rule:
      include: regex the title must match
      exclude: regex that disqualifies the title (teasers, betas, CK updates…)
      version: regex whose group(1) is the version (optional)
      label:   format string for display, using {v} (version) or {date}
      version_body: regex for group(1) in the post body, used only when the title has no version
    Returns {"version": str|None, "label_hint": str} or None.
    """
    if not title:
        return None
    t = title.strip()
    if rule.get("exclude") and re.search(rule["exclude"], t, re.I):
        return None
    if not re.search(rule["include"], t, re.I):
        return None
    version = None
    if rule.get("version"):
        m = re.search(rule["version"], t, re.I)
        if m:
            version = m.group(1)
    if not version and rule.get("version_body") and body:
        m = re.search(rule["version_body"], body, re.I)
        if m:
            version = m.group(1)
    if rule.get("require_version") and not version:
        return None
    return {"version": version}


def notes_cover_version(notes: str, version: Optional[str], series_depth: Optional[int] = None) -> bool:
    """
    True when notes explicitly declare a version range that contains `version`:
      - wildcard ranges such as "v1.4.x" / "1.x" (any game), e.g. BLSE "For v1.0.x/.../v1.4.x" covers 1.4.8;
      - for games whose mod compatibility is declared per release series (series_depth, e.g. RimWorld's
        About.xml supportedVersions use major.minor), an explicit "RimWorld 1.6" / "update to 1.6" covers
        build 1.6.4850. Bare numbers without that context never count.
    """
    if not notes or not version or not re.fullmatch(r"\d+(?:\.\d+)+", version):
        return False
    parts = version.split(".")
    for i in range(1, len(parts)):
        pre = r"\.".join(map(re.escape, parts[:i]))
        if re.search(rf"(?<![\w.])v?{pre}\.[x*](?![\w.])", notes, re.I):
            return True
    if series_depth and len(parts) > series_depth:
        series = r"\.".join(map(re.escape, parts[:series_depth]))
        ctx = r"(?:rimworld|update(?:d)?\s+(?:to|for)|support(?:s|ed)?(?:\s+for)?|compatible\s+with|for)"
        if re.search(rf"(?i)\b{ctx}\s+v?{series}(?![\w.]|\.\d)", notes):
            return True
    return False


def make_mention_fn(version: Optional[str], template: Optional[str], series_depth: Optional[int] = None):
    """Build a notes->bool matcher for a patch version (None => never matches)."""
    if not version:
        return lambda _notes: False
    if template:
        rx = re.compile(template.format(v=re.escape(version)), re.I)
        base = lambda notes: bool(rx.search(notes or ""))
    else:
        base = lambda notes: notes_mention_patch(notes or "", version)
    return lambda notes: base(notes) or notes_cover_version(notes or "", version, series_depth)


def list_patches_generic(news_items: list[dict[str, Any]], rule: dict[str, Any], limit: int = 15) -> list[dict[str, Any]]:
    """Patch announcements newest first, de-duplicated by version/label."""
    raw = []
    for item in news_items:
        title = item.get("title") or ""
        d = detect_patch(title, rule, item.get("contents") or "")
        if not d or item.get("date") is None:
            continue
        published = datetime.fromtimestamp(int(item["date"]), tz=timezone.utc)
        date_s = published.strftime("%Y-%m-%d")
        v = d["version"]
        if v:
            label = (rule.get("label") or "{v}").format(v=v, date=date_s, title=title)
        else:
            label = (rule.get("label_noversion") or "{date}").format(date=date_s, title=title)
        raw.append(
            {
                "version": v,
                "label": label.strip(),
                "title": title,
                "published_at": published.isoformat().replace("+00:00", "Z"),
                "published_unix": int(item["date"]),
                "url": item.get("url") or "",
            }
        )
    raw.sort(key=lambda c: c["published_unix"], reverse=True)
    seen: set[str] = set()
    out = []
    for c in raw:
        key = c["label"]
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
        if len(out) >= limit:
            break
    return out


def overall_verdict(statuses: list[str]) -> str:
    """Game-level verdict = the weakest status among auto-tracked frameworks."""
    if not statuses:
        return STATUS_UNKNOWN
    if any(s == STATUS_UNKNOWN for s in statuses):
        return STATUS_UNKNOWN
    if any(s == STATUS_LIKELY for s in statuses):
        return STATUS_LIKELY
    return STATUS_UPDATED


# --- Minecraft -------------------------------------------------------------

def neoforge_versions_for(mc_version: str, versions: list[str]) -> list[str]:
    """
    NeoForge versions targeting a Minecraft release.
    Old scheme: MC 1.21.4 -> 21.4.x, MC 1.21 -> 21.0.x.
    New scheme (MC 26.x): MC 26.3 -> 26.3.0.x, MC 26.1.2 -> 26.1.2.x.
    """
    parts = mc_version.split(".")
    if parts[0] == "1" and len(parts) >= 2:
        minor = parts[1]
        patch = parts[2] if len(parts) > 2 else "0"
        prefix = f"{minor}.{patch}."
        return [v for v in versions if v.startswith(prefix)]
    if len(parts) == 2:
        prefixes = (f"{mc_version}.0.",)
    else:
        prefixes = (f"{mc_version}.",)
    return [v for v in versions if v.startswith(prefixes)]


def loader_support_status(*, has_stable: bool, has_any: bool, what: str, mc_version: str) -> dict[str, str]:
    """Map 'a build exists for this MC version' evidence to the honest statuses."""
    if has_stable:
        return {"status": STATUS_UPDATED, "reason": f"{what} publishes a stable build for Minecraft {mc_version}."}
    if has_any:
        return {
            "status": STATUS_LIKELY,
            "reason": f"{what} has only beta/latest (not recommended/stable) builds for Minecraft {mc_version}.",
        }
    return {"status": STATUS_UNKNOWN, "reason": f"No {what} build found for Minecraft {mc_version} yet."}


# ---------------------------------------------------------------------------
# User-facing verdicts (v3): friendlier labels, patch-sensitivity, time signal
# ---------------------------------------------------------------------------

V_SAFE = "Safe"
V_LIKELY = "Likely safe"
V_WAIT = "Just patched, wait"
V_BROKEN = "Breakage reported"
V_NOT_PORTED = "Not ported yet"
V_NODATA = "No data"
V_AGNOSTIC = "Not affected by patches"
V_MANUAL = "Check manually"

# Lower = worse. Only these participate in the game verdict.
VERDICT_RANK = {V_BROKEN: 0, V_NOT_PORTED: 1, V_WAIT: 2, V_NODATA: 3, V_LIKELY: 4, V_SAFE: 5}

FRESH_PATCH_DAYS = 7

BREAK_WORD_RE = re.compile(
    r"(?i)\b(crash\w*|broken|breaks?|not working|doesn'?t work|does not work|won'?t (?:load|launch|start)|"
    r"fails? to (?:load|launch|start|initiali[sz]e)|compat[ai]bility (?:issue|problem|error)s?|incompat[ai]b\w*|not compatible|stopped working)\b"
)
PATCH_WORD_RE = re.compile(r"(?i)\b(patch|update[ds]?|hotfix|new version|game version|latest version|runtime)\b")


def is_breakage_title(title: str, patch_version: Optional[str] = None) -> bool:
    """Issue title reports breakage *tied to a game update* (both signals required)."""
    if not title or not BREAK_WORD_RE.search(title):
        return False
    if PATCH_WORD_RE.search(title):
        return True
    if patch_version and re.search(rf"(?<![\w.]){re.escape(patch_version)}(?![\w])", title, re.I):
        return True
    # "compatibility issues with R.E.P.O. v0.5.0" while the game is on 0.5.4: same series, so the same break.
    series = re.match(r"(\d+\.\d+)\.\d+$", patch_version or "")
    return bool(series and re.search(rf"\b(?:with|on|in)\s+[A-Za-z][^,;()]{{0,30}}?\bv?{re.escape(series.group(1))}(?:\.\d+)?(?![\w.])", title, re.I))


def patch_age_days(patch_published_at: str, now: Optional[datetime] = None) -> float:
    dt = parse_iso(patch_published_at)
    if not dt:
        return 0.0
    now = now or datetime.now(timezone.utc)
    return (now - dt).total_seconds() / 86400


CONFIRM_LABEL_RE = re.compile(r"(?i)\b(bug|confirmed|regression|crash|broken|critical)\b")


def confirmed_breakage(reports: list[dict]) -> list[dict]:
    """A lone, unlabeled issue from one user is a lead, not evidence. Treat reports as confirmed when a
    maintainer labeled one as a bug/regression, others +1'd it, or several independent reports exist."""
    if not reports:
        return []
    if len(reports) >= 2:
        return reports
    return [r for r in reports if any(CONFIRM_LABEL_RE.search(l) for l in r.get("labels", []))
            or r.get("thumbs_up", 0) >= 2]


def user_verdict(
    *,
    base_status: Optional[str],
    age_days: float,
    sensitive: bool = True,
    breakage: Optional[list] = None,
    official_support: bool = False,
    has_error: bool = False,
    absence_is_definitive: bool = False,
) -> str:
    """
    Map evidence to a user-facing label.
      base_status: STATUS_UPDATED / STATUS_LIKELY / STATUS_UNKNOWN from release evidence
      breakage: open issues reporting update breakage filed since the patch (after latest release)
      official_support: maintainer's official page lists support for the current runtime
      absence_is_definitive: (Minecraft) no build for this version means it's genuinely unsupported
    """
    if not sensitive:
        return V_AGNOSTIC
    if has_error or base_status is None:
        return V_NODATA
    if base_status == STATUS_UPDATED or official_support:
        return V_SAFE
    if breakage:
        return V_BROKEN
    if base_status == STATUS_LIKELY:
        return V_LIKELY
    # No release since the patch.
    if age_days < FRESH_PATCH_DAYS:
        return V_WAIT
    if absence_is_definitive:
        return V_NOT_PORTED
    return V_LIKELY


def unconfirmed_fix(fw: dict[str, Any], check: dict[str, Any]) -> dict[str, Any]:
    """A release newer than a hand-checked breakage report: at best Likely safe until someone re-checks it."""
    fw = dict(fw)
    if VERDICT_RANK[V_LIKELY] < VERDICT_RANK[fw["status"]]:
        fw["status"] = V_LIKELY
    tag = f" ({fw['release_tag']})" if fw.get("release_tag") else ""
    note = (f"Players reported problems with {fw.get('name') or fw.get('id')} before its newest release{tag}. "
            "ModSafe hasn’t confirmed yet whether that release fixes them.")
    fw["reason"] = f"{fw.get('reason') or ''} {note}".strip()
    fw["unconfirmed_fix"] = {"note": note, "checked": check.get("checked"), "sources": check.get("sources")}
    return fw


def apply_hand_checks(frameworks: list[dict[str, Any]], latest: dict[str, Any], checks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Fold sourced, hand-checked findings into framework verdicts (data/manual/hand-checks.json).

    For evidence the automatic sources can't see: an author who never published a release for the current game
    version (Skyrim Engine Fixes on 1.7.104), or breakage reported only in Steam Workshop comments (EU5 CMF on 1.4).
    A check only ever lowers a verdict, and it expires by itself when the game's current patch label changes or the
    framework publishes anything newer than `release_at_check` (so a fix is picked up without anyone editing it).
    A newer release doesn't prove reported breakage is fixed, so that case is capped at Likely safe and says so."""
    by_fw = {c["framework"]: c for c in checks or [] if c.get("framework")}
    out = []
    for fw in frameworks:
        c = by_fw.get(fw.get("id"))
        rel, cap = parse_iso(fw.get("release_published_at")), parse_iso((c or {}).get("release_at_check"))
        same_patch = c and (c.get("patch_label") == latest.get("label")
                            or (c.get("patch_series") and c.get("patch_series") == latest.get("series")))
        active = (same_patch and c.get("status") in VERDICT_RANK
                  and (rel is None or cap is None or rel <= cap) and fw.get("status") in VERDICT_RANK)
        if not active:
            if (same_patch and c.get("status") == V_BROKEN and rel and cap and rel > cap and fw.get("status") in VERDICT_RANK):
                fw = unconfirmed_fix(fw, c)
            out.append(fw)
            continue
        fw = dict(fw)
        if VERDICT_RANK[c["status"]] < VERDICT_RANK[fw["status"]]:
            fw["status"] = c["status"]
        fw["reason"] = (fw.get("reason") or "") + f" Hand-checked {c['checked']}: {c['text']}"
        fw["hand_check"] = {k: c.get(k) for k in ("status", "checked", "text", "sources")}
        if c.get("summary"):  # one line for the top of the page when "X broke after <patch>" would be inaccurate
            fw["hand_check"]["summary"] = c["summary"]
        out.append(fw)
    return out


def game_verdict(labels: list[str]) -> str:
    ranked = [l for l in labels if l in VERDICT_RANK]
    if not ranked:
        return V_NODATA
    return min(ranked, key=lambda l: VERDICT_RANK[l])


def history_label(base_status: str) -> str:
    return {STATUS_UPDATED: V_SAFE, STATUS_LIKELY: V_LIKELY}.get(base_status, "No post-patch release")


SILVERLOCK_RE = [
    # F4SE: "Fallout 4 runtime 1.11.240 - build: 0.7.9"
    re.compile(r"runtime\s+(\d+(?:\.\d+)+)\s*-\s*build:?\s*(\d+(?:\.\d+)+)", re.I),
    # SKSE: "build 2.3.1 (game version 1.7.104)"
    re.compile(r"build\s+(\d+(?:\.\d+)+)\s*\(game version\s+(\d+(?:\.\d+)+)\)", re.I),
]


def parse_silverlock(text: str) -> Optional[dict[str, str]]:
    """First (current) runtime/build pair on an ianpatt silverlock.org page."""
    best = None
    for i, rx in enumerate(SILVERLOCK_RE):
        m = rx.search(text or "")
        if m and (best is None or m.start() < best[0]):
            runtime, build = (m.group(1), m.group(2)) if i == 0 else (m.group(2), m.group(1))
            best = (m.start(), {"runtime": runtime, "build": build})
    return best[1] if best else None


MANUAL_STALE_DAYS = 14


def manual_hook_verdict(*, supported: list[str], current, patch_age: float, verified_age: float,
                        build_ages: Optional[dict[str, float]] = None) -> dict[str, str]:
    """Verdict for a hand-maintained 'supported builds' record (e.g. Script Hook V).

    `current` is a list of builds or a dict edition -> build (e.g. {"legacy": ..., "enhanced": ...}); with a dict the
    reason names each edition, so one edition lagging (GTA V Enhanced) is not hidden behind the other. `build_ages`
    (edition -> days since that build went live) decides "wait" vs "not ported" per missing build."""
    named = isinstance(current, dict)
    items = list(current.items()) if named else [(None, b) for b in current]
    def lbl(ed, b):
        return f"{ed.title()} {b}" if ed else b
    missing = [(ed, b) for ed, b in items if b not in supported]
    if not missing:
        if verified_age > MANUAL_STALE_DAYS:
            return {"status": V_LIKELY, "reason": f"Supported builds matched the game when last checked, but that was {int(verified_age)} days ago."}
        return {"status": V_SAFE, "reason": "Supports the current game build(s): " + ", ".join(lbl(e, b) for e, b in items) + "."}
    ok = [(ed, b) for ed, b in items if b in supported]
    prefix = ("Supports " + ", ".join(lbl(e, b) for e, b in ok) + ". ") if ok else ""
    ages = [(build_ages or {}).get(ed, patch_age) if ed else patch_age for ed, _ in missing]
    if min(ages) < FRESH_PATCH_DAYS:
        return {"status": V_WAIT, "reason": prefix + "No build yet for " + ", ".join(lbl(e, b) for e, b in missing) + "; the update is under a week old."}
    return {"status": V_NOT_PORTED, "reason": prefix + "No build yet for " + ", ".join(lbl(e, b) for e, b in missing) + "."}


def apply_unlisted_reports(v: dict[str, Any], *, supported: list[str], current: dict[str, str],
                           reports: Optional[dict[str, dict]]) -> dict[str, Any]:
    """"Not listed by the author" isn't "doesn't run". When every unsupported build has sourced player reports of the
    hook running on it, "Not ported yet" becomes "Likely safe" with a note. Tied to exact builds, so it lapses alone."""
    missing = [b for b in current.values() if b not in supported]
    if v["status"] != V_NOT_PORTED or not missing or any(b not in (reports or {}) for b in missing):
        return v
    reps = [reports[b] for b in missing]
    return {"status": V_LIKELY, "reason": " ".join(r["reason"] for r in reps),
            "player_reports": {"note": " ".join(r["note"] for r in reps), "checked": max(r["checked"] for r in reps),
                               "sources": [u for r in reps for u in r.get("sources", [])]}}


def manual_build_drift(recorded: Optional[dict[str, str]], public: dict[str, Optional[dict]]) -> list[dict[str, Any]]:
    """Editions whose Steam public build (PICS) differs from the buildid recorded at the last manual check.
    Unknown/failed lookups and editions with no recorded buildid are ignored (never invent a change)."""
    out = []
    for ed, b in (public or {}).items():
        rec = (recorded or {}).get(ed)
        if not b or not rec or not b.get("buildid") or str(b["buildid"]) == str(rec):
            continue
        out.append({"edition": ed, "buildid": str(b["buildid"]), "recorded": str(rec), "published_at": b["published_at"]})
    return out


def apply_build_drift(v: dict[str, str], drift: list[dict[str, Any]]) -> dict[str, str]:
    """Hold a hook verdict when Steam shipped a build the manual record doesn't know about: never claim support for it.
    A verdict that is already "Not ported yet" (a recorded build is still unsupported past the grace week) stays put
    and only gains the note, so an unrecorded later build can't keep the page on "Just patched, wait" indefinitely."""
    for d in drift:
        note = (f" Steam's public {d['edition'].title()} build changed on {d['published_at'][:10]} (build {d['buildid']}) "
                "after the last manual check; Script Hook V support for it is unconfirmed")
        if v["status"] == V_NOT_PORTED:
            v = {"status": V_NOT_PORTED, "reason": v["reason"] + note + "."}
        else:
            v = {"status": V_WAIT, "reason": v["reason"] + note + ", so hold that update."}
    return v


def merge_silent_patches(patches: list[dict[str, Any]], silent: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Add hand-maintained, sourced updates that shipped without a Steam announcement (hotfixes posted on Discord,
    or mentioned only in later dev posts). Only entries with a valid date are inserted, a label
    already present is never duplicated, and the result stays newest-first.
    """
    have = {p["label"] for p in patches}
    out = list(patches)
    for sp in silent or []:
        dt = parse_iso(sp.get("published_at"))
        if not dt or sp.get("label") in have:
            continue
        out.append({"version": sp.get("version"), "label": sp["label"], "title": sp.get("title") or sp["label"],
                    "published_at": dt.isoformat().replace("+00:00", "Z"), "published_unix": int(dt.timestamp()),
                    "url": sp.get("url") or "", "silent": True, "sources": sp.get("sources", [])})
    out.sort(key=lambda c: c["published_unix"], reverse=True)
    return out


def same_release_line(tag: Optional[str], latest_tag: Optional[str]) -> bool:
    """True unless both tags have numeric versions with different major numbers (a separate maintenance branch)."""
    def major(t):
        m = re.search(r"(\d+)(?:\.\d+)", t or "")
        return int(m.group(1)) if m else None
    a, b = major(tag), major(latest_tag)
    return a is None or b is None or a == b


UNANNOUNCED_DEDUPE_DAYS = 2


def parse_steam_public_build(info: dict, appid) -> Optional[dict[str, Any]]:
    """Public-branch build from api.steamcmd.net/v1/info/<appid> (Steam PICS). None if absent/malformed."""
    try:
        if info.get("status") != "success":
            return None
        b = info["data"][str(appid)]["depots"]["branches"]["public"]
        ts = int(b["timeupdated"])
    except (KeyError, TypeError, ValueError):
        return None
    if ts <= 0:
        return None
    return {"buildid": str(b.get("buildid") or ""), "timeupdated": ts,
            "published_at": datetime.fromtimestamp(ts, tz=timezone.utc).isoformat().replace("+00:00", "Z")}


def detect_unannounced_update(build: Optional[dict], patches: list[dict[str, Any]],
                              dedupe_days: float = UNANNOUNCED_DEDUPE_DAYS) -> Optional[dict[str, Any]]:
    """
    A Steam public build newer than the latest tracked patch, with no tracked patch (news or sourced silent patch)
    within `dedupe_days` of it, is an 'unannounced update'. It never carries a version number.
    """
    if not build or not patches:
        return None
    bdt = datetime.fromtimestamp(build["timeupdated"], tz=timezone.utc)
    latest = max(parse_iso(p.get("published_at")) or datetime.fromtimestamp(0, tz=timezone.utc) for p in patches)
    if (bdt - latest).total_seconds() <= dedupe_days * 86400:
        return None
    for p in patches:
        pdt = parse_iso(p.get("published_at"))
        if pdt and abs((bdt - pdt).total_seconds()) <= dedupe_days * 86400:
            return None
    return {"version": None, "label": f"Unannounced update {bdt:%Y-%m-%d}", "published_at": build["published_at"],
            "buildid": build.get("buildid"), "source": "Steam public branch (api.steamcmd.net / PICS)"}


def apply_unannounced(label: str, reason: str, *, sensitive: bool, release_published_at: Optional[str],
                      event: Optional[dict], now: Optional[datetime] = None) -> tuple[str, str]:
    """
    Conservative handling: a fresh unannounced build (< FRESH_PATCH_DAYS) puts patch-sensitive tools without a
    newer release on 'Just patched, wait'; an older one keeps the verdict (no breakage signal) but flags a recheck.
    """
    if not event or not sensitive or label in (V_BROKEN, V_NOT_PORTED, V_NODATA, V_AGNOSTIC, V_MANUAL):
        return label, reason
    edt = parse_iso(event["published_at"])
    rdt = parse_iso(release_published_at)
    if not edt or (rdt and rdt >= edt):
        return label, reason
    day = edt.strftime("%Y-%m-%d")
    if patch_age_days(event["published_at"], now) < FRESH_PATCH_DAYS:
        return V_WAIT, reason + (f" Steam's public build changed on {day} (build {event.get('buildid')}) with no "
                                 "announcement, and this tool hasn't released since; wait for confirmation.")
    return label, reason + (f" Note: Steam's public build changed on {day} (build {event.get('buildid')}) without an "
                            "announcement; this status reflects the last announced patch, so recheck if you hit problems.")


ATLAN_ENTRY_RE = re.compile(r'"(darkage)_steam_(\d{2})(\d{2})(\d{4})"')


def parse_atlan_config(text: str) -> list[str]:
    """Dated DOOM: The Dark Ages Steam entries in AtlanPatcher.txt ('darkage_steam_MMDDYYYY'), newest first, ISO dates.
    Invalid dates are ignored; '_patched' variants map to the same date."""
    out = set()
    for _, mm, dd, yyyy in ATLAN_ENTRY_RE.findall(text or "") + [
            (a, b, c, d) for a, b, c, d in re.findall(r'"(darkage)_steam_(\d{2})(\d{2})(\d{4})_patched"', text or "")]:
        try:
            out.add(datetime(int(yyyy), int(mm), int(dd)).strftime("%Y-%m-%d"))
        except ValueError:
            continue
    return sorted(out, reverse=True)


def atlan_verdict(*, newest_entry: Optional[str], build_published_at: str, now: Optional[datetime] = None) -> dict[str, str]:
    """Safe when the newest supported-build entry is dated on/after the Steam public build's date (UTC day);
    Just patched, wait when Steam has a newer build with no entry yet."""
    bdt = parse_iso(build_published_at)
    if not newest_entry or not bdt:
        return {"status": V_NODATA, "reason": "No dated Dark Ages entry found in the Atlan patcher config."}
    bday = bdt.strftime("%Y-%m-%d")
    if newest_entry >= bday:
        return {"status": V_SAFE, "reason": f"The Atlan patcher's supported-build list has an entry dated {newest_entry}, "
                                            f"on/after the current Steam build ({bday})."}
    age = patch_age_days(build_published_at, now)
    return {"status": V_WAIT, "reason": f"Steam build updated {bday}; the Atlan patcher's newest supported build is "
                                        f"dated {newest_entry}. Wait for an updated config (it is fetched automatically)."
                                        + (f" The build is {int(age)} days old." if age >= FRESH_PATCH_DAYS else "")}


# --- Steam Workshop games (Europa Universalis V): major vs hotfix by version series ---

WORKSHOP_VERSION_TAG_RE = re.compile(r"^\d+\.\d+$")
# A Workshop update this long before the release post still counts as "for" that release (builds can go live a few
# hours before the post). Anything older was built against the previous version or an open beta.
WORKSHOP_RELEASE_GRACE = timedelta(hours=24)


def version_series(version: Optional[str], depth: int = 2) -> Optional[str]:
    """'1.4.6' -> '1.4' (the major series EU5 mods declare in supported_game_version / Workshop tags)."""
    parts = re.findall(r"\d+", version or "")
    return ".".join(parts[:depth]) if len(parts) >= depth else None


def _vkey(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v or ""))


def series_release(patches: list[dict[str, Any]], series: Optional[str], depth: int = 2) -> Optional[dict[str, Any]]:
    """The first tracked patch of a series (e.g. 'Update 1.4' for 1.4.6): the release that changed the major version."""
    hits = [p for p in patches or [] if series and version_series(p.get("version"), depth) == series and parse_iso(p.get("published_at"))]
    return min(hits, key=lambda p: parse_iso(p["published_at"])) if hits else None


def rollback_branch(branches: list[str], version: Optional[str]) -> Optional[str]:
    """Newest numbered Steam branch older than the current version, e.g. 1.3.11 while 1.4.6 is live (EU5 keeps one
    branch per release). Open-beta branches and anything not purely numeric are ignored."""
    cur = _vkey(version or "")
    cands = [b for b in branches or [] if re.fullmatch(r"\d+(?:\.\d+)+", b) and _vkey(b) < cur]
    return max(cands, key=_vkey) if cands else None


def workshop_mod_verdict(*, tags: list[str], updated_at: Optional[str], series: Optional[str],
                         series_released_at: Optional[str], patch_label: str, is_major: bool,
                         ui: bool = False, now: Optional[datetime] = None) -> dict[str, Any]:
    """Verdict for one Workshop mod against the current game version series (e.g. EU5 1.4).

    A new major version (1.3 -> 1.4) changes the script and interface files mods replace, so a mod counts as ready
    only once it has a Workshop update on/after that release went live. A version tag alone isn't enough when the
    update predates the release (it was built against the open beta). Hotfixes within the series (1.4.5 -> 1.4.6)
    keep that verdict, with a caveat for interface mods."""
    vtags = sorted({t for t in tags or [] if WORKSHOP_VERSION_TAG_RE.match(t)}, key=_vkey)
    tagged = bool(series and series in vtags)
    udt, sdt = parse_iso(updated_at), parse_iso(series_released_at)
    if not udt or not sdt or not series:
        return {"status": V_NODATA, "reason": "No Workshop update time or game release date to compare.", "tagged": tagged,
                "version_tags": vtags}
    uday, sday = udt.strftime("%Y-%m-%d"), sdt.strftime("%Y-%m-%d")
    tag_txt = (f" It carries the {series} version tag." if tagged else
               f" Its Workshop version tags ({', '.join(vtags)}) don't include {series}." if vtags else
               " It doesn't use Workshop version tags.")
    hotfix = ((f" {patch_label} is a hotfix within {series}: it rarely breaks mods that already work on {series}, but this mod "
               "changes the interface (UI), and UI mods can still break when a hotfix touches the same files.") if ui else
              (f" {patch_label} is a hotfix within {series}; hotfixes rarely break mods that already work on {series}.")
              ) if not is_major else ""
    if udt >= sdt - WORKSHOP_RELEASE_GRACE:
        return {"status": V_LIKELY, "tagged": tagged, "version_tags": vtags,
                "reason": f"Updated on the Workshop on {uday}, after {series} went live on {sday}.{tag_txt}"
                          + ("" if tagged else " Support is inferred from the update date.") + hotfix}
    age = patch_age_days(series_released_at, now)
    before = f"Last Workshop update {uday}, before {series} went live on {sday}."
    if tagged:
        before += (f" It already carries the {series} version tag, but that build predates the release (open-beta era), "
                   f"so it isn't confirmed for the live {series}.")
    else:
        before += tag_txt
    if age < FRESH_PATCH_DAYS:
        return {"status": V_WAIT, "tagged": tagged, "version_tags": vtags,
                "reason": before + f" {series} is under a week old: wait for a post-release update."}
    if vtags and not tagged:
        return {"status": V_NOT_PORTED, "tagged": tagged, "version_tags": vtags,
                "reason": before + f" {int(age)} days on, the author hasn't declared {series} support."}
    return {"status": V_LIKELY, "tagged": tagged, "version_tags": vtags,
            "reason": before + f" {series} has been out {int(age)} days with no update needed so far; no breakage signal available." + hotfix}


# --- Satisfactory: ficsit.app (Satisfactory Mod Repository) SML compatibility ---

FICSIT_BAD_STATES = {"Broken": "Broken", "Damaged": "Damaged (partly broken)"}


def ficsit_compat_adjust(label: str, reason: str, compat: Optional[dict], *, min_cl: Optional[str] = None,
                         sensitive: bool = True) -> tuple[str, str]:
    """Fold ficsit.app's hand-set SML compatibility flag for the stable branch ('EA' in the API) into a verdict.

    'Broken'/'Damaged' is a breakage report by the repository's maintainers and always wins. 'Works' never upgrades a
    verdict: the flag carries no game version or date, so right after a patch it may not have been re-checked yet.
    The experimental branch ('EXP') is ignored. SML declares a *minimum* game changelist (CL); Steam doesn't expose
    the game's CL, so that number is reported but never used as proof of support."""
    if not sensitive or label in (V_NODATA, V_AGNOSTIC, V_MANUAL):
        return label, reason
    cl = (f" SML requires game build CL {min_cl.lstrip('>=') if min_cl else '?'} or newer (a minimum, not a match: "
          "Steam doesn't publish the game's CL, so ModSafe can't compare builds directly).") if min_cl else ""
    state = (compat or {}).get("state")
    note = ((compat or {}).get("note") or "").strip()
    if state in FICSIT_BAD_STATES:
        return V_BROKEN, (reason + f" ficsit.app marks SML as {FICSIT_BAD_STATES[state]} on the stable branch"
                          + (f": {note}" if note else ".") + cl)
    if state == "Works":
        tail = (" ficsit.app lists SML as Works on the stable branch, but that flag is set by hand and may not "
                "reflect this patch yet." if label == V_WAIT else " ficsit.app lists SML as Works on the stable branch.")
        return label, reason + tail + cl
    return label, reason + " ficsit.app has no compatibility flag for SML on the stable branch." + cl
