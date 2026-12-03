
# ==========================================
# 1. 필요한 라이브러리 불러오기
# ==========================================

import os
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# ==========================================
# 2. 환경 변수 및 OpenAI 클라이언트 설정
# ==========================================

# .env 파일에 저장된 환경 변수를 불러옴
load_dotenv()

# 환경 변수에서 OpenAI API 키를 가져와 클라이언트 생성
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ==========================================
# 3. 감정 라벨 JSON 파일 경로 설정
# ==========================================

# 현재 파일의 위치를 기준으로 상위 폴더 경로 확인
BASE_DIR = Path(__file__).resolve().parent.parent

# data 폴더 안에 있는 emotion_labels.json 파일 경로 설정
LABEL_PATH = BASE_DIR / "data" / "emotion_labels.json"


# ==========================================
# 4. 감정 라벨 데이터 불러오기
# ==========================================

def load_emotion_labels():
    """
    emotion_labels.json 파일을 읽어서
    감정 분류 데이터를 파이썬 딕셔너리로 반환하는 함수
    """

    # JSON 파일을 UTF-8 인코딩으로 열기
    with open(LABEL_PATH, "r", encoding="utf-8") as file:

        # JSON 데이터를 파이썬 딕셔너리로 변환
        labels = json.load(file)

    # 불러온 감정 라벨 데이터 반환
    return labels


# ==========================================
# 5. 전체 세부 감정 개수 계산
# ==========================================

def count_emotions():
    """
    감정 라벨 JSON에 저장된
    전체 세부 감정 개수를 계산하는 함수
    """

    # JSON에서 감정 라벨 데이터 불러오기
    labels = load_emotion_labels()

    # 전체 감정 개수를 저장할 변수
    total = 0

    # 각 감정 대분류를 하나씩 반복
    for category in labels.values():

        # 각 대분류 안에 있는 세부 감정 개수를 더함
        total += len(category["emotions"])

    # 계산한 전체 감정 개수 반환
    return total


# ==========================================
# 6. 사용자 문장 감정 및 목적지 분석
# ==========================================

