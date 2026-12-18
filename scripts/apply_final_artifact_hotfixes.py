#!/usr/bin/env python3
"""Apply guarded geometry hotfixes to the preserved Chełmek Explore dist artifact.

This is an artifact-level patcher, not recovered application source code. It intentionally
fails if the expected production-bundle snippets or map payload have changed.
"""

from __future__ import annotations

import base64
import gzip
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ENGINE = DIST / "assets" / "chelmekEngine-BnsjoO4I.js"
WORLD_MAP = DIST / "assets" / "world-map-data-Deg91p2Q.js"
SERVICE_WORKER = DIST / "sw.js"

MOTOR_ROAD_KINDS = {
    "primary",
    "secondary",
    "tertiary",
    "trunk",
    "residential",
    "unclassified",
    "living_street",
    "service",
    "track",
}


def read_text_preserve_lines(path: Path) -> str:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return handle.read()


def write_text_preserve_lines(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def replace_once_or_already(text: str, old: str, new: str, label: str) -> tuple[str, bool]:
    count = text.count(old)
    if count == 1:
        return text.replace(old, new, 1), True
    if count == 0 and new in text:
        return text, False
    raise SystemExit(f"ERROR: expected one known {label} snippet (found {count}).")


def point_segment_distance(px: float, pz: float, a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    dx, dz = b[0] - a[0], b[1] - a[1]
    denominator = dx * dx + dz * dz
    t = 0.0 if denominator == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / denominator))
    x, z = a[0] + t * dx, a[1] + t * dz
    return math.hypot(px - x, pz - z), t


def point_polyline_distance(px: float, pz: float, polyline: list[tuple[float, float]]) -> float:
    if len(polyline) == 1:
        return math.hypot(px - polyline[0][0], pz - polyline[0][1])
    return min(point_segment_distance(px, pz, a, b)[0] for a, b in zip(polyline, polyline[1:]))


def segment_intersection(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    d: tuple[float, float],
) -> tuple[float, float] | None:
    rx, rz = b[0] - a[0], b[1] - a[1]
    sx, sz = d[0] - c[0], d[1] - c[1]
    denominator = rx * sz - rz * sx
    if abs(denominator) < 1e-9:
        return None
    qx, qz = c[0] - a[0], c[1] - a[1]
    t = (qx * sz - qz * sx) / denominator
    u = (qx * rz - qz * rx) / denominator
    if -1e-7 <= t <= 1.0000001 and -1e-7 <= u <= 1.0000001:
        return a[0] + t * rx, a[1] + t * rz
    return None


def crossing_line_points(road: dict) -> list[tuple[float, float]]:
    coords = road.get("p", [])
    if len(coords) < 4 or len(coords) % 2:
        return []
    return list(zip(coords[::2], coords[1::2]))


def decode_world_map() -> tuple[dict, str]:
    text = read_text_preserve_lines(WORLD_MAP)
    match = re.fullmatch(r"var e=`([^`]*)`;export\{e as t\};\s*", text)
    if not match:
        raise SystemExit("ERROR: world-map module no longer matches the expected embedded gzip format.")
    payload = match.group(1)
    try:
        data = json.loads(gzip.decompress(base64.b64decode(payload, validate=True)))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"ERROR: cannot decode world-map payload: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("roads"), list) or not isinstance(data.get("points"), list):
        raise SystemExit("ERROR: world-map payload has an unexpected structure.")
    return data, text


def missing_crossing_points(data: dict) -> list[dict[str, float | str]]:
    crossings = [road for road in data["roads"] if road.get("ft") == "crossing"]
    existing_points = [point for point in data["points"] if point.get("k") == "crossing"]
    motor_roads = [
        (road, crossing_line_points(road))
        for road in data["roads"]
        if road.get("k") in MOTOR_ROAD_KINDS
    ]
    additions: list[dict[str, float | str]] = []

    for crossing in crossings:
        path = crossing_line_points(crossing)
        if len(path) < 2:
            continue
        if any(point_polyline_distance(point["x"], point["z"], path) <= 5.0 for point in existing_points):
            continue

        intersections: list[tuple[float, float]] = []
        for _, road_path in motor_roads:
            for a, b in zip(path, path[1:]):
                for c, d in zip(road_path, road_path[1:]):
                    point = segment_intersection(a, b, c, d)
                    if point is not None and all(math.hypot(point[0] - other[0], point[1] - other[1]) > 0.25 for other in intersections):
                        intersections.append(point)

        if len(intersections) != 1:
            raise SystemExit(
                "ERROR: a crossing footway without a nearby crossing point does not have exactly one "
                f"unambiguous road-centerline intersection (found {len(intersections)})."
            )
        x, z = round(intersections[0][0], 1), round(intersections[0][1], 1)
        if point_polyline_distance(x, z, path) > 0.15:
            raise SystemExit("ERROR: rounded crossing center is not on its mapped footway.")
        if any(point_polyline_distance(point["x"], point["z"], path) <= 5.0 for point in existing_points):
            raise SystemExit("ERROR: refusing to add a crossing center that duplicates an existing point.")
        additions.append({"x": x, "z": z, "k": "crossing"})
        existing_points.append(additions[-1])

    if additions and len(additions) != 7:
        raise SystemExit(f"ERROR: expected 7 missing crossing centers in the pinned build; found {len(additions)}.")
    if not additions and any(
        not any(point_polyline_distance(point["x"], point["z"], crossing_line_points(road)) <= 5.0 for point in existing_points)
        for road in crossings
    ):
        raise SystemExit("ERROR: map data is neither the expected original nor the fully patched artifact.")
    return additions


