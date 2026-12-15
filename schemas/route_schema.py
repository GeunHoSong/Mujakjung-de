from pydantic import BaseModel, Field


class CarRouteRequest(BaseModel):
    start_x: float = Field(ge=-180, le=180)
    start_y: float = Field(ge=-90, le=90)
    end_x: float = Field(ge=-180, le=180)
    end_y: float = Field(ge=-90, le=90)


# 실제 도로 좌표
class RouteCoordinate(BaseModel):
    longitude: float
    latitude: float

# 자동차 경로 응답 데이터
class CarRouteResponse(BaseModel):
    transport: str
    distance_km: float
    duration_min: float
    toll_fee: int
    coordinates: list[RouteCoordinate]

# 도보 경로 요청 데이터
class WalkRouteRequest(CarRouteRequest):
    pass


# 도보 경로 응답 데이터
class WalkRouteResponse(CarRouteResponse):
    pass