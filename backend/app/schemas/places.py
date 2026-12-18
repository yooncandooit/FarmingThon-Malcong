from pydantic import Field

from app.schemas.base import ApiModel, Place, Source

GU_PATTERN = r"^11\d{3}$"
SEOUL_ALL_GU = "11000"
DONG_PATTERN = r"^11\d{8}$"
MAX_POLICE = 3


class Dong(ApiModel):
    code: str = Field(pattern=DONG_PATTERN)
    name: str


class Gu(ApiModel):
    code: str = Field(pattern=GU_PATTERN)
    name: str
    dongs: list[Dong]


class RegionsResponse(ApiModel):

    gus: list[Gu]
    source: Source


class PlacesResponse(ApiModel):

    center: Place | None
    police_stations: list[Place]
    sources: list[Source]
