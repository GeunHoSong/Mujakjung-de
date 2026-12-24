import json
from pathlib import Path

# 프로 젝트 기본 경로 
BASE_DIR = Path(__file__).resolve().parent.parent


#테마 여행 json 파일 경로 
LABEL_PATH = BASE_DIR / "data" / "theme_labels.json"

# 테마 여행 불러오기 
def load_theme_labels():
    with open(LABEL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)