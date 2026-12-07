# KOSIS 경제활동인구 시각화

KOSIS 월별 경제활동인구 통계에서 기간과 연령대를 선택하고, 연령대별 추이를 선 그래프로 비교하는 Python 프로그램입니다.

## 실행

```powershell
python -m pip install -r requirements.txt
$env:KOSIS_API_KEY = "발급받은_KOSIS_키"
python prog2.py
```

연령대 코드는 쉼표로 구분합니다. 예를 들어 `10,20`은 20대와 30대입니다. 시작과 종료 월은 `YYYY-MM` 형식으로 입력합니다. 한글 폰트를 지정하려면 `KOSIS_FONT_PATH`에 설치된 글꼴 파일의 경로를 설정하세요.
