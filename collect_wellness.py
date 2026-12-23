import json
import time
from pathlib import Path

from services.wellness_service import get_wellness_tours

# 저장 경로 설정 
OUTPUT_PATH = Path("data/wellness_tours.json")

# 전체 관광지 저장 테스트 
all_tours = []

# 페이지 설정 
page_no =1
num_of_rows = 15


while True:
    result = get_wellness_tours(
        page_no=page_no,
        num_of_rows=num_of_rows
    )

    response = result["response"]
    header = response["header"]

    #API  응답 확인 
    if header.get("resultCode") != "0000":
        raise RuntimeError("웰니스 API 조회 실패")
    body = response["body"]

    total_count = int(body["totalCount"])

    items = body.get("items") or {}
    tours = items.get("item", [])

    if not tours:
        break
    all_tours.extend(tours)

    print(
    f"{page_no}페이지 수집 완료 "
    f"({len(all_tours)}/{total_count})"
    )

    # 전체 수정 완료 확인 
    if len(all_tours) >= total_count:
        break

    page_no +=1
    time.sleep(0.5)

# JSON 파일 저장
OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(
        all_tours,
        f, 
        ensure_ascii=False,
        indent=4
    )

print("전체 수집 완료", len(all_tours), "건")
print("저장 완료", OUTPUT_PATH)

