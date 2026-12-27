import json
from pathlib import Path

# 프로 젝트 기본 경로 
BASE_DIR = Path(__file__).resolve().parent.parent


#테마 여행 json 파일 경로 
LABEL_PATH = BASE_DIR / "data" / "theme_labels.json"

# 웰니스 관광지 JSON 파일 경로
WELLNESS_PATH = BASE_DIR / "data" / "wellness_tours.json"

# 테마 여행 불러오기 
def load_theme_labels():
    with open(LABEL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

# 웰니스 관광지 불러오기
def load_wellness_tours():
    with open(WELLNESS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
# 웰니스 키워드 매핑
WELLNESS_KEYWORD_MAP = {
    "WELLNESS_01": [
        "치유의숲", "치유숲", "건강숲", "산림치유"
    ],
    "WELLNESS_02": [
        "온천", "스파", "spa", "유황천"
    ],
    "WELLNESS_03": ["명상"],
    "WELLNESS_04": ["요가"],
    "WELLNESS_05": ["템플스테이"]
}
# 웰니스 키워드 기반 관광지 검색
def search_wellness_tours(selected_keywords: list[str]):
    tours = load_wellness_tours()

    if not selected_keywords:
        return tours

    search_words = set()

    for code in selected_keywords:
        search_words.update(
            WELLNESS_KEYWORD_MAP.get(code, [])
        )

    results = []

    for tour in tours:
        title = "".join(
            (tour.get("title") or "").lower().split()
        )

        if any(word in title for word in search_words):
            results.append(tour)

    return results

# 선택한 테마 키워드 코드를 한글 이름으로 변환
def get_theme_keyword_names(
    theme: str,
    selected_keywords: list[str]
):
    if not theme or not selected_keywords:
        return []

    # 테마 라벨 불러오기
    theme_labels = load_theme_labels()

    # 선택한 테마 정보 가져오기
    theme_data = theme_labels.get(theme)

    if not theme_data:
        return []

    # 키워드 코드와 이름 매핑
    keyword_map = {
        item["code"]: item["name"]
        for item in theme_data.get("keywords", [])
    }

    # 선택한 키워드 이름 반환
    return [
        keyword_map[code]
        for code in selected_keywords
        if code in keyword_map
    ]


# 테마 이름을 테마 코드로 변환 
def normalize_theme_code(theme: str | None):
    if not theme:
        return None

    theme_labels = load_theme_labels()

    for code , data in theme_labels.items():
        if theme.strip() in (code, data["name"]):
            return code

    return None                  