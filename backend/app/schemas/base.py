from datetime import date

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
        extra="forbid",
        json_schema_serialization_defaults_required=True,
    )


class LlmModel(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Source(ApiModel):

    name: str
    checked_at: date


class Place(ApiModel):

    name: str
    address: str
    lat: float
    lng: float
