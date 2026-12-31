import os
import requests
from dotenv import load_dotenv

load_dotenv()

tour_api_key = os.getenv("TOUR_API_KEY")


# 1. 관광지 이미지 조회
def get_tour_image(keyword: str):

    # 검색어 및 API 키 확인
    if not keyword or not tour_api_key:
        return None

    url = "https://apis.data.go.kr/B551011/KorService2/searchKeyword2"

    params = {
        "serviceKey": tour_api_key,
        "numOfRows": 10,
        "pageNo": 1,
        "MobileOS": "ETC",
        "MobileApp": "Mujakjung",
        "_type": "json",
        "keyword": keyword
    }

    try:
        # 관광공사 API 호출
        response = requests.get(url, params=params, timeout=15)

        # API 요청 제한 확인
        if response.status_code == 429:
            print("관광공사 API 요청 제한(429)")
            return None

        response.raise_for_status()

        # JSON 데이터 변환
        data = response.json()

        # 2. 응답 데이터 구조 확인
        for key in ("response", "body", "items", "item"):

            if not isinstance(data, dict):
                print("관광지 검색 결과 없음:", keyword)
                return None

            data = data.get(key)

        # 3. 검색 결과가 리스트인 경우 첫 번째 장소 선택
        if isinstance(data, list):
            data = data[0] if data else None

        # 검색 결과 유효성 검사
        if not isinstance(data, dict):
            print("관광지 검색 결과 없음:", keyword)
            return None

        # 4. 관광지 대표 이미지 추출
        for key in ("firstimage", "firstimage2"):

            image_url = data.get(key)

            if isinstance(image_url, str) and image_url.strip():
                print("관광지 이미지 조회 성공:", keyword)
                return image_url.strip()

        # 이미지가 없는 경우
        print("등록된 관광지 이미지 없음:", keyword)
        return None

    except requests.RequestException as e:
        print("관광공사 API 연결 오류:", type(e).__name__)
        return None

    except ValueError:
        print("관광공사 JSON 변환 오류")
        return None