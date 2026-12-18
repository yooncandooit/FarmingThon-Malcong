from typing import Literal

from pydantic import Field

from app.schemas.base import ApiModel, Place, Source
from app.schemas.places import GU_PATTERN


class CounselingCenter(ApiModel):
    id: str
    name: str
    kind: Literal["가정폭력", "성폭력"]
    district_code: str = Field(pattern=GU_PATTERN)
    address: str
    phone: str
    lat: float
    lng: float


class NearestCenter(ApiModel):
    id: str
    distance_km: float


class District(ApiModel):
    code: str = Field(pattern=GU_PATTERN)
    name: str
    counseling_center_count: int
    nearest: NearestCenter | None
    office: Place | None
    population: int
    centers_per_100k: float = Field(alias="centersPer100k")


class SafetyNetResponse(ApiModel):

    districts: list[District]
    centers: list[CounselingCenter]
    sources: list[Source]
