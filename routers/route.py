from fastapi import APIRouter

from schemas.route_schema import (
    CarRouteRequest,
    CarRouteResponse
)

from services.route_service import get_car_route
from routers.mobility import router as mobility_router


# ============================================================
# 1. 경로 라우터 설정
# ============================================================

router = APIRouter(
    prefix="/api/route",
    tags=["Route"]
)
router = APIRouter (
    prefix="/api/route",
    tags=["Route"]
)
# 도보 및 대중교통 라우터 연결 (추가)
router.include_router(mobility_router)

# ============================================================
# 2. 자동차 실제 이동 경로 조회 API
# ============================================================

@router.post("/car", response_model=CarRouteResponse)
async def car_route(request: CarRouteRequest):

    result = await get_car_route(
        start_x=request.start_x,
        start_y=request.start_y,
        end_x=request.end_x,
        end_y=request.end_y
    )

    return result