def analyze_emotion(text: str):
    """
    사용자가 입력한 문장을 OpenAI 모델에 전달하여
    감정과 여행 목적지를 분석하는 함수

    Args:
        text (str): 사용자가 자유롭게 입력한 문장

    Returns:
        dict: 입력 문장, 감정 분석 결과,
              판단 이유, 여행 목적지
    """

    # 감정 분석에 사용할 라벨 데이터 불러오기
    labels = load_emotion_labels()

    # OpenAI Responses API를 사용하여 분석 요청
    response = client.responses.create(

        # 사용할 AI 모델 지정
        model="gpt-4.1-mini",

        # AI에게 전달할 대화 내용
        input=[
            {
                "role": "system",

                "content": (
                    "당신은 무작정 AI 감정 및 여행 목적지 분석가입니다.\n"

                    # ==================================
                    # 6-1. 사용자 감정 분석 규칙
                    # ==================================

                    "사용자의 문장에서 나타나는 감정을 분석하세요.\n"
                    "제공된 감정 라벨 데이터만 사용하세요.\n"
                    "복합 감정은 여러 개 반환할 수 있습니다.\n"
                    "각 감정은 가장 적절한 세부 감정 하나만 선택하세요.\n"

                    # ==================================
                    # 6-2. 여행 목적지 추출 규칙
                    # ==================================

                    "사용자가 방문하고 싶은 여행 목적지를 추출하세요.\n"
                    "목적지는 실제 행정구역의 지역명으로 반환하세요.\n"
                    "광역 지역은 서울, 부산, 인천, 제주, 강원처럼 짧은 지역명으로 반환하세요.\n"
                    "시군구가 명확하면 강릉시, 수원시, 해운대구처럼 반환하세요.\n"
                    "지역명에 여행, 근처, 주변 등의 표현을 포함하지 마세요.\n"

                    # ==================================
                    # 6-3. 잘못된 목적지 추출 방지
                    # ==================================

                    "출발지와 여행 목적지를 반드시 구분하세요.\n"
                    "출발지만 언급한 경우 목적지는 null을 반환하세요.\n"
                    "방문하기 싫다고 표현한 지역은 제외하세요.\n"
                    "목적지는 사용자가 직접 지정한 지역만 추출하세요.\n"
                    "사용자가 지역을 지정하지 않았다면 반드시 null을 반환하세요.\n"
                    "감정, 분위기, 여행 취향만으로 목적지를 추측하지 마세요.\n"
                    "사용자가 언급하지 않은 목적지를 임의로 생성하지 마세요.\n"
                    "목적지가 불명확하면 null을 반환하세요.\n"
                    "당신의 역할은 목적지 추출이며 여행지 추천이 아닙니다.\n"

                    # ==================================
                    # 6-4. 목적지 분석 예시
                    # ==================================

                    "예시: 서울로 여행 갈래 -> 서울\n"
                    "예시: 부산으로 떠나고 싶어 -> 부산\n"
                    "예시: 제주도로 여행 가고 싶어 -> 제주\n"
                    "예시: 인천에서 부산으로 갈래 -> 부산\n"
                    "예시: 서울 말고 강릉으로 갈래 -> 강릉시\n"
                    "예시: 인천에서 출발하고 싶어 -> null\n"
                    "예시: 너무 지쳐서 조용한 곳에서 쉬고 싶어 -> null\n"
                    "예시: 바다를 보면서 힐링하고 싶어 -> null\n"
                    "예시: 아무 곳이나 떠나고 싶어 -> null\n"
                    "예시: 가까운 곳으로 여행 가고 싶어 -> null\n"
                    "예시: 혼자 여행 가고 싶어 -> null\n"

                    # ==================================
                    # 6-5. JSON 응답 규칙
                    # ==================================

                    "반드시 JSON 형식으로 응답하세요.\n"
                    "다른 설명이나 Markdown은 출력하지 마세요.\n"
                    "destination은 문자열 또는 JSON null로 반환하세요.\n"
                    "목적지가 없을 경우 문자열 'null'이 아닌 JSON null을 사용하세요.\n"

                    # AI가 따라야 할 JSON 응답 구조
                    "응답 형식:\n"
                    "{"
                    '"emotions": ['
                    '{"category": "SAD", "code": "SAD_05", "name": "무기력"}'
                    '],'
                    '"reason": "감정 판단 이유",'
                    '"destination": null'
                    "}"

                    # 실제 감정 라벨 데이터를 AI에게 전달
                    "\n감정 라벨 데이터:\n"
                    f"{json.dumps(labels, ensure_ascii=False)}"
                )
            },
            {
                # 사용자가 입력한 실제 문장 전달
                "role": "user",
                "content": text
            }
        ]
    )

    # AI가 반환한 JSON 문자열을 파이썬 딕셔너리로 변환
    result = json.loads(response.output_text)

    # ======================================
    # 6-6. 목적지 반환값 정리
    # ======================================

    destination = result.get("destination")

    # 목적지가 문자열인 경우 불필요한 공백 제거
    if isinstance(destination, str):
        destination = destination.strip()

        # 잘못된 null 문자열이나 빈 문자열 처리
        if destination.lower() in ("", "null", "none"):
            destination = None

    # 문자열이나 None이 아닌 잘못된 데이터 처리
    elif destination is not None:
        destination = None
        if destination:
            region_name = destination

            # 행정 구역 점미사 제거
            if region_name.endswoth(("시", "군", "구")):
                region_name = region_name[:-1]

            #사용자 입력에  지역명이 없으면 목적지 최소화
            if region_name not in text:
                destination = None

    # ======================================
    # 6-7. 최종 분석 결과 반환
    # ======================================

    return {
        "text": text,
        "emotions": result["emotions"],
        "reason": result["reason"],
        "destination": destination
    }
