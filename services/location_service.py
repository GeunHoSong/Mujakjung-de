import re

# 1. 지역별 별칭 관리 
LOCATION_ALIASES = {
    "강화도": "강화군",
    "영종도": "영종도",
    "제주도": "제주",
    "울릉도": "울릉군",
    "거제도": "거제시"
}
# 목적지 주소에서 행정 구역 자료 추촐 
def extract_region(address: str) -> str :
    if not address:
        return ""
    #주소를 공백을 기준으로 으로 분리 
    parts = address.strip().split()

    # 시 군 구 단위 행정 구역 추출 
    for part in parts[1:]:
        if re.fullmatch(fr"[가-힣]+[시군구]", part):
            return part
    return ""

#2. 목적지 지역별 
def normalize_destination(destination: str) -> str:
    if not destination: 
        return ""
    destination = destination.strip()

    return LOCATION_ALIASES.get(
        destination, 
        destination
    )

# 3. 목적지와 실제 주소 일치 여부 확인 
def matches_destination(
        destination: str,
        address: str
)-> bool:
    if not destination:
        return True
    if not address:
        return False
    normalized = normalize_destination(destination)

    # 영종도는 인천 중구 전체와 일치를 하면 안되므로 별로  처리 
    if destination.strip()== "영종도":
        return "인천" in address and any(
            name in address 
            for name in [
                "영종", "운서동", "운남동",
                "운북동", "중산동", "운서로"
            ]
        )
    return normalized in address