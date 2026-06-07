from fastapi import APIRouter

from app.modules.digital_footprint.service import DigitalFootprintService
from app.modules.digital_footprint.schemas import FootprintRequest, FootprintResponse

router = APIRouter(prefix="/api/footprint", tags=["Digital Footprint"])
footprint_service = DigitalFootprintService()


@router.post("/analyze", response_model=FootprintResponse)
async def analyze_footprint(req: FootprintRequest):
    result = await footprint_service.generate_footprint_summary(req.username)
    return result
