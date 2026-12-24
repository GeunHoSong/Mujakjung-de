from fastapi import APIRouter
from services.theme_service  import load_theme_labels

# 테마 여행 라우터 생성 
router = APIRouter()

# 테마 여행 키워드 조회api
@router.get("/api/themes")
def get_themes():
    #테마 여행 데이터 불러오기 
    labels = load_theme_labels()

    #테마 및 세부 키워드 반환 
    return labels