import pickle

# 기존 관광지 임베딩 불러오기 
with open("tour_embeddings_openai.pkl", "rb") as f:
    existing_data = pickle.load(f)
# 복구된 신규 관광지 임베딩 불러오기 
with open("hidden_embeddings_fixed.pkl", "rb") as f:
    new_data = pickle.load(f)

print("기준 관광지 수", len(existing_data))
print("신규 관광지 수 ",len(new_data))
# 기존 관광지와 신규 관광지 병합
merged_data = existing_data + new_data
#ID 중복 확인 
all_ids = [tour["id"] for tour in  merged_data]

if len(all_ids) != len(set(all_ids)):
    raise ValueError("중복된 관광지 ID가 있습니다")

# 임베딩 지원 확안 
for tour in  merged_data:
    if len(tour["embedding"]) != 1536:
        raise ValueError("임베딩 자원이 일치 하지 않습니다")
# 관광지 별 주소 중복 확인 
tour_keys = [
    (
        tour["data"]["관광지명"].strip(),
        tour["data"]["소재지도로명주소"].strip()
    )
    for tour in merged_data
]

if len(tour_keys) != len(set(tour_keys)):
    raise ValueError("중복된 관광지 데이터가 있습니다")

# 병합된 데이터를 새로운 파일로 지정 
with open("tour_embeddings_merged.pkl", "wb") as f:
    pickle.dump(merged_data, f)
print("최종 관광지 수", len(merged_data))
print("고유 ID 개수", len(set(all_ids)))
print("병합 파일 저장 완료")