import os
import httpx 

from dotenv import load_dotenv
from fastapi import HTTPException


load_dotenv()
# 1. TMAP API 주소 설정

# 도보 길찾기 API 
TMAP_WALK_URL = (
    "https://apis.openapi.sk.com/tmap/routes/pedestrian"
)
# 대중교통 길찾기 API
TMAP_TRANSIT_URL= (
    "https://apis.openapi.sk.com/transit/routes/"
)


# 2. TMAP API 인증 헤더 설정
def get_tmap_headers():
    # 환경변수 에서 TMAP API 키 가져오기 
    api_key = os.getenv("TMAP_APP_KEY")

    #API 키가 없는 경우 오류 처리 
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="TMAP_API 키가 설정 되어 있지 않습니다."
        )
    #인증헤더 반환 
    return {
        "appKey": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
# 3. TMAP 도보 경로 조회
async def get_walk_route(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float
):
    #API 인증 헤더 가져오기 
    headers = get_tmap_headers()

    # 도보 경로 요청 데이터 설정
    payload ={
        "startX": start_x,
        "startY": start_y,
        "endX": end_x,
        "endY": end_y,
        "startName": "Start",
        "endName": "End",
        "reqCoordType": "WGS84GEO",
        "resCoordType": "WGS84GEO",
        "speed": 4
    }
    # TMAP 도보 경로 API 호출
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:

            response = await client.post(
                TMAP_WALK_URL,
                params={"version": 1},
                headers=headers,
                json=payload
            )
            # HTTP 응답 오류 확인
            response.raise_for_status()

            # 응답 데이터를 JSON으로 변환

            data = response.json()
    # HTTP 상태 코드 오류 처리
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"TMAP 도보 API 오류 {e.response.status_code}"
        )
     # 네트워크 연결 오류 처리
      # 네트워크 연결 오류 처리
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=502,
            detail="TMAP 도보 API 연결 실패"
        ) from e
    # 4. 도보 이동 거리 및 시간 추출
     # 도보 경로 검색 결과 가져오기
    features = data.get("features") or []

     # 검색 결과가 없는 경우
    if not features:
        raise HTTPException(
            status_code=404,
            detail="도보 경로 검색 결과가 없습니다."
        ) 
     # 첫 번째 데이터에서 전체 경로 정보 추출
    properties = features[0].get("properties") or {}
    # 전체 이동 거리 (미터)
    total_distance= properties.get("totalDistance")
     # 전체 이동 시간 (초)
    total_time = properties.get("totalTime")
    # 거리 및 시간 정보 유효성 검사
    if total_distance is None or total_time is None:
        raise HTTPException(
            status_code=502,
            detail="도보 거리 및 시간 정보가 없습니다"
        )
    # 미터를 킬로미터로 변환
    distance_km =round(total_distance/ 1000, 3)
    # 초를 분으로 변환
    duration_min  = round(total_time/ 60,1)
    print("===== 도보 경로 조회 결과 =====")
    print("이동 거리:", distance_km, "km")
    print("이동 시간:", duration_min, "분")
    # 5. 실제 도보 이동 경로 좌표 추출
    # 도보 경로 좌표 저장
    coordinates = []

    # 전체 경로 데이터 반복
    for feature in features:

        # 지리 정보 가져오기
        geometry = feature.get("geometry") or {}

        # 실제 이동 경로만 추출
        if geometry.get("type") != "LineString":
            continue

        # 경로 좌표 목록 가져오기
        points = geometry.get("coordinates") or []

        # 경도 및 위도 추출
        for point in points:

            if len(point) < 2:
                continue

            coordinates.append({
                "longitude": point[0],
                "latitude": point[1]
            })

    # 경로 좌표 유효성 검사
    if len(coordinates) < 2:
        raise HTTPException(
            status_code=502,
            detail="도보 이동 경로 좌표가 부족합니다."
        )

    print("도보 경로 좌표 수:", len(coordinates))
    # 6. 최종 도보 경로 결과 반환

    return {
        "transport": "walk",
        # 전체 이동 거리 (km)
        "distance_km": distance_km,
        # 전체 이동 시간 (분)
        "duration_min": duration_min,
        # 도보 통행료
        "toll_fee": 0, 
        # 실제 도보 경로 좌표
        "coordinates":coordinates,
        # 주차장 정보 없음
        "parking": None

    }