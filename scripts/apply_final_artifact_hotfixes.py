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
RESIDENTIAL_ROAD_KINDS = {"residential", "service", "unclassified", "living_street", "tertiary", "secondary"}
YARD_POINT_SOURCE = "residential-yard-v1"

BATA_CHIMNEY_PATCH = r"""
{
const __bataChimneyGroup=new b();
__bataChimneyGroup.name=`BATA_CHIMNEY_ARTIFACT_HOTFIX_V1`;
const __bataBrick=new he({color:0xffffff,roughness:.94,metalness:.01});
const __bataTrim=new he({color:0xc2b8a4,roughness:.9,metalness:.02});
const __bataDark=new he({color:0x282522,roughness:.96,metalness:.02});
const __bataFrustum=(rb,rt,height,segments,material,y,repeatY)=>{
const geometry=new ee();
const positions=new Float32Array((segments+1)*6);
const uvs=new Float32Array((segments+1)*4);
const indices=[];
for(let i=0;i<=segments;i++){
const angle=i/segments*Math.PI*2;
for(let row=0;row<2;row++){
const radius=row?rt:rb,index=i*2+row;
positions[index*3]=Math.cos(angle)*radius;
positions[index*3+1]=row*height;
positions[index*3+2]=Math.sin(angle)*radius;
uvs[index*2]=i/segments*5;
uvs[index*2+1]=row*repeatY;
}
}
for(let i=0;i<segments;i++){
const lower=i*2,next=lower+2;
indices.push(lower,lower+1,next,next,lower+1,next+1);
}
geometry.setAttribute(`position`,new be(positions,3));
geometry.setAttribute(`uv`,new be(uvs,2));
geometry.setIndex(indices);
geometry.computeVertexNormals();
const mesh=new H(geometry,material);
mesh.position.y=y;
mesh.castShadow=true;
mesh.receiveShadow=true;
__bataChimneyGroup.add(mesh);
return mesh;
};
__bataFrustum(4.6,4.05,3.5,24,__bataBrick,0,1.1);
__bataFrustum(4.05,2.35,36,32,__bataBrick,3.5,12.8);
__bataFrustum(2.76,2.68,.7,32,__bataTrim,32.1,.25);
__bataFrustum(2.62,2.55,.65,32,__bataTrim,33.05,.25);
__bataFrustum(2.48,2.62,1.1,32,__bataBrick,39.5,.4);
const __bataTop=new ee();
const __bataTopPositions=[0,0,0],__bataTopUvs=[.5,.5],__bataTopIndices=[];
for(let i=0;i<=32;i++){
const angle=i/32*Math.PI*2;
__bataTopPositions.push(Math.cos(angle)*2.1,0,Math.sin(angle)*2.1);
__bataTopUvs.push(.5+Math.cos(angle)*.5,.5+Math.sin(angle)*.5);
if(i>0)__bataTopIndices.push(0,i+1,i);
}
__bataTop.setAttribute(`position`,new be(new Float32Array(__bataTopPositions),3));
__bataTop.setAttribute(`uv`,new be(new Float32Array(__bataTopUvs),2));
__bataTop.setIndex(__bataTopIndices);
__bataTop.computeVertexNormals();
const __bataOpening=new H(__bataTop,__bataDark);
__bataOpening.position.y=40.6;
__bataChimneyGroup.add(__bataOpening);
const __bataSmoke=[];
for(let i=0;i<4;i++){
const material=new he({color:0x62686b,roughness:1,transparent:true,opacity:.12,depthWrite:false});
const puff=new H(new D(1,12,8),material);
puff.userData.gtaoIgnore=true;
__bataChimneyGroup.add(puff);
__bataSmoke.push({mesh:puff,material,index:i});
}
const __bataX=-168.9,__bataZ=-43.5;
__bataChimneyGroup.position.set(__bataX,Rn(__bataX,__bataZ,1e9)+6.5,__bataZ);
L.add(__bataChimneyGroup);
let __bataBrickTexture=null,__bataImage=new Image();
__bataImage.onload=()=>{
if(this.disposed)return;
__bataBrickTexture=new ChimneyCanvasTexture(__bataImage);
__bataBrickTexture.colorSpace=`srgb`;
__bataBrickTexture.wrapS=__bataBrickTexture.wrapT=1000;
__bataBrickTexture.anisotropy=Math.min(8,v.capabilities.getMaxAnisotropy());
__bataBrickTexture.needsUpdate=true;
__bataBrick.map=__bataBrickTexture;
__bataBrick.needsUpdate=true;
};
__bataImage.onerror=()=>console.error(`[ChelmekEngine] Failed to load local Bata chimney brick texture.`);
__bataImage.src=new URL(`./tex_brick_facade_1796678363207-DA8r6q_i.jpg`,import.meta.url).href;
let __bataSmokeRaf=0;
const __bataAnimateSmoke=()=>{
if(this.disposed)return;
const time=performance.now()*.001;
for(const puff of __bataSmoke){
const phase=(time*.095+puff.index*.25)%1;
puff.mesh.position.set(Math.sin(time*.22+puff.index)*.35,40.8+phase*6,Math.cos(time*.18+puff.index)*.28);
puff.mesh.scale.setScalar(.65+phase*1.55);
puff.material.opacity=(1-phase)*.15;
}
__bataSmokeRaf=requestAnimationFrame(__bataAnimateSmoke);
};
__bataSmokeRaf=requestAnimationFrame(__bataAnimateSmoke);
this.cleanupFns.push(()=>{
cancelAnimationFrame(__bataSmokeRaf);
L.remove(__bataChimneyGroup);
__bataChimneyGroup.traverse(object=>object.geometry?.dispose());
__bataBrickTexture?.dispose();
__bataBrick.dispose();
__bataTrim.dispose();
__bataDark.dispose();
for(const puff of __bataSmoke)puff.material.dispose();
});
}
"""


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


