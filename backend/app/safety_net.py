import math
from functools import lru_cache

from app.db import connect, source
from app.schemas.base import Place
from app.schemas.safety_net import CounselingCenter, District, NearestCenter, SafetyNetResponse

EARTH_KM = 6371.0088


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_KM * math.asin(math.sqrt(a))


@lru_cache
def safety_net() -> SafetyNetResponse:
    with connect() as con:
        centers = [
            CounselingCenter(id=r["id"], name=r["name"], kind=r["kind"], district_code=r["sigungu_code"],
                             address=r["address"], phone=r["phone"], lat=r["lat"], lng=r["lng"])
            for r in con.execute(
                "SELECT id, name, kind, sigungu_code, address, phone, lat, lng FROM counseling_centers"
                " WHERE sigungu_code LIKE '11%' AND lat IS NOT NULL ORDER BY id")
        ]
        offices = con.execute(
            "SELECT o.sigungu_code, o.gu_name, o.name, o.address, o.lat, o.lng, p.population"
            " FROM gu_office o JOIN population p USING (sigungu_code) ORDER BY o.sigungu_code").fetchall()
        sources = [source(r["source"], r["checked_at"]) for r in con.execute(
            "SELECT source, max(checked_at) AS checked_at FROM counseling_centers GROUP BY source"
            " UNION ALL SELECT source, max(checked_at) FROM population GROUP BY source"
            " UNION ALL SELECT source, max(checked_at) FROM gu_office GROUP BY source")]

    districts = []
    for o in offices:
        count = sum(1 for c in centers if c.district_code == o["sigungu_code"])
        office = nearest = None
        if o["lat"] is not None:
            office = Place(name=o["name"], address=o["address"], lat=o["lat"], lng=o["lng"])
            dist, cid = min((haversine_km(o["lat"], o["lng"], c.lat, c.lng), c.id) for c in centers)
            nearest = NearestCenter(id=cid, distance_km=round(dist, 1))
        districts.append(District(
            code=o["sigungu_code"], name=o["gu_name"], counseling_center_count=count, nearest=nearest,
            office=office, population=o["population"],
            centers_per_100k=round(count / o["population"] * 100_000, 2)))
    return SafetyNetResponse(districts=districts, centers=centers, sources=sources)
