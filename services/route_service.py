import os
import httpx

from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()


# ============================================================
# 1. 카카오 API 주소 설정
# ============================================================

# 자동차 경로 API
KAKAO_ROUTE_URL = (
    "https://apis-navi.kakaomobility.com/v1/directions"
)

# 주변 주차장 검색 API
KAKAO_PARKING_URL = (
    "https://dapi.kakao.com/v2/local/search/category.json"
)

# 주차장 검색 반경 (미터)
PARKING_RADIUS = 2000

# 최대 주차장 경로 재시도 횟수
MAX_PARKING_TRIES = 5


# ============================================================
# 2. 주변 주차장 검색
# ============================================================

async def search_nearby_parking(
    x: float,
    y: float
):

    # 카카오 REST API 키 확인
    api_key = os.getenv("KAKAO_REST_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="카카오 REST API 키가 설정되지 않았습니다."
        )

    # API 인증
    headers = {
        "Authorization": f"KakaoAK {api_key}"
    }

    # 주차장 검색 조건
    params = {
        "category_group_code": "PK6",
        "x": x,
        "y": y,
        "radius": PARKING_RADIUS,
        "sort": "distance",
        "size": MAX_PARKING_TRIES
    }

    # 카카오 주변 주차장 검색 API 호출
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:

            response = await client.get(
                KAKAO_PARKING_URL,
                headers=headers,
                params=params
            )

            response.raise_for_status()
            data = response.json()

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"주차장 검색 API 오류: {e.response.status_code}"
        ) from e

    except httpx.RequestError as e:
        raise HTTPException(
            status_code=502,
            detail="주차장 검색 API 연결 실패"
        ) from e

    # 검색된 주차장 목록
    parking_list = data.get("documents") or []
    print("검색 기준 경도:", x)
    print("검색 기준 위도:", y)
    print("검색 반경:", PARKING_RADIUS)
    print("전체 검색 결과 수:", data.get("meta", {}).get("total_count"))

    print("===== 주변 주차장 검색 결과 =====")
    print("검색된 주차장 수:", len(parking_list))

    for parking in parking_list:
        print(
            "주차장 이름:", parking.get("place_name"),
            "거리:", parking.get("distance"), "m"
        )

    return parking_list


# ============================================================
# 3. 자동차 경로 API 호출
# ============================================================

async def request_car_route(
    client: httpx.AsyncClient,
    headers: dict,
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float
):

    # 출발지 및 목적지 설정
    params = {
        "origin": f"{start_x},{start_y}",
        "destination": f"{end_x},{end_y}",
        "priority": "RECOMMEND",
        "summary": "false"
    }

    try:
        response = await client.get(
            KAKAO_ROUTE_URL,
            headers=headers,
            params=params
        )

        response.raise_for_status()
        data = response.json()

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"카카오 API 오류: {e.response.status_code}"
        ) from e

    except httpx.RequestError as e:
        raise HTTPException(
            status_code=502,
            detail="카카오 길찾기 API 연결 실패"
        ) from e

    # 자동차 경로 검색 결과
    routes = data.get("routes") or []

    if not routes:
        return None

    return routes[0]


# ============================================================
# 4. 자동차 실제 이동 경로 조회
# ============================================================