def polygon_centroid(polygon: list[tuple[float, float]]) -> tuple[float, float]:
    area_twice = 0.0
    x_sum = z_sum = 0.0
    for (x1, z1), (x2, z2) in zip(polygon, polygon[1:] + polygon[:1]):
        cross = x1 * z2 - x2 * z1
        area_twice += cross
        x_sum += (x1 + x2) * cross
        z_sum += (z1 + z2) * cross
    if abs(area_twice) < 1e-8:
        return (
            sum(point[0] for point in polygon) / len(polygon),
            sum(point[1] for point in polygon) / len(polygon),
        )
    return x_sum / (3.0 * area_twice), z_sum / (3.0 * area_twice)


def point_in_polygon(x: float, z: float, polygon: list[tuple[float, float]]) -> bool:
    inside = False
    previous = polygon[-1]
    for current in polygon:
        if (current[1] > z) != (previous[1] > z):
            crossing_x = (previous[0] - current[0]) * (z - current[1]) / (previous[1] - current[1]) + current[0]
            if x < crossing_x:
                inside = not inside
        previous = current
    return inside


def spatial_grid(items: list[tuple], cell_size: float, bounds: tuple[float, float, float, float]) -> dict[tuple[int, int], list[tuple]]:
    grid: dict[tuple[int, int], list[tuple]] = {}
    x0, x1, z0, z1 = bounds
    for item in items:
        min_x, max_x, min_z, max_z = item[-1]
        if max_x < x0 or min_x > x1 or max_z < z0 or min_z > z1:
            continue
        for gx in range(math.floor(min_x / cell_size), math.floor(max_x / cell_size) + 1):
            for gz in range(math.floor(min_z / cell_size), math.floor(max_z / cell_size) + 1):
                grid.setdefault((gx, gz), []).append(item)
    return grid


def nearby_grid_items(
    grid: dict[tuple[int, int], list[tuple]],
    x: float,
    z: float,
    radius: float,
    cell_size: float,
) -> list[tuple]:
    gx, gz = math.floor(x / cell_size), math.floor(z / cell_size)
    reach = math.ceil(radius / cell_size)
    found: dict[int, tuple] = {}
    for ix in range(gx - reach, gx + reach + 1):
        for iz in range(gz - reach, gz + reach + 1):
            for item in grid.get((ix, iz), ()):
                found[id(item)] = item
    return list(found.values())


