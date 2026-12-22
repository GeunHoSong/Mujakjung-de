from services.wellness_service import get_wellness_tours

try:
    result= get_wellness_tours(
        page_no=1,
        num_of_rows=5
    )


    header = result["response"]["header"]
    body = result["response"]["body"]

    print("결과 코드", header["resultCode"])
    print("결과 메시지", header["resultMsg"])
    print("전체 관광지 수", body["totalCount"])

    print("응답 헤더", header)
    print("응답 바디", body)

    items = body.get("items") or {}
    for item in items.get("item", {}):
        print("--------------------")
        print("관광지명", item.get("title"))
        print("주소", item.get("baseAddr"))
        print("위도", item.get("mapY"))
        print("경도", item.get("mapX"))
        print("이미지", item.get("orgImage"))
        print("웰니스 테마", item.get("wellnessThemaCd"))
except Exception as e:
    print("API 테스트 실행", type(e).__name__)