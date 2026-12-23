
from fastapi import APIRouter
from pydantic import BaseModel
from services.emotion_service import load_emotion_labels

router = APIRouter()

# 사용자가 보내는 데이터 형식
class EmotionRequest(BaseModel):
    text: str

# 감정 분석 요청을 받는 API
@router.post("/analyze-emotion")
def analyze_emotion(request: EmotionRequest):
    return {
        "message": "감정 분석 요청 성공",
        "text": request.text
    }


@router.get("/api/emotions")
def get_emotions():
    # 기존 감정 건별 데이터 불러오기 
    labels = load_emotion_labels()

    #감정 목록 반환 
    return labels