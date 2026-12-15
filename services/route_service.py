import os
import httpx

from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()

KAKAO_ROUTE_URL = (
    "https://apis-navi.kakaomobility.com/v1/directions"
)
# 카카오 도보 경로 API
KAKAO_WALK_ROUTE_URL = (
    "https://dapi.kakao.com/v2/routing/walk"
)

# 자동차 실제 이동 경로 조회
async def get_car_route (
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float
):


    api_key = os.getenv("KAKAO_REST_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="카카오지도 API 키가 설정 되지 않았습니다"
        )
    #API 인증 
    headers = {
        "Authorization": f"KakaoAK {api_key}"
    }

    #출발지 및 목적지 설정 
    params = {
    "origin": f"{start_x},{start_y}",
    "destination": f"{end_x},{end_y}",
    "priority": "RECOMMEND",
    "summary": "false"
    }

    # 카카오모빌리티 API 호출 
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                KAKAO_ROUTE_URL,
                headers=headers,
                params=params
            )
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as e :
        raise HTTPException(
            status_code=502,
            detail=f"카카오 API 오류: {e.response.status_code}"
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="카카오 길찾기  API 연결 실패"
        )
    routes = data.get("routes", [])
    if not routes or routes[0].get("result_code") != 0:
        raise HTTPException(
            status_code=404,
            detail="자동차 이동 경로를 찾을 수 없습니다."
        )
    route = routes[0]
    summary = route["summary"]
    # 실제 도로 경로 좌표 추출
    coordinates  = []

    for section in route.get("sections", []):
        for road in section.get("roads", []):
            vertexes = road.get("vertexes", [])

            for i in range(0, len(vertexes)-1, 2):
                coordinates.append({
                   "longitude": vertexes[i],
                    "latitude": vertexes[i + 1]
                })
    # 자동차 경로 결과 반환
    return {
        "transport": "car",
        "distance_km": round(summary["distance"] / 1000, 2),
        "duration_min": round(summary["duration"] / 60, 1),
        "toll_fee": summary["fare"]["toll"],
        "coordinates": coordinates
    }
# 도보 실제 이동 경로 조회 
async def get_walk_route(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float
):
    # 카카오 REST API 키 확인 
    api_key = os.getenv("KAKAO_REST_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="카카오 지도 API 키가 설정 되어 있지 않았습니다"
        )
    #API 인증 
    headers = {
        "Authorization": f"KakaoAK {api_key}"
    }

    # 출발지 및 목적지 설정
    params = {
        "start_x" : str(start_x),
        "start_y" : str(start_y),
        "end_x" : str(end_x),
        "end_y" : str(end_y),
        "input_coord": "WGS84",
        "output_coord": "WGS84",
        "route_mode": "ACCESSIBLE"
    }
    # 카카오 도보 경로 API 호출
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                KAKAO_WALK_ROUTE_URL,
                headers=headers,
                params=params
            )
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"카카오 도보 API 오류: {e.response.status_code}"
        )
    except httpx.RequestError :
        raise HTTPException(
            status_code=502,
            detail="카카오 도보 경로 API 연결 실패"
        )
    # 도보 경로 검색 결과 확인
    if data.get("status") != "OK" or not data.get("route"):
        raise HTTPException(
            status_code=404,
            detail=f"도보 경로를 찾을 수 없습니다: {data.get('status')}"
        )
    route = data["route"]
    properties = route["properties"]

    # 실제 도보 경로 좌표 추출
    coordinates = []
    for leg in route.get("legs", []):
        for step in leg.get("steps", []):
            path  = step.get("path") or {}

            for point in path.get("points", []):
                coordinates.append({
                    "longitude": point[0],
                    "latitude": point[1]
                })
    # 경로 좌표 확인 
    if not coordinates:
        raise HTTPException(
            status_code=502,
            detail="도보 경로 좌표가 없습니다"
        )

    # 도로 경로 결과 반환 
    return {
        "transport": "walk",
        "distance_km": round(
            properties["totalDistance"] / 1000, 2
        ),
        "duration_min": round(
            properties["totalTime"] / 60, 1
        ),
        "toll_fee": 0,
        "coordinates": coordinates
    }