def residential_yard_points(data: dict) -> list[dict[str, float | str]]:
    existing = [point for point in data["points"] if point.get("src") == YARD_POINT_SOURCE]
    if existing:
        counts = {kind: sum(point.get("k") == kind for point in existing) for kind in (
            "bench",
            "residential_postbox",
            "bin",
            "recycling",
        )}
        if counts["bench"] < 35 or counts["residential_postbox"] != counts["bench"]:
            raise SystemExit(f"ERROR: unexpected residential-yard detail set: {counts}.")
        return []

    all_roads: list[tuple] = []
    frontage_roads: list[tuple] = []
    road_bounds = data["bounds"]
    for road in data["roads"]:
        kind = road.get("k")
        if not isinstance(kind, str):
            continue
        coords = crossing_line_points(road)
        if len(coords) < 2:
            continue
        for a, b in zip(coords, coords[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            length_squared = dx * dx + dz * dz
            if length_squared < 0.04:
                continue
            bounds = (min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]))
            segment = (a, b, dx, dz, length_squared, kind, bounds)
            if kind in MOTOR_ROAD_KINDS or kind in {"footway", "path", "pedestrian", "cycleway", "steps"}:
                all_roads.append(segment)
            if kind in RESIDENTIAL_ROAD_KINDS:
                frontage_roads.append(segment)
    all_road_grid = spatial_grid(all_roads, 72.0, tuple(road_bounds.values()))
    frontage_grid = spatial_grid(frontage_roads, 72.0, tuple(road_bounds.values()))

    buildings: list[tuple] = []
    for building in data["buildings"]:
        coords = building.get("p", [])
        if len(coords) < 6 or len(coords) % 2:
            continue
        polygon = list(zip(coords[::2], coords[1::2]))
        xs, zs = coords[::2], coords[1::2]
        bounds = (min(xs), max(xs), min(zs), max(zs))
        buildings.append((building, polygon, bounds))
    building_grid = spatial_grid(buildings, 64.0, tuple(road_bounds.values()))

    existing_points = data["points"]
    existing_benches = [(point["x"], point["z"]) for point in existing_points if point.get("k") == "bench"]
    existing_bins = [(point["x"], point["z"]) for point in existing_points if point.get("k") == "bin"]
    existing_recycling = [(point["x"], point["z"]) for point in existing_points if point.get("k") == "recycling"]
    existing_postboxes = [
        (point["x"], point["z"])
        for point in existing_points
        if point.get("k") in {"post_box", "postbox", "post_office"}
    ]

    def nearest_frontage(x: float, z: float) -> tuple | None:
        segments = nearby_grid_items(frontage_grid, x, z, 48.0, 72.0)
        best = None
        for a, b, dx, dz, denominator, kind, _ in segments:
            distance, t = point_segment_distance(x, z, a, b)
            if best is None or distance < best[0]:
                length = math.sqrt(denominator)
                best = (distance, a[0] + dx * t, a[1] + dz * t, dx / length, dz / length, kind)
        return best

    def clear_of_features(x: float, z: float, minimum_building_clearance: float = 2.0) -> bool:
        for a, b, dx, dz, denominator, kind, _ in nearby_grid_items(all_road_grid, x, z, 9.0, 72.0):
            distance = point_segment_distance(x, z, a, b)[0]
            if kind in MOTOR_ROAD_KINDS:
                half_width = {"secondary": 4.5, "tertiary": 3.5, "residential": 3.0, "living_street": 3.0}.get(kind, 2.4)
                if distance < half_width + 1.8:
                    return False
            elif distance < 1.8:
                return False
        nearby_buildings = nearby_grid_items(building_grid, x, z, minimum_building_clearance + 2.0, 64.0)
        for _, polygon, (min_x, max_x, min_z, max_z) in nearby_buildings:
            if x < min_x - minimum_building_clearance or x > max_x + minimum_building_clearance:
                continue
            if z < min_z - minimum_building_clearance or z > max_z + minimum_building_clearance:
                continue
            if point_in_polygon(x, z, polygon) or point_polyline_distance(x, z, polygon) < minimum_building_clearance:
                return False
        return True

    candidates = []
    for building, polygon, _ in buildings:
        if building.get("t") not in {"yes", "house", "detached", "bungalow", "residential", "allotment_house"}:
            continue
        center_x, center_z = polygon_centroid(polygon)
        if not point_in_polygon(center_x, center_z, polygon):
            center_x = sum(point[0] for point in polygon) / len(polygon)
            center_z = sum(point[1] for point in polygon) / len(polygon)
        road = nearest_frontage(center_x, center_z)
        if road is None or not 5.0 <= road[0] <= 36.0:
            continue
        _, road_x, road_z, tangent_x, tangent_z, _ = road
        front_x, front_z = road_x - center_x, road_z - center_z
        front_length = math.hypot(front_x, front_z)
        if front_length < 1e-4:
            continue
        front_x, front_z = front_x / front_length, front_z / front_length
        front_extent = max((x - center_x) * front_x + (z - center_z) * front_z for x, z in polygon)
        rear_extent = max(-(x - center_x) * front_x - (z - center_z) * front_z for x, z in polygon)

        front = next(
            (
                (center_x + front_x * (front_extent + 2.6) + tangent_x * offset,
                 center_z + front_z * (front_extent + 2.6) + tangent_z * offset)
                for offset in (0.0, -1.6, 1.6, -3.2, 3.2)
                if clear_of_features(
                    center_x + front_x * (front_extent + 2.6) + tangent_x * offset,
                    center_z + front_z * (front_extent + 2.6) + tangent_z * offset,
                    1.1,
                )
            ),
            None,
        )
        rear = next(
            (
                (center_x - front_x * (rear_extent + 3.0) + tangent_x * offset,
                 center_z - front_z * (rear_extent + 3.0) + tangent_z * offset)
                for offset in (0.0, -2.0, 2.0, -4.0, 4.0)
                if clear_of_features(
                    center_x - front_x * (rear_extent + 3.0) + tangent_x * offset,
                    center_z - front_z * (rear_extent + 3.0) + tangent_z * offset,
                    2.2,
                )
            ),
            None,
        )
        if front is None or rear is None:
            continue
        if any(math.hypot(front[0] - x, front[1] - z) < 8.0 for x, z in existing_postboxes):
            continue
        if any(math.hypot(rear[0] - x, rear[1] - z) < 9.0 for x, z in existing_benches):
            continue
        candidates.append(
            {
                "id": int(building.get("id", 0)),
                "center": (center_x, center_z),
                "front": front,
                "rear": rear,
                "tangent": (tangent_x, tangent_z),
                "road_distance": road[0],
            }
        )

    selected = []
    for candidate in sorted(candidates, key=lambda item: (item["id"] * 2654435761) & 0xFFFFFFFF):
        if any(
            math.hypot(candidate["center"][0] - other["center"][0], candidate["center"][1] - other["center"][1]) < 22.0
            for other in selected
        ):
            continue
        selected.append(candidate)
        if len(selected) >= 72:
            break
    if len(selected) < 35:
        raise SystemExit(f"ERROR: found only {len(selected)} safe residential-yard locations; refusing to place furniture.")

    additions: list[dict[str, float | str]] = []
    occupied_bins = existing_bins[:]
    occupied_recycling = existing_recycling[:]
    for candidate in selected:
        rear_x, rear_z = candidate["rear"]
        front_x, front_z = candidate["front"]
        tangent_x, tangent_z = candidate["tangent"]
        seed = (candidate["id"] * 2246822519) & 0xFFFFFFFF
        additions.append({"x": round(rear_x, 1), "z": round(rear_z, 1), "k": "bench", "src": YARD_POINT_SOURCE})
        additions.append(
            {
                "x": round(front_x, 1),
                "z": round(front_z, 1),
                "k": "residential_postbox",
                "src": YARD_POINT_SOURCE,
            }
        )
        if seed % 100 < 52:
            bin_position = (rear_x + tangent_x * 2.4, rear_z + tangent_z * 2.4)
            if clear_of_features(*bin_position, 1.2) and all(
                math.hypot(bin_position[0] - x, bin_position[1] - z) >= 4.5 for x, z in occupied_bins
            ):
                additions.append(
                    {"x": round(bin_position[0], 1), "z": round(bin_position[1], 1), "k": "bin", "src": YARD_POINT_SOURCE}
                )
                occupied_bins.append(bin_position)
        if seed % 100 < 24:
            recycling_position = (front_x - tangent_x * 2.2, front_z - tangent_z * 2.2)
            if clear_of_features(*recycling_position, 1.1) and all(
                math.hypot(recycling_position[0] - x, recycling_position[1] - z) >= 18.0
                for x, z in occupied_recycling
            ):
                additions.append(
                    {
                        "x": round(recycling_position[0], 1),
                        "z": round(recycling_position[1], 1),
                        "k": "recycling",
                        "src": YARD_POINT_SOURCE,
                    }
                )
                occupied_recycling.append(recycling_position)

    counts = {kind: sum(point["k"] == kind for point in additions) for kind in (
        "bench",
        "residential_postbox",
        "bin",
        "recycling",
    )}
    if counts["bench"] < 35 or counts["residential_postbox"] != counts["bench"] or counts["bin"] < 12:
        raise SystemExit(f"ERROR: residential-yard furniture coverage is incomplete: {counts}.")
    return additions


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


