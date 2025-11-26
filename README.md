# FS Project - 재무제표 시각화 웹 애플리케이션

Open DART API를 사용한 금융감독원 전자공시 데이터 수집 및 시각화 프로젝트

## 📊 주요 기능

### 1. 회사 검색
- **빠른 검색**: SQLite 데이터베이스를 활용한 실시간 회사 검색
- **다양한 검색**: 회사명, 종목코드로 검색 가능
- **상장 기업**: 3,913개 상장 기업 정보 제공

### 2. 재무제표 조회
- **사업연도**: 2015년부터 현재까지
- **보고서 종류**: 사업보고서, 반기보고서, 1분기/3분기보고서
- **재무제표 유형**: 연결재무제표, 재무제표

### 3. 시각화
- **재무상태표**: 자산, 부채, 자본 구조 분석
- **손익계산서**: 매출, 영업이익, 당기순이익 추이
- **차트 분석**: 
  - 자산 구성 (도넛 차트)
  - 부채 및 자본 비율 (도넛 차트)
  - 연도별 매출액 및 영업이익 (막대 차트)
  - 당기순이익 추이 (선 차트)

## 프로젝트 구조

```
fs-project/
├── 📁 data/                    # 데이터 파일
│   ├── corpCode.json          # 전체 회사 정보 (JSON)
│   ├── corpCodeListed.json    # 상장사 정보 (JSON)
│   ├── corpCode.xml           # 전체 회사 정보 (XML)
│   ├── corpCode.zip           # 원본 ZIP
│   └── companies.db           # SQLite 데이터베이스
│
├── 📁 scripts/                # 실행 스크립트
│   ├── download_corp_code.py  # 회사 코드 다운로드
│   ├── create_database.py     # 데이터베이스 생성
│   └── search_company.py      # CLI 회사 검색
│
├── 📁 templates/              # Flask 템플릿
│   └── index.html             # 메인 페이지
│
├── 📁 static/                 # 정적 파일
│   ├── style.css              # 스타일시트
│   └── script.js              # JavaScript
│
├── 📁 examples/               # 예제 코드
│   ├── use_json.py            # Python JSON 예제
│   └── use_json.js            # Node.js JSON 예제
│
├── app.py                     # Flask 웹 서버
├── .env                       # API 키 설정
├── requirements.txt           # Python 의존성
└── README.md                  # 프로젝트 문서
```

## 🚀 시작하기

### 1. 환경 설정

#### API 키 발급
1. [Open DART](https://opendart.fss.or.kr/) 접속
2. 회원가입 후 로그인
3. API 인증키 발급 신청

#### .env 파일 설정
```bash
OPEN_DART_API_KEY=발급받은_API_키_입력
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 회사 데이터 다운로드

```bash
# 회사 코드 다운로드 (XML → JSON 변환)
python scripts/download_corp_code.py

# 데이터베이스 생성
python scripts/create_database.py
```

### 4. 웹 애플리케이션 실행

```bash
python app.py
```

브라우저에서 http://localhost:5000 접속

## 📖 사용 방법

### 웹 애플리케이션

1. **회사 검색**
   - 검색창에 회사명 또는 종목코드 입력
   - 검색 결과에서 원하는 회사 선택

2. **조회 조건 설정**
   - 사업연도 선택 (2015년 ~ 현재)
   - 보고서 종류 선택
   - 재무제표 유형 선택 (연결/개별)

3. **재무제표 조회**
   - "재무제표 불러오기" 버튼 클릭
   - 재무상태표, 손익계산서 확인
   - 차트로 시각화된 분석 결과 확인

### CLI 도구

#### 회사 검색 (영문)
```bash
python scripts/search_company.py samsung
```

#### 고유번호로 조회
```bash
python scripts/search_company.py 00126380
```

## 🔌 API 엔드포인트

### 회사 검색
```
GET /api/search/company?keyword={검색어}
```

### 회사 정보 조회
```
GET /api/company/{corp_code}
```

### 재무제표 조회
```
GET /api/financial/{corp_code}?bsns_year={년도}&reprt_code={보고서코드}
```

**보고서 코드:**
- `11011`: 사업보고서
- `11012`: 반기보고서
- `11013`: 1분기보고서
- `11014`: 3분기보고서

## 📊 데이터 구조

### JSON 형식 (corpCode.json)
```json
{
  "total_count": 114633,
  "companies": [
    {
      "corp_code": "00126380",
      "corp_name": "삼성전자",
      "corp_eng_name": "SAMSUNG ELECTRONICS CO,.LTD",
      "stock_code": "005930",
      "modify_date": "20250326"
    }
  ]
}
```

### 재무제표 API 응답
```json
{
  "success": true,
  "data": {
    "consolidated": {
      "balance_sheet": [...],
      "income_statement": [...]
    },
    "separate": {
      "balance_sheet": [...],
      "income_statement": [...]
    }
  }
}
```

## 🛠️ 기술 스택

### 백엔드
- **Python 3.x**
- **Flask**: 웹 프레임워크
- **SQLite**: 데이터베이스
- **Requests**: HTTP 클라이언트

### 프론트엔드
- **HTML5/CSS3**
- **JavaScript (ES6+)**
- **Chart.js**: 차트 라이브러리

### API
- **Open DART API**: 금융감독원 전자공시 시스템

## 📝 주요 파일 설명

### `app.py`
Flask 웹 서버 메인 파일
- 회사 검색 API
- 재무제표 조회 API
- Open DART API 연동

### `scripts/create_database.py`
SQLite 데이터베이스 생성
- JSON → SQLite 변환
- 인덱스 및 FTS5 검색 테이블 생성

### `templates/index.html`
메인 웹 페이지
- 반응형 디자인
- 탭 기반 인터페이스

### `static/script.js`
프론트엔드 로직
- 회사 검색
- 재무제표 데이터 로드
- Chart.js 시각화

## 📈 예제 화면

### 1. 회사 검색
- 실시간 검색 결과 표시
- 회사명, 종목코드 확인

### 2. 재무상태표
- 자산, 부채, 자본 상세 내역
- 3개년 비교 (당기, 전기, 전전기)

### 3. 손익계산서
- 매출액, 영업이익, 당기순이익
- 연도별 추이 분석

### 4. 차트 분석
- 도넛 차트: 자산/부채 구성
- 막대 차트: 매출 및 이익 비교
- 선 차트: 순이익 추이

## 🔍 문제 해결

### API 키 오류
```
[ERROR] API 키가 설정되지 않았습니다.
```
→ `.env` 파일에 `OPEN_DART_API_KEY` 설정 확인

### 데이터베이스 오류
```
[ERROR] 데이터베이스가 없습니다.
```
→ `python scripts/create_database.py` 실행

### 데이터 없음
```
조회된 데이터가 없습니다. (status: 013)
```
→ 해당 연도/보고서 데이터가 없거나 아직 공시되지 않음

## 📚 참고 자료

- [Open DART API 문서](https://opendart.fss.or.kr/guide/main.do)
- [Flask 공식 문서](https://flask.palletsprojects.com/)
- [Chart.js 문서](https://www.chartjs.org/)

## ⚠️ 주의사항

1. **API 사용 제한**: 일일 20,000건 요청 제한
2. **데이터 갱신**: 정기적으로 회사 코드 데이터 업데이트 필요
3. **보고서 공시 시기**: 사업보고서는 사업연도 종료 후 90일 이내 공시

## 📄 라이선스

이 프로젝트는 교육 및 개인 사용 목적으로 제작되었습니다.
데이터 출처: 금융감독원 전자공시시스템 (DART)

---

**Made with ❤️ using Open DART API**