async def get_car_route(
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
            detail="카카오 REST API 키가 설정되지 않았습니다."
        )

    # API 인증
    headers = {
        "Authorization": f"KakaoAK {api_key}"
    }

    # 대체 주차장 정보 초기화
    parking_info = None

    async with httpx.AsyncClient(timeout=15.0) as client:

        # ----------------------------------------------------
        # 4-1. 기존 목적지 자동차 경로 조회
        # ----------------------------------------------------

        route = await request_car_route(
            client,
            headers,
            start_x,
            start_y,
            end_x,
            end_y
        )

        if not route:
            raise HTTPException(
                status_code=404,
                detail="자동차 경로 검색 결과가 없습니다."
            )

        result_code = route.get("result_code")
        result_msg = route.get("result_msg")

        print("===== 자동차 경로 조회 결과 =====")
        print("결과 코드:", result_code)
        print("결과 메시지:", result_msg)

        # ----------------------------------------------------
        # 4-2. 목적지 주변 도로 탐색 실패 시 주차장 검색
        # ----------------------------------------------------
        # 104번 오류 발생 시 도보 경로로 재조회
        if result_code in(104, "104"):
            print("자동차 경로104: 도보 경로 자동 전환")
            raise HTTPException(
                status_code=307,
                detail="초근거리 도로 경로 조회",
                headers= {
                    "Location" : "walk",
                    "Cache-Control": "no-store"
                }
            )

        if result_code == 103:

            print("목적지 주변 도로 탐색 실패")
            print("주변 주차장 자동 검색 시작")

            # 목적지 기준 주변 주차장 검색
            parking_list = await search_nearby_parking(
                end_x,
                end_y
            )

            # 가까운 주차장부터 최대 3곳까지 재조회
            for parking in parking_list[:MAX_PARKING_TRIES]:

                try:
                    parking_x = float(parking["x"])
                    parking_y = float(parking["y"])

                except (KeyError, TypeError, ValueError):
                    continue

                # 주차장 좌표 유효성 확인
                if not (
                    -180 <= parking_x <= 180
                    and -90 <= parking_y <= 90
                ):
                    continue

                parking_name = parking.get(
                    "place_name",
                    "인근 주차장"
                )

                print("주차장 경로 재조회:", parking_name)

                # 주차장을 새로운 목적지로 설정
                retry_route = await request_car_route(
                    client,
                    headers,
                    start_x,
                    start_y,
                    parking_x,
                    parking_y
                )

                # 검색 결과가 없으면 다음 주차장 검색
                if not retry_route:
                    continue

                # 주차장 자동차 경로 조회 성공
                if retry_route.get("result_code") == 0:

                    route = retry_route
                    result_code = 0

                    # 주차장과 관광지 사이 직선거리
                    try:
                        distance_m = int(
                            parking.get("distance")
                        )

                    except (TypeError, ValueError):
                        distance_m = None

                    # 대체 주차장 정보 저장
                    parking_info = {
                        "name": parking_name,
                        "address": (
                            parking.get("road_address_name")
                            or parking.get("address_name")
                        ),
                        "longitude": parking_x,
                        "latitude": parking_y,
                        "distance_m": distance_m
                    }

                    print("===== 주차장 경로 조회 성공 =====")
                    print("주차장 이름:", parking_name)
                    print("관광지까지 직선거리:", distance_m, "m")

                    # 경로 조회 성공 시 반복문 종료
                    break

            # 주변 주차장 경로까지 모두 실패한 경우
            if result_code != 0:
                raise HTTPException(
                    status_code=404,
                    detail=(
                        "목적지 주변 자동차 경로와 "
                        "이용 가능한 주차장 경로를 찾지 못했습니다."
                    )
                )

        # ----------------------------------------------------
        # 4-3. 기타 자동차 경로 오류 처리
        # ----------------------------------------------------

        if result_code != 0:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"자동차 경로 탐색 실패: "
                    f"{result_code} - {result_msg}"
                )
            )


    # ========================================================
    # 5. 자동차 이동 거리 및 시간 정보 추출
    # ========================================================

    summary = route.get("summary")

    if not summary:
        raise HTTPException(
            status_code=502,
            detail="자동차 경로 요약 정보가 없습니다."
        )

    # 실제 도로 경로 좌표 저장
    coordinates = []

    for section in route.get("sections") or []:

        for road in section.get("roads") or []:

            vertexes = road.get("vertexes") or []

            for i in range(0, len(vertexes) - 1, 2):

                coordinates.append({
                    "longitude": vertexes[i],
                    "latitude": vertexes[i + 1]
                })

    # 자동차 경로 좌표 유효성 확인
    if len(coordinates) < 2:
        raise HTTPException(
            status_code=502,
            detail="자동차 이동 경로 좌표가 부족합니다."
        )


    # ========================================================
    # 6. 최종 자동차 경로 결과 반환
    # ========================================================

    return {
        "transport": "car",

        # 이동 거리 (미터 → km)
        "distance_km": round(
            summary["distance"] / 1000, 2
        ),

        # 예상 이동 시간 (초 → 분)
        "duration_min": round(
            summary["duration"] / 60, 1
        ),

        # 예상 통행료
        "toll_fee": summary["fare"]["toll"],

        # 실제 도로 경로 좌표
        "coordinates": coordinates,

        # 대체 주차장 정보
        "parking": parking_info
    }