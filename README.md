# 📦 Olist 브라질 이커머스 데이터 분석 & 대시보드

브라질 온라인 마켓플레이스 **Olist** 의 실제 주문 데이터(약 10만 건)를 pandas · plotly 로 탐색적 데이터 분석(EDA)하고,
분석 결과를 **Streamlit 대시보드**로 만들어 배포한 프로젝트입니다.

- **대시보드 바로 가기**: https://olist-ecommerce-sinaboro.streamlit.app
  (Streamlit Community Cloud 무료 배포 — 한동안 접속이 없으면 잠들어 있다가, 접속 후 버튼을 누르면 1분 안에 다시 켜집니다)

- **기초 학습 교안 (PDF, 56쪽) — 데이터 분석이 처음이라면 여기부터**: [docs/Olist_데이터분석_기초_학습교안.pdf](docs/Olist_데이터분석_기초_학습교안.pdf)
  — 실습 환경 준비, pandas 준비운동, 테이블 관계, 불러오기 · 전처리 · 합치기, 고객 · 매출 · 시간 · 카테고리 · 배송 · 리뷰 분석. 코드마다 실제 실행 결과와 그래프, 결과 해석, 흔한 실수, 장별 실습 문제와 정답 확인표 수록
- **분석 · 배포 학습 교안 (PDF, 52쪽)**: [docs/Olist_이커머스_분석과_서비스배포_학습교안.pdf](docs/Olist_이커머스_분석과_서비스배포_학습교안.pdf)
  — 노트북 3개 보충 설명, 주요 인사이트 10가지, GitHub · Streamlit Cloud 배포 따라 하기(실제 화면), 내 도메인으로 확장하는 방법

## 수업 순서 (초보자 과정, 총 12시간 기준)

| 차시 | 시간 | 기초 교안 | 내용 | 노트북 |
|---|---|---|---|---|
| 1 | 2시간 | 1 ~ 2장 | 실습 환경 준비, pandas 준비운동(작은 표로 열 선택 · 조건 · groupby · merge) | 새 노트북에 따라 치기 |
| 2 | 2시간 | 3 ~ 4장 | 데이터 소개와 테이블 관계(키), 불러오기 · 살펴보기 · 결측치 | 01 PART A |
| 3 | 2시간 | 5 ~ 6장 | 전처리(분석 대상 정의, 날짜 변환), 테이블 합치기와 행 수 검증 | 01 PART C 앞부분 |
| 4 | 2시간 | 7 ~ 8장 | 고객 수 · 재구매율 · 지역 · 결제 수단, 객단가 · 월별 매출 · 공정한 비교 | 01 PART B · C |
| 5 | 2시간 | 9 ~ 10장 | 요일 · 시간 패턴, 카테고리, 배송 기간 · 지연율 · 리뷰 | 02 PART D ~ F |
| 6 | 2시간 | 11장 | 정리, 종합 실습(미니 프로젝트) 발표 | 01 · 02 연습문제 |
| (선택) | 4시간 | 분석 · 배포 교안 | Streamlit 대시보드 만들기, GitHub · Streamlit Cloud 배포 | 03 |

수업 중에는 `notebooks/` 폴더에 빈 노트북을 만들어 기초 교안의 코드를 직접 따라 치고, 복습할 때 01 · 02 노트북을 처음부터 실행해 보는 방식을 권장합니다.
교안과 노트북은 같은 변수 이름(`orders`, `payments`, `delivered`, `sales`, `ship` 등)을 씁니다.

## 구성

```
├── app.py                  ← Streamlit 대시보드 (배포되는 앱)
├── requirements.txt        ← 배포 서버가 설치할 패키지
├── .streamlit/config.toml  ← 대시보드 테마
├── data/
│   ├── olist_….csv.gz (8개) · product_category_name_translation.csv.gz
│   │                       ← Kaggle 원본 9개를 압축한 것 (126MB → 44MB) — 노트북 실습용
│   ├── orders.csv.gz       ← 대시보드용 가공 데이터 (필요한 열만 추려 압축, 약 2.4MB)
│   └── items.csv.gz
├── docs/                   ← 학습 교안 PDF 2종 (+ images/ 교안 그림)
├── guide/                  ← 기초 학습 교안 원고 (마크다운)
├── tools/                  ← 교안 빌더 (원고의 코드를 실제로 실행해 PDF 생성)
└── notebooks/              ← 분석 노트북 (실행 결과 포함)
    ├── 01_데이터이해_고객_매출.ipynb
    ├── 02_시간패턴_카테고리_배송리뷰.ipynb
    └── 03_대시보드_만들기와_GitHub_배포.ipynb
```

