from fastapi import APIRouter

from schemas.route_schema import (
    CarRouteRequest,
    CarRouteResponse,
    WalkRouteRequest,
    WalkRouteResponse
)

from services.route_service import ( 
    get_car_route, 
    get_walk_route
)


router = APIRouter(
    prefix="/api/route",
    tags=["Route"]
)


# 자동차 실제 이동 경로 조회 API
@router.post("/car", response_model=CarRouteResponse)
async def car_route(request: CarRouteRequest):

    result = await get_car_route(
        start_x=request.start_x,
        start_y=request.start_y,
        end_x=request.end_x,
        end_y=request.end_y
    )

    return result

# 도보 실제 이동경로 조회  API 
@router.post("/walk", response_model=WalkRouteResponse)
async def walk_route(request: WalkRouteRequest):
    result = await get_walk_route(
        start_x=request.start_x,
        start_y= request.start_y,
        end_x= request.end_x,
        end_y= request.end_y
    )
    return result