def encode_world_map(data: dict) -> str:
    raw = json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    payload = base64.b64encode(gzip.compress(raw, compresslevel=9, mtime=0)).decode("ascii")
    return f"var e=`{payload}`;export{{e as t}};"


def update_precache_revision(sw_text: str, url: str, artifact: Path) -> str:
    digest = hashlib.md5(artifact.read_bytes()).hexdigest()
    pattern = re.compile(
        r'("url"\s*:\s*"' + re.escape(url) + r'",\s*"revision"\s*:\s*)(?:null|"[a-f0-9]{32}")'
    )
    updated, count = pattern.subn(lambda match: match.group(1) + f'"{digest}"', sw_text)
    if count != 1:
        raise SystemExit(f"ERROR: expected exactly one Workbox entry for {url}; found {count}.")
    return updated


def main() -> None:
    engine_text = read_text_preserve_lines(ENGINE)
    engine_changes = 0

    engine_text, changed = replace_once_or_already(
        engine_text,
        "y/=x,b/=x;let S=-b*i,C=y*i,w=p+S*t.half",
        "y/=x,b/=x;let miter=1;if(s>0&&s<r-1){let dx=p-h,dz=m-g,len=Math.hypot(dx,dz)||1;dx/=len,dz/=len;miter=1/Math.max(.5,dx*y+dz*b)}let S=-b*i*miter,C=y*i*miter,w=p+S*t.half",
        "sidewalk miter",
    )
    engine_changes += int(changed)

    engine_text, changed = replace_once_or_already(
        engine_text,
        "h=s*1.8,g=c*1.8,_=n.hu(d,f)+a.yoff+.01;u.at(d,f).quad(d+p-h,_,f+m-g,d-p-h,_,f-m-g,d-p+h,_,f-m+g,d+p+h,_,f+m+g,0,1,0,0,0,1,1,W.ZEBRA,xo)",
        "h=s*1.8,g=c*1.8,x0=d+p-h,z0=f+m-g,x1=d-p-h,z1=f-m-g,x2=d-p+h,z2=f-m+g,x3=d+p+h,z3=f+m+g,y0=n.hu(x0,z0)+a.yoff+.015,y1=n.hu(x1,z1)+a.yoff+.015,y2=n.hu(x2,z2)+a.yoff+.015,y3=n.hu(x3,z3)+a.yoff+.015;u.at(d,f).quad(x0,y0,z0,x1,y1,z1,x2,y2,z2,x3,y3,z3,0,1,0,0,0,1,1,W.ZEBRA,xo)",
        "crosswalk terrain conformity",
    )
    engine_changes += int(changed)

    for old, new, label in (
        ("mn?7500:22e3", "mn?14e3:36e3", "vehicle total triangle budget"),
        ("mn?420:1100", "mn?600:1400", "vehicle wheel triangle cap"),
        ("mn?1600:4800", "mn?4e3:10e3", "vehicle mesh triangle cap"),
    ):
        engine_text, changed = replace_once_or_already(engine_text, old, new, label)
        engine_changes += int(changed)

    data, original_map_text = decode_world_map()
    additions = missing_crossing_points(data)
    if additions:
        data["points"].extend(additions)
        map_text = encode_world_map(data)
    else:
        map_text = original_map_text

    if engine_changes:
        write_text_preserve_lines(ENGINE, engine_text)
    if additions:
        write_text_preserve_lines(WORLD_MAP, map_text)

    sw_text = read_text_preserve_lines(SERVICE_WORKER)
    sw_text = update_precache_revision(sw_text, "assets/chelmekEngine-BnsjoO4I.js", ENGINE)
    sw_text = update_precache_revision(sw_text, "assets/world-map-data-Deg91p2Q.js", WORLD_MAP)
    write_text_preserve_lines(SERVICE_WORKER, sw_text)

    print(f"Engine hotfix snippets applied: {engine_changes} (0 means already present).")
    print(f"Missing crossing centers added: {len(additions)} (0 means already present).")
    print("Updated Workbox MD5 revisions for the engine and map payload.")


if __name__ == "__main__":
    main()
