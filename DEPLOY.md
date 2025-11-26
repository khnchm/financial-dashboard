# 🚀 배포 가이드

## 배포 플랫폼 추천

| 플랫폼 | 무료 플랜 | 난이도 | 특징 |
|--------|----------|--------|------|
| **Render** | ✅ 있음 | ⭐ 쉬움 | 추천! GitHub 연동 자동 배포 |
| Railway | ✅ $5/월 크레딧 | ⭐ 쉬움 | 빠른 배포 |
| PythonAnywhere | ✅ 있음 | ⭐⭐ 보통 | Python 특화 |
| Heroku | ❌ 유료 | ⭐⭐ 보통 | 안정적 |

---

## 🌟 Render 배포 (추천)

### 1단계: GitHub 저장소 생성

```bash
# Git 초기화
git init

# 파일 추가
git add .

# 커밋
git commit -m "Initial commit: Financial Dashboard"

# GitHub에서 새 저장소 생성 후
git remote add origin https://github.com/your-username/financial-dashboard.git
git branch -M main
git push -u origin main
```

### 2단계: Render 계정 생성

1. https://render.com 접속
2. **GitHub으로 가입** (추천)
3. 이메일 인증

### 3단계: 새 웹 서비스 생성

1. Dashboard에서 **New +** → **Web Service** 클릭
2. **Connect a repository** → GitHub 저장소 선택
3. 설정:
   - **Name**: `financial-dashboard`
   - **Region**: `Singapore` (한국에서 빠름)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`

### 4단계: 환경 변수 설정

**Environment** 탭에서 추가:

| Key | Value |
|-----|-------|
| `OPEN_DART_API_KEY` | 실제 DART API 키 |
| `OPENAI_API_KEY` | 실제 OpenAI API 키 |
| `FLASK_DEBUG` | `False` |

### 5단계: 배포

1. **Create Web Service** 클릭
2. 자동 빌드 시작 (약 3-5분 소요)
3. 배포 완료 후 URL 제공: `https://financial-dashboard.onrender.com`

---

## 🚂 Railway 배포

### 1단계: Railway 계정

1. https://railway.app 접속
2. GitHub으로 로그인

### 2단계: 프로젝트 생성

1. **New Project** → **Deploy from GitHub repo**
2. 저장소 선택
3. 자동 감지 후 배포 시작

### 3단계: 환경 변수

**Variables** 탭에서:
```
OPEN_DART_API_KEY=your_key
OPENAI_API_KEY=your_key
FLASK_DEBUG=False
```

### 4단계: 도메인 설정

**Settings** → **Generate Domain** 클릭

---

## 📦 배포 전 체크리스트

### 필수 파일 확인

```
✅ app.py          - Flask 앱
✅ requirements.txt - 의존성 목록
✅ Procfile        - 시작 명령어
✅ runtime.txt     - Python 버전
✅ render.yaml     - Render 설정 (선택)
```

### 데이터베이스

배포 환경에서 `companies.db` 생성:

```bash
# 빌드 시 자동 실행되도록 설정
python scripts/create_database.py
```

**Render Build Command:**
```
pip install -r requirements.txt && python scripts/download_corp_code.py && python scripts/create_database.py
```

### 환경 변수

| 변수명 | 설명 | 필수 |
|--------|------|------|
| `OPEN_DART_API_KEY` | DART API 키 | ✅ |
| `OPENAI_API_KEY` | OpenAI API 키 | ✅ |
| `FLASK_DEBUG` | 디버그 모드 | ❌ (기본: False) |
| `PORT` | 포트 번호 | ❌ (자동 설정) |

---

## 🔧 문제 해결

### 빌드 실패

```bash
# 로컬에서 테스트
pip install -r requirements.txt
gunicorn app:app
```

### 데이터베이스 오류

```bash
# data 폴더 확인
ls data/

# 데이터베이스 재생성
python scripts/download_corp_code.py
python scripts/create_database.py
```

### API 키 오류

1. 환경 변수 확인
2. API 키 유효성 검증
3. 로그 확인: Render Dashboard → Logs

---

## 🌐 커스텀 도메인 (선택)

### Render에서 설정

1. **Settings** → **Custom Domains**
2. 도메인 추가: `yourdomain.com`
3. DNS 설정:
   - Type: `CNAME`
   - Name: `@` 또는 `www`
   - Value: `financial-dashboard.onrender.com`

---

## 💰 비용

### Render 무료 플랜
- 750시간/월 무료
- 15분 비활성화 시 슬립 모드
- 첫 요청 시 약 30초 대기

### Render Starter ($7/월)
- 항상 활성화
- 더 빠른 응답

### Railway
- $5/월 무료 크레딧
- 사용한 만큼만 과금

---

## 📱 배포 후 확인

1. 웹사이트 접속 테스트
2. 회사 검색 기능 확인
3. 재무제표 조회 확인
4. AI 분석 기능 확인

모든 기능이 정상 작동하면 배포 완료! 🎉

