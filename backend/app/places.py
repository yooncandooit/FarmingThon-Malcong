import math
import sqlite3
from functools import lru_cache

from app.db import connect as _connect
from app.db import source as _source
from app.schemas.base import Place, Source
from app.schemas.places import MAX_POLICE, SEOUL_ALL_GU, Dong, Gu, PlacesResponse, RegionsResponse


@lru_cache
def regions() -> RegionsResponse:
    with _connect() as con:
        rows = con.execute(
            "SELECT dong_code, sigungu_code, gu_name, dong_name, source, checked_at FROM admin_dongs ORDER BY dong_code"
        ).fetchall()
    gus: dict[str, Gu] = {}
    for r in rows:
        gu = gus.setdefault(r["sigungu_code"], Gu(code=r["sigungu_code"], name=r["gu_name"], dongs=[]))
        gu.dongs.append(Dong(code=r["dong_code"], name=r["dong_name"]))
    return RegionsResponse(gus=[gus[k] for k in sorted(gus)], source=_source(rows[0]["source"], rows[0]["checked_at"]))


def gu_exists(gu_code: str) -> bool:
    return gu_code == SEOUL_ALL_GU or any(g.code == gu_code for g in regions().gus)


def _distance_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    dy = (a[0] - b[0]) * 111.0
    dx = (a[1] - b[1]) * 111.0 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def find_center(con: sqlite3.Connection, dong_code: str) -> tuple[Place, Source] | None:
    r = con.execute(
        "SELECT name, address, lat, lng, source, checked_at FROM community_centers"
        " WHERE dong_code = ? AND lat IS NOT NULL",
        (dong_code,),
    ).fetchone()
    if r is None:
        return None
    return Place(name=r["name"], address=r["address"], lat=r["lat"], lng=r["lng"]), _source(r["source"], r["checked_at"])


def nearest_police(con: sqlite3.Connection, gu_code: str, near: Place | None) -> tuple[list[Place], Source | None]:
    if gu_code == SEOUL_ALL_GU:
        return [], None
    rows = con.execute(
        "SELECT name, address, lat, lng, source, checked_at FROM police_stations"
        " WHERE sigungu_code = ? AND lat IS NOT NULL ORDER BY name",
        (gu_code,),
    ).fetchall()
    if not rows:
        return [], None
    if near is not None:
        rows = sorted(rows, key=lambda r: (_distance_km((near.lat, near.lng), (r["lat"], r["lng"])), r["name"]))
    places = [Place(name=r["name"], address=r["address"], lat=r["lat"], lng=r["lng"]) for r in rows[:MAX_POLICE]]
    return places, _source(rows[0]["source"], rows[0]["checked_at"])


def places(gu_code: str, dong_code: str | None) -> PlacesResponse:
    if gu_code == SEOUL_ALL_GU:
        return PlacesResponse(center=None, police_stations=[], sources=[])
    with _connect() as con:
        center = find_center(con, dong_code) if dong_code else None
        police, police_src = nearest_police(con, gu_code, center[0] if center else None)
    sources = [s for s in (center[1] if center else None, police_src) if s is not None]
    return PlacesResponse(center=center[0] if center else None, police_stations=police, sources=sources)
