import os
from pathlib import Path

import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# ✅ 한글 폰트 설정: matplotlib에서 한글이 깨지지 않도록 한글 폰트를 직접 지정합니다.
font_path = Path(os.environ.get("KOSIS_FONT_PATH", "C:/Windows/Fonts/H2GTRE.TTF"))
if font_path.is_file():
    fm.fontManager.addfont(str(font_path))
    font_prop = fm.FontProperties(fname=font_path, size=10)
    plt.rc('font', family=font_prop.get_name(), size=10)
plt.rcParams['axes.unicode_minus'] = False  # 마이너스 기호가 깨지는 현상 방지

# ✅ 사용자 안내: 사용할 수 있는 연령대 코드 출력
print("\n🧾 연령대 코드 직접 입력 (KOSIS 기준):")
print("00: 15세 이상 전체")
print("75: 15~19세, 10: 20~29세, 20: 30~39세, 30: 40~49세")
print("40: 50~59세, 50: 60~64세, 60: 65~69세, 63: 70~74세, 70: 75세 이상")

# ✅ 사용자로부터 연령대 코드 입력 받기 (예: 10,20)
user_input = input("\n연령대 코드 입력 (쉼표로 구분, 예: 10,20): ").strip()
age_codes = [code.strip() for code in user_input.split(',') if code.strip()]

# ✅ 사용자로부터 시작 및 종료 시점 입력 받기
start_input = input("시작 시점 입력 (1996년 이전 데이터X, 입력 예)2025-03): ").strip()
end_input = input("종료 시점 입력 (1996년 이전 데이터X, 입력 예)2025-03): ").strip()

# ✅ 날짜 형식 확인 및 변환 (형식 오류 시 프로그램 종료)
try:
    start_date = pd.to_datetime(start_input, format='%Y-%m')
    end_date = pd.to_datetime(end_input, format='%Y-%m')
except ValueError:
    print("❌ 잘못된 날짜 형식입니다. 날짜는 'YYYY-MM' 형식이어야 합니다.")
    exit()

# ✅ KOSIS API 요청 설정
api_key = os.environ.get("KOSIS_API_KEY", "").strip()
if not api_key:
    raise SystemExit("KOSIS_API_KEY 환경 변수를 설정하세요.")

url = 'https://kosis.kr/openapi/Param/statisticsParameterData.do'
params = {
    'method': 'getList',
    'apiKey': api_key,  # KOSIS 인증키
    'itmId': 'T10',  # 항목 ID: 경제활동인구 수
    'objL1': '+'.join(age_codes),  # 연령대 코드들을 '+'로 이어붙임
    'format': 'json',  # 응답 형식
    'jsonVD': 'Y',  # JSON 버전
    'prdSe': 'M',  # 월간 자료 요청
    'startPrdDe': start_date.strftime('%Y%m'),  # 시작 연월
    'endPrdDe': end_date.strftime('%Y%m'),  # 종료 연월
    'orgId': '101',  # 통계청 기관 ID
    'tblId': 'DT_1DA7002S',  # 통계표 ID
}

# ✅ API 요청 및 응답 처리
response = requests.get(url, params=params)
data = response.json()
df = pd.DataFrame(data)  # JSON 데이터를 DataFrame으로 변환

# ✅ 데이터 전처리
df['PRD_DE'] = pd.to_datetime(df['PRD_DE'], format='%Y%m')  # 연월 데이터를 날짜 형식으로 변환
df['DT'] = pd.to_numeric(df['DT'], errors='coerce')  # 값이 숫자가 아닐 경우 NaN 처리
df = df.dropna(subset=['DT'])  # NaN 데이터 제거
df = df.sort_values('PRD_DE')  # 시간 순 정렬

# ✅ 연령대 코드에 해당하는 이름(라벨) 매핑 딕셔너리 생성
age_code_to_label = df[['C1', 'C1_NM']].drop_duplicates().set_index('C1')['C1_NM'].to_dict()

# ✅ 시각화 시작
plt.figure(figsize=(12, 6))  # 그래프 크기 설정

# ✅ 각 연령대별로 선 그래프 그리기
for code in age_codes:
    sub_df = df[df['C1'] == code].sort_values('PRD_DE')  # 해당 연령대만 필터링
    label = age_code_to_label.get(code, f"연령대 코드 {code}")  # 라벨명 설정
    plt.plot(sub_df['PRD_DE'], sub_df['DT'], marker='o', markersize=4, label=label)

# ✅ 그래프 제목, 축 라벨, 범례 등 설정
plt.title(f"연령별 경제활동 인구 수 ({start_input} ~ {end_input})", fontsize=14)
plt.xlabel("기간", fontsize=12)
plt.ylabel(f"인구 ({df['UNIT_NM'].iloc[0]})", fontsize=12)  # 단위 자동 표시
plt.legend(title="연령대")
plt.grid(True)
plt.xticks(rotation=45)  # x축 레이블 기울이기
plt.tight_layout()  # 레이아웃 자동 정리
plt.show()  # 그래프 출력
