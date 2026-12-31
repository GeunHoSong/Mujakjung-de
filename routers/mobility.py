from fastapi import APIRouter
from pydantic import BaseModel, Field
from services.mobility import get_walk_route

router = APIRouter()


# 도보 및 대중교통 경로 요청 데이터
class Points(BaseModel):

    # 출발지 경도
    start_x: float = Field(ge=-180, le=180)

    # 출발지 위도
    start_y: float = Field(ge=-90, le=90)

    # 도착지 경도
    end_x: float = Field(ge=-180, le=180)

    # 도착지 위도
    end_y: float = Field(ge=-90, le=90)


# 도보 실제 이동 경로 조회 API
@router.post("/walk")
async def walk_route(request: Points):

    result = await get_walk_route(
        start_x=request.start_x,
        start_y=request.start_y,
        end_x=request.end_x,
        end_y=request.end_y
    )

    return result