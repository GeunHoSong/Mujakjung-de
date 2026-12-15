import os
import json
import pickle
import time
import requests

from dotenv import load_dotenv
from search import EMBEDDINGS_INPUT_PATH

load_dotenv()

# 카카오 REST API 키 불러오기
KAKAO_API_KEY = (
    os.getenv("KAKAO_REST_API_KEY")
    or os.getenv("KAKAO_API_KEY")
)

#카카오 주소 검색 주소 api 
KAKAO_ADDRESS_URL = "https://dapi.kakao.com/v2/local/search/address.json"
#좌표 데이터 저장 경로 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUT_PATH = os.path.join(
    BASE_DIR,
    "data",
    "tour_coordinates.json"
)

# 데스트 관광지 개수 
TEST_LIMIT = 5

# 주소를 위도와 경도로 변환
def get_coordinates(address):
    if not address or not KAKAO_API_KEY:
        return None

    headers = {
        "Authorization": f"KakaoAK {KAKAO_API_KEY}"
    }

    params = {
    "query": address
    }

    response  = requests.get(
        KAKAO_ADDRESS_URL,
        headers= headers,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    documents= response.json().get("documents", [])

    if not documents:
        return None

    place = documents[0]

    return {
         "latitude": float(place["y"]),
        "longitude": float(place["x"])
    }
# 관광지 좌표 수집 테스트
def collect_coordinates():

    with open(EMBEDDINGS_INPUT_PATH, "rb") as f:
        embedding_data = pickle.load(f)

    coordinates_data = []

    for item in embedding_data[:TEST_LIMIT]:

        tour = item["data"]

        name = tour.get("관광지명")
        address = tour.get("소재지도로명주소")

        coordinates = get_coordinates(address)
        if coordinates is not None:
            coordinates_data.append({
                "name": name,
                "address" : address,
                "latitude": coordinates["latitude"],
                "longitude" : coordinates["longitude"]
            })

        print(f"관광지명: {name}")
        print(f"주소: {address}")
        print(f"좌표: {coordinates}")
        print("-" * 50)

        time.sleep(0.3)

    print(f"좌표 수정 성공:  {len(coordinates_data)}건")


if __name__ == "__main__":
    collect_coordinates()