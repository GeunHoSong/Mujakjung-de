import os
import requests
from dotenv import load_dotenv

load_dotenv()

TOUR_API_KEY = os.getenv("TOUR_API_KEY")
BASE_URL = (
    "https://apis.data.go.kr/B551011/WellnessTursmService"
)

# 웰니스 관광지 목록 조회
def get_wellness_tours(page_no=1, num_of_rows=10):
    if not TOUR_API_KEY:
        raise ValueError("TOUR_API_KEY가 설정되지 않았습니다.")

    url = f"{BASE_URL}/areaBasedList"

    params ={
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "Mujakjung",
        "_type": "json",
        "langDivCd": "KOR",
        "pageNo": page_no,
        "numOfRows": num_of_rows,
        "arrange": "C"
    }

    response = requests.get(
        url, 
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()
# 웰니스 관광지 상세정보 조회
def get_wellness_detail(content_id):
    if not TOUR_API_KEY:
        raise ValueError("TOUR_API_KEY가 설정되지 않았습니다.")
    url = f"{BASE_URL}/detailCommon"

    params = {
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "Mujakjung",
        "_type": "json",
        "langDivCd": "KOR",
        "contentId": content_id,
        "pageNo": 1,
        "numOfRows": 10
    }

    response = requests.get(
        url,
        params= params,
        timeout= 15
    )

    response.raise_for_status()

    return response.json()