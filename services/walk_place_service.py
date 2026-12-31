import json
import math
from pathlib import Path
from functools import lru_cache

# 1. 공원 데이터 파일 경로 설정
DATA_DIR = Path(__file__).resolve().parent.parent/ "data"

PARK_FILE = DATA_DIR / "전국도시공원정보표준데이터.json"

# 2. 전국 도시공원 데이터 불러오기
@lru_cache(maxsize=1)
def load_park_data():
    # JSON 파일 읽기
    with  PARK_FILE.open(encoding="utf-8-sig") as f:
        data = json.load(f)

    # 공원 목록 추출
    records = (
        data if isinstance(data, list)
        else data.get("records", [])
    )
    print("전국 도시 공원 로드 완료", len(records),"건")

    return records

# 3. 두 지점 사이의 직선거리 계산 (km)
def calculate_distance(lat1:float , lon1:float, lat2: float, lon2:float)-> float:
    # 지구의 평균 반지름 (km)
    earth_redius = 6371.0

    # 위도와 경도를 라디안으로 변환
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    #위도 경도 차이 계산 
    dlat = lat2 -lat1
    dlon = lon2 -lon1

    # 하버사인 공식

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    a = min(1.0 , max(0.0, a))

    c= 2* math.atan2(
        math.sqrt(a), math.sqrt(1 -a )
    )

    return earth_redius *c 
# 4. 출발지 주변 공원 검색
def search_nearby_parks(latitude: float, longitude: float,max_distance_km: float = 2.0,limit: int = 5):
    # 전국 공원데이터 불러오가
    parks = load_park_data()

    # 주변 공원 저장
    nearby_parks= []

    for park in parks:
        # 공원 이름 가져오기 
        name = (park.get("공원명") or "").strip()

        if not name:
            continue
        # 공원 위도 및 경도 가져오기
        try:
            park_lat = float(park.get("위도"))
            park_lon = float(park.get("경도"))
        except (TypeError , ValueError):
            continue
        # 유효하지 않은 좌표 제외
        if not (-90 <= park_lat <= 90):
            continue
        if not (-180 <= park_lon <= 180):
            continue
        # 출발지와 공원 사이의 직선거리 계산
        distance = calculate_distance(
            latitude,
            longitude,
            park_lat,
            park_lon    
        )
        # 최대 이동 거리 초과 시 제외
        if distance> max_distance_km:
            continue
        # 공원 정보 저장
        nearby_parks.append({
            "name": name,
            "category": "관광지",
            "address": (
                park.get("소재지도로명주소")
                or park.get("소재지지번주소")
                or ""
            ),
            "x":park_lon,
            "y":park_lat,
            "distance_km": round(distance, 3),
            "park_type": park.get("공원구분"),
            "source": "전국도시공원정보표준데이터"
        })
    # 5. 가까운 공원부터 정렬    
    nearby_parks.sort(key=lambda park: park["distance_km"])

    print("===== 주변 공원 검색 결과 =====")
    print("반경:", max_distance_km, "km")
    print("검색된 공원 수:", len(nearby_parks))

    for park in nearby_parks[:limit]:
        print(park["name"], park["distance_km"], "km")

    # 가까운 공원최대 5개 반환 
    return nearby_parks[:limit]