def ensure_precache_revision(sw_text: str, url: str, artifact: Path) -> str:
    digest = hashlib.md5(artifact.read_bytes()).hexdigest()
    pattern = re.compile(
        r'("url"\s*:\s*"' + re.escape(url) + r'",\s*"revision"\s*:\s*)(?:null|"[a-f0-9]{32}")'
    )
    updated, count = pattern.subn(lambda match: match.group(1) + f'"{digest}"', sw_text)
    if count == 1:
        return updated
    if count != 0:
        raise SystemExit(f"ERROR: expected at most one Workbox entry for {url}; found {count}.")
    marker = "workbox.precacheAndRoute(["
    if sw_text.count(marker) != 1:
        raise SystemExit("ERROR: cannot locate the unique Workbox precache manifest.")
    entry = json.dumps({"url": url, "revision": digest}, separators=(",", ":")) + ","
    return sw_text.replace(marker, marker + entry, 1)


def main() -> None:
    index_path = DIST / "index.html"
    not_found_path = DIST / "404.html"
    index_text = read_text_preserve_lines(index_path)
    badge = (
        '<div id="world-upgrade-badge" role="status" aria-label="Rozbudowa świata Chełmek">'
        '<span>ŚWIAT CHEŁMEK+</span><strong>185 nowych obiektów</strong></div>'
    )
    if badge not in index_text:
        if index_text.count('<div id="root"></div>') != 1:
            raise SystemExit("ERROR: cannot locate the unique app root for the visible world upgrade badge.")
        index_text = index_text.replace(
            '<div id="root"></div>',
            f'<div id="root"></div>\n      {badge}',
            1,
        )
        write_text_preserve_lines(index_path, index_text)
    write_text_preserve_lines(not_found_path, index_text)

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

    engine_text, changed = replace_once_or_already(
        engine_text,
        'zt as Ee}from"./three-core-CtpHVYLo.js"',
        'zt as Ee,f as ChimneyCanvasTexture}from"./three-core-CtpHVYLo.js"',
        "Bata chimney canvas texture import",
    )
    engine_changes += int(changed)

    engine_text, changed = replace_once_or_already(
        engine_text,
        "else if(e===`bin`)f(`bin`,t.x,t.z,p(t.x,t.z,0));else if(e===`recycling`)",
        "else if(e===`bin`)f(`bin`,t.x,t.z,p(t.x,t.z,0));else if(e===`residential_postbox`)f(`postBox`,t.x,t.z,p(t.x,t.z,0));else if(e===`recycling`)",
        "residential postbox model",
    )
    engine_changes += int(changed)

    chimney_anchor = "this.cleanupFns.push(()=>{for(let e of zi)e.dispose();for(let e of Bi)e.dispose()});let Ui="
    chimney_replacement = (
        "this.cleanupFns.push(()=>{for(let e of zi)e.dispose();for(let e of Bi)e.dispose()});"
        + BATA_CHIMNEY_PATCH
        + "let Ui="
    )
    if engine_text.count(chimney_anchor) == 1:
        engine_text = engine_text.replace(chimney_anchor, chimney_replacement, 1)
        changed = True
    elif engine_text.count(chimney_anchor) == 0 and "BATA_CHIMNEY_ARTIFACT_HOTFIX_V1" in engine_text:
        changed = False
    else:
        raise SystemExit(
            "ERROR: expected one known Bata chimney insertion point or the existing chimney model."
        )
    engine_changes += int(changed)

    data, original_map_text = decode_world_map()
    crossing_additions = missing_crossing_points(data)
    yard_additions = residential_yard_points(data)
    additions = crossing_additions + yard_additions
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
    sw_text = update_precache_revision(sw_text, "index.html", index_path)
    sw_text = update_precache_revision(
        sw_text,
        "assets/chelmek-layout-fix.css",
        DIST / "assets" / "chelmek-layout-fix.css",
    )
    sw_text = update_precache_revision(sw_text, "assets/chelmekEngine-BnsjoO4I.js", ENGINE)
    sw_text = update_precache_revision(sw_text, "assets/world-map-data-Deg91p2Q.js", WORLD_MAP)
    sw_text = ensure_precache_revision(
        sw_text,
        "assets/tex_brick_facade_1796678363207-DA8r6q_i.jpg",
        DIST / "assets" / "tex_brick_facade_1796678363207-DA8r6q_i.jpg",
    )
    write_text_preserve_lines(SERVICE_WORKER, sw_text)

    print(f"Engine hotfix snippets applied: {engine_changes} (0 means already present).")
    print(f"Missing crossing centers added: {len(crossing_additions)} (0 means already present).")
    print(f"Residential yard props added: {len(yard_additions)} (0 means already present).")
    print("Bata chimney model added at the mapped Kolonia Fabryczna Bata footprint.")
    print("Updated Workbox MD5 revisions for the engine and map payload.")


if __name__ == "__main__":
    main()
