#!/usr/bin/env python3
"""Validate the committed static production artifact used by GitHub Pages."""

from hashlib import md5
from html.parser import HTMLParser
from pathlib import Path
import base64
import gzip
import json
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
INDEX = DIST / "index.html"
NOT_FOUND = DIST / "404.html"
SW = DIST / "sw.js"
LAYOUT_FIX = DIST / "assets" / "chelmek-layout-fix.css"
ENGINE = DIST / "assets" / "chelmekEngine-BnsjoO4I.js"
WORLD_MAP = DIST / "assets" / "world-map-data-Deg91p2Q.js"


class AssetParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        candidates = ("src",) if tag == "script" else ("href",) if tag == "link" else ()
        for key in candidates:
            value = attributes.get(key)
            if value:
                self.references.append(value)


def require_precache_revision(path: str, artifact: Path) -> None:
    pattern = re.compile(
        r'\{\s*"url":\s*"' + re.escape(path) + r'",\s*"revision":\s*"([a-f0-9]{32})"\s*\}'
    )
    match = pattern.search(SW.read_text(encoding="utf-8"))
    if not match:
        raise SystemExit(f"ERROR: dist/sw.js does not precache {path} with an MD5 revision.")
    actual = md5(artifact.read_bytes()).hexdigest()
    if match.group(1) != actual:
        raise SystemExit(
            f"ERROR: stale service-worker revision for {path}: {match.group(1)} != {actual}."
        )


def validate_artifact_hotfixes() -> None:
    html = INDEX.read_text(encoding="utf-8")
    badge_markers = (
        'id="world-upgrade-badge"',
        "ŚWIAT CHEŁMEK+",
        "185 nowych obiektów",
    )
    missing_badge = [marker for marker in badge_markers if marker not in html]
    if missing_badge:
        raise SystemExit("ERROR: visible world-upgrade badge markers are missing: " + ", ".join(missing_badge))

    engine = ENGINE.read_text(encoding="utf-8")
    markers = (
        "miter=1/Math.max(.5,dx*y+dz*b)",
        "y0=n.hu(x0,z0)+a.yoff+.015",
        "mn?14e3:36e3",
        "mn?600:1400",
        "mn?4e3:10e3",
        "BATA_CHIMNEY_ARTIFACT_HOTFIX_V1",
        'new URL(`./tex_brick_facade_1796678363207-DA8r6q_i.jpg`,import.meta.url)',
        "const __bataX=-168.9,__bataZ=-43.5",
        "else if(e===`residential_postbox`)f(`postBox`",
    )
    missing = [marker for marker in markers if marker not in engine]
    if missing:
        raise SystemExit("ERROR: final-game engine hotfix markers are missing: " + ", ".join(missing))
    if not (DIST / "assets" / "tex_brick_facade_1796678363207-DA8r6q_i.jpg").is_file():
        raise SystemExit("ERROR: the local brick texture required by the Bata chimney model is missing.")

    text = WORLD_MAP.read_text(encoding="utf-8")
    match = re.fullmatch(r"var e=`([^`]*)`;export\{e as t\};\s*", text)
    if not match:
        raise SystemExit("ERROR: world-map module has an unexpected payload format.")
    try:
        world = json.loads(gzip.decompress(base64.b64decode(match.group(1), validate=True)))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"ERROR: cannot decode final-game world-map payload: {exc}") from exc
    crossing_ways = sum(road.get("ft") == "crossing" for road in world.get("roads", []))
    crossing_points = sum(point.get("k") == "crossing" for point in world.get("points", []))
    yard_points = [point for point in world.get("points", []) if point.get("src") == "residential-yard-v1"]
    yard_counts = {
        kind: sum(point.get("k") == kind for point in yard_points)
        for kind in ("bench", "residential_postbox", "bin", "recycling")
    }
    if crossing_ways != 42 or crossing_points < 77:
        raise SystemExit(
            f"ERROR: expected 42 crossing ways and at least 77 crossing points; "
            f"found {crossing_ways} and {crossing_points}."
        )
    if yard_counts["bench"] < 35 or yard_counts["residential_postbox"] != yard_counts["bench"] or yard_counts["bin"] < 12:
        raise SystemExit(
            "ERROR: residential-yard prop coverage is incomplete: "
            f"{yard_counts}."
        )


def main() -> None:
    if not INDEX.is_file() or INDEX.stat().st_size == 0:
        raise SystemExit("ERROR: dist/index.html is missing or empty; refusing to publish a different game.")

    html = INDEX.read_text(encoding="utf-8")
    parser = AssetParser()
    parser.feed(html)

    missing: list[str] = []
    for reference in parser.references:
        parsed = urlsplit(reference)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        relative = unquote(parsed.path).lstrip("/")
        target = (DIST / relative).resolve()
        if not target.is_relative_to(DIST.resolve()):
            missing.append(reference)
        elif not target.is_file():
            missing.append(reference)

    if missing:
        raise SystemExit("ERROR: dist/index.html references missing/unsafe files:\n  " + "\n  ".join(missing))

    if not list((DIST / "assets").glob("index-*.js")):
        raise SystemExit("ERROR: no Vite application entry bundle found under dist/assets/.")
    if not list((DIST / "assets").glob("index-*.css")):
        raise SystemExit("ERROR: no application stylesheet found under dist/assets/.")
    if not LAYOUT_FIX.is_file() or not any(
        urlsplit(reference).path.removeprefix("./").lstrip("/") == "assets/chelmek-layout-fix.css"
        for reference in parser.references
    ):
        raise SystemExit("ERROR: the documented layout hotfix is missing or not linked from index.html.")
    if not SW.is_file():
        raise SystemExit("ERROR: dist/sw.js is missing.")
    require_precache_revision("index.html", INDEX)
    require_precache_revision("assets/chelmek-layout-fix.css", LAYOUT_FIX)
    require_precache_revision("assets/chelmekEngine-BnsjoO4I.js", ENGINE)
    require_precache_revision("assets/world-map-data-Deg91p2Q.js", WORLD_MAP)
    require_precache_revision(
        "assets/tex_brick_facade_1796678363207-DA8r6q_i.jpg",
        DIST / "assets" / "tex_brick_facade_1796678363207-DA8r6q_i.jpg",
    )
    validate_artifact_hotfixes()

    if not (DIST / ".nojekyll").is_file():
        raise SystemExit("ERROR: dist/.nojekyll is missing.")
    if not NOT_FOUND.is_file():
        raise SystemExit("ERROR: dist/404.html is missing.")
    if NOT_FOUND.read_bytes() != INDEX.read_bytes():
        raise SystemExit("ERROR: dist/404.html must mirror the final index.html for Pages fallback.")

    print(f"OK: validated {len(parser.references)} HTML references in {INDEX.relative_to(ROOT)}")
    print("OK: final-game geometry and Bata chimney hotfixes, Workbox revisions, .nojekyll and 404.html are consistent")


if __name__ == "__main__":
    main()
