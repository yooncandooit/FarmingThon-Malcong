from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from app import places as repo
from app.schemas.places import DONG_PATTERN, GU_PATTERN, PlacesResponse, RegionsResponse

router = APIRouter(prefix="/api")


@router.get("/regions", response_model=RegionsResponse)
def get_regions() -> RegionsResponse:
    return repo.regions()


@router.get("/places", response_model=PlacesResponse, responses={404: {}, 422: {}})
def get_places(
    gu: str = Query(pattern=GU_PATTERN),
    dong: str | None = Query(default=None, pattern=DONG_PATTERN),
) -> PlacesResponse | JSONResponse:
    if dong is not None and not dong.startswith(gu):
        errors = [{"loc": ["query", "dong"], "type": "dong_not_in_gu"}]
        return JSONResponse({"code": "bad_request", "errors": errors}, status_code=422)
    if not repo.gu_exists(gu):
        return JSONResponse({"code": "not_found"}, status_code=404)
    return repo.places(gu, dong)
