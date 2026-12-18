from typing import Literal

from app.schemas.base import ApiModel

CrisisLevel = Literal["urgent", "concern", "none"]


class Crisis(ApiModel):
    level: CrisisLevel = "none"
    category: str | None = None
    no_call: bool = False
