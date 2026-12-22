from services.wellness_service import get_wellness_detail

try:
    result = get_wellness_detail("3526115")

    response = result["response"]
    header= response["header"]


    response = result["response"]
    header = response["header"]
    body = response.get("body") or {}

    print("결과 검색", header.get("resultCode"))
    print("결과 메시지", header.get("resultMsg"))

    items = body.get("items") or {}

    for item in items.get("item", []):
        print("----------------")
        print("관광지명", item.get("title"))
        print("주소", item.get("baseAddr"))
        print("상세 설명", item.get("overview"))
        print("전화 번호", item.get("tel"))
        print("홈페이지", item.get("homepage"))

        #실제 응답 필드 확인 
        print("응답 필드", list(item.keys()))
except Exception as e:
    print("오류 유형",  type(e).__name__)

    if isinstance(e, KeyError):
        print("누적된 필드", e.args)