| 노트북 | 내용 |
|---|---|
| 01 | 9개 테이블의 연결 구조(키), 분석 대상 정의, 고객 수 · 재구매율, 지역, 결제 수단, 객단가, 월별 매출 |
| 02 | 일 · 요일 · 시간 패턴, 공정한 기간 비교, 카테고리 판매량 vs 매출, 파레토, 배송 기간 · 지연율, 배송 지연과 리뷰 점수, 지역별 배송 |
| 03 | 배포용 데이터 가공 → `app.py` 작성 → 자동 테스트 → GitHub push → Streamlit Community Cloud 배포 |

## 주요 인사이트

| 영역 | 발견 |
|---|---|
| 고객 | 실제 고객 96,096명 중 **재구매율 약 3%**, 고객의 42% 가 상파울루(SP) |
| 매출 | 같은 1~8월 기준 1년 새 매출 **+143%**, 성장은 객단가가 아니라 **주문 수** 증가 덕분 |
| 시간 | 2017-11-24 블랙프라이데이 하루 1,100건+, 평일 낮 시간대에 주문 집중 |
| 카테고리 | 판매 수량 1위 bed_bath_table, 매출 1위 health_beauty, 상위 10개 카테고리가 매출의 62% |
| 배송 · 리뷰 | 배송 지연 시 평균 리뷰 **4.28 → 2.55점**, 성수기 지연율 14~21%, 북부 지역 배송 약 25일 |

## 실행 방법

### 대시보드
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
터미널에 나오는 `http://localhost:8501` 을 브라우저로 엽니다(브라우저가 저절로 열리지 않는 설정입니다).

### 분석 노트북
1. **Python 3.11 이상**과 **VS Code**(확장: Python, Jupyter)를 설치합니다. 자세한 순서는 기초 학습 교안 1장에 있습니다.
2. 저장소를 받습니다 (`git clone` 또는 Code → Download ZIP). 원본 데이터는 `data/` 에 압축본(`.csv.gz`)으로 이미 들어 있어 따로 내려받을 필요가 없습니다.
   (노트북은 `PATH = "../data/"` 에서 `.csv.gz` 를 그대로 읽습니다. 엑셀로 보고 싶으면 반디집 · 7-Zip 으로 압축을 푸세요. 압축을 푼 `.csv` 는 `.gitignore` 의 `data/*.csv` 규칙으로 저장소에 올라가지 않습니다.)
3. `python -m pip install pandas plotly jupyter streamlit` 후 `notebooks/` 의 노트북을 01 → 02 → 03 순서로 실행합니다.
   (03 노트북은 `notebooks/olist_dashboard/` 에 대시보드 파일을 만듭니다. 저장소 최상위의 `app.py` · `data/` 가 그 결과물입니다.)

- **Google Colab** 에서 01 · 02 노트북 파일만 열어도 됩니다. `data/` 폴더가 없으면 노트북이 이 저장소에서 데이터를 직접 읽어 옵니다(인터넷 필요).
- 노트북 출력은 Python 3.12 · pandas 3.1 · plotly 7.1 에서 처음부터 끝까지 실행한 결과입니다. pandas 2.2 이상이면 실행됩니다.
- 원본 데이터를 직접 받고 싶다면 Kaggle 의 [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) 에서 내려받아(무료 가입 필요) CSV 9개를 `data/` 에 넣으면 됩니다. 이 경우 노트북의 파일 이름에서 `.gz` 를 지우세요.

### 학습 교안 다시 만들기 (강사용)
```bash
pip install pandas plotly kaleido matplotlib reportlab
python tools/build_guide.py            # 기초 교안   ← guide/*.md
python tools/build_guide.py deploy     # 분석 · 배포 교안 ← guide_deploy/*.md (그림: docs/images/deploy/)
```
기초 교안은 `guide/*.md` 원고의 파이썬 코드를 위에서부터 실제로 실행해 그 결과와 그래프를 넣은 PDF 를 `docs/` 에 만듭니다.
분석 · 배포 교안의 코드는 설명용이라 실행하지 않고(`python norun`), 그래프와 화면 사진은 `docs/images/deploy/` 의 그림을 씁니다.
글꼴은 맑은 고딕(Windows 기본)과 [D2Coding](https://github.com/naver/d2codingfont)(`tools/fonts/` 에 넣거나 `D2CODING_DIR` 환경변수로 지정)을 쓰고, 그래프를 그림으로 바꾸는 kaleido 는 Chrome 이 필요합니다.

## 데이터 출처 · 라이선스

Olist, *Brazilian E-Commerce Public Dataset by Olist* (Kaggle), **CC BY-NC-SA 4.0** (비영리 · 출처 표시 · 동일 조건 공유).
`data/` 의 `olist_….csv.gz` · `product_category_name_translation.csv.gz` 는 원본 CSV 를 내용 변경 없이 압축만 한 것이고, `orders.csv.gz` · `items.csv.gz` 는 대시보드에 필요한 열만 가공 · 압축한 것입니다. 교육용 프로젝트입니다.
