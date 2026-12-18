from fastapi import APIRouter

from app import safety_net as repo
from app.schemas.safety_net import SafetyNetResponse

router = APIRouter(prefix="/api")


@router.get("/safety-net", response_model=SafetyNetResponse)
def get_safety_net() -> SafetyNetResponse:
    return repo.safety_net()
