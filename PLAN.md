# 칼바람 나락 아이템 추천 웹앱 — 프로젝트 계획서

## 1. 프로젝트 개요

| 항목 | 내용 |
|------|------|
| **목표** | 리그오브레전드 칼바람 나락(ARAM) 모드에 최적화된 챔피언별 아이템 빌드를 추천하는 웹앱 |
| **기술 스택** | Python + Streamlit |
| **대상 기기** | PC + 모바일 (반응형) |
| **배포** | **Streamlit Community Cloud** (share.streamlit.io) |
| **데이터 소스** | Riot Data Dragon (정적 에셋) + 웹 크롤링/API 기반 ARAM 통계 |

---

## 2. 핵심 기능

### 2-1. 챔피언 선택
- 챔피언 아이콘 그리드 or 검색창(자동완성)으로 챔피언 선택
- 역할군(탱커/파이터/마법사/원딜/암살자/서포터) 필터

### 2-2. ARAM 추천 빌드 표시
- **코어 아이템** (필수 1~3개)
- **선택 아이템** (상황별 추천 2~3개)
- **신발** (추천 1~2개)
- **시작 아이템** 추천
- 각 아이템에 아이콘 + 이름 + 간단 설명(왜 칼바람에서 좋은지)

### 2-3. 룬 추천 (선택적 확장)
- 메인 룬 + 보조 룬 추천
- 칼바람 특화 룬 세팅(눈덩이 소환사 주문 등)

### 2-4. 챔피언 ARAM 통계
- 승률 / 픽률 표시
- ARAM 티어 (S/A/B/C/D)
- 칼바람 버프/너프 계수 표시 (받는 피해 %, 주는 피해 % 등)

---

## 3. 데이터 전략

### 3-1. 정적 데이터 (Riot Data Dragon)
```
https://ddragon.leagueoflegends.com/cdn/{version}/data/ko_KR/champion.json
https://ddragon.leagueoflegends.com/cdn/{version}/data/ko_KR/item.json
https://ddragon.leagueoflegends.com/cdn/{version}/img/champion/{name}.png
https://ddragon.leagueoflegends.com/cdn/{version}/img/item/{id}.png
```
- 챔피언 목록, 아이콘, 아이템 목록, 아이콘 등 기본 에셋
- 패치마다 버전 자동 감지하여 갱신
- ⭐ **Streamlit Cloud 캐싱**: `@st.cache_data(ttl=3600)`로 API 응답을 1시간 캐싱하여 재기동·리런 시 Riot CDN 재요청 최소화

### 3-2. ARAM 통계 데이터 (택 1)

| 방법 | 장점 | 단점 |
|------|------|------|
| **A. 크롤링 (op.gg / u.gg ARAM 페이지)** | 실시간 데이터, 신뢰성 높음 | 사이트 구조 변경 시 깨짐, TOS 문제 |
| **B. 커뮤니티 API (murderbridge.com 등)** | ARAM 특화 데이터 | API 안정성 불확실 |
| **C. 수동 큐레이션 (JSON/CSV)** | 완전 통제 가능, 빠른 MVP | 패치마다 수동 업데이트 필요 |
| **D. Riot API 직접 활용** | 공식 데이터 | 매치 데이터 수집 후 직접 분석 필요, 복잡 |

> **MVP 추천**: `C안(수동 큐레이션)`으로 빠르게 시작 → 이후 `A안 또는 B안`으로 자동화

### 3-3. 데이터 구조 예시 (JSON)
```json
{
  "Aatrox": {
    "tier": "B",
    "win_rate": 49.5,
    "core_items": ["eclipse", "black_cleaver", "deaths_dance"],
    "situational_items": ["spirit_visage", "steraks_gage", "guardian_angel"],
    "boots": ["plated_steelcaps", "mercury_treads"],
    "starter": "guardian_hammer",
    "runes": {
      "primary": "정복자",
      "secondary": "영감"
    },
    "tips": "칼바람에서 체력 회복 -20% 너프가 있으므로 방어 아이템 비중을 높이세요."
  }
}
```

---

## 4. UI/UX 설계

### 4-1. 페이지 구성

```
[메인 페이지]
  ├─ 상단: 타이틀 + 현재 패치 버전
  ├─ 중단: 챔피언 검색/필터 → 챔피언 그리드
  └─ 하단: 선택된 챔피언 빌드 카드
      ├─ 챔피언 정보 (아이콘, 이름, 티어, 승률)
      ├─ 추천 아이템 (아이콘 나열)
      ├─ 룬 추천
      └─ 칼바람 팁
```

### 4-2. 모바일 대응
- Streamlit 기본은 반응형이지만, 추가 CSS로 최적화
- `st.columns()` 비율을 모바일에서 1열로 변경
- 아이템 아이콘 크기 조절 (터치 타겟 48px 이상)
- 사이드바 대신 메인 영역에 검색/필터 배치

### 4-3. 디자인 방향
- 다크 테마 기본 (게이머 친화적)
- 롤 스타일 골드/블루 포인트 컬러
- 아이템/챔피언 아이콘은 Riot CDN에서 직접 로드

---

## 5. 기술 구조

```
📁 aram-item-recommender/          ← GitHub 레포 루트
├── streamlit_app.py               # Streamlit 메인 앱 (엔트리포인트)
├── requirements.txt               # ⭐ 반드시 루트에 위치 (Streamlit Cloud 자동 인식)
├── .streamlit/
│   ├── config.toml                # ⭐ 테마·레이아웃 설정 (Streamlit Cloud 적용)
│   └── secrets.toml               # 🔒 로컬 전용 (API 키 등, .gitignore 필수)
├── data/
│   ├── builds.json                # 챔피언별 ARAM 빌드 데이터
│   └── aram_buffs.json            # 칼바람 버프/너프 계수
├── utils/
│   ├── data_loader.py             # Data Dragon API 연동 + 캐싱
│   ├── build_engine.py            # 빌드 추천 로직
│   └── ui_components.py           # 재사용 UI 컴포넌트
├── styles/
│   └── custom.css                 # 커스텀 CSS (모바일 대응 등)
├── .gitignore                     # secrets.toml, __pycache__ 등 제외
└── README.md
```

### 5-1. Streamlit Cloud 전용 설정

#### `.streamlit/config.toml` (테마 설정 — Git에 포함)
```toml
[theme]
primaryColor = "#C89B3C"          # 롤 골드 컬러
backgroundColor = "#010A13"       # 롤 다크 배경
secondaryBackgroundColor = "#1E2328"
textColor = "#CDBEA7"
font = "sans serif"

[server]
maxUploadSize = 5
```

#### `.streamlit/secrets.toml` (로컬 전용 — Git에 미포함)
```toml
# Riot API 키 등 민감 정보 (필요 시)
RIOT_API_KEY = "RGAPI-xxxxxxxx"
```
> Streamlit Cloud에서는 앱 설정 > Secrets 메뉴에서 동일한 값을 입력하면
> `st.secrets["RIOT_API_KEY"]`로 접근 가능

#### `.gitignore`
```
.streamlit/secrets.toml
__pycache__/
*.pyc
.env
```

---

## 6. 개발 로드맵

### Phase 1 — MVP + 첫 배포 (1~2일)
- [ ] GitHub 레포 생성 + 프로젝트 세팅
- [ ] `requirements.txt` 작성 (루트, 버전 고정)
- [ ] `.streamlit/config.toml` 다크 테마 설정
- [ ] Data Dragon에서 챔피언/아이템 목록 로드 (`@st.cache_data` 적용)
- [ ] 수동 큐레이션 데이터 20~30챔프 작성
- [ ] 챔피언 검색 + 빌드 표시 기본 UI
- [ ] 모바일 반응형 CSS 적용
- [ ] **Streamlit Community Cloud 첫 배포** (동작 확인)

### Phase 2 — 완성도 (3~5일)
- [ ] 전체 챔피언 데이터 완성
- [ ] 역할군 필터 추가
- [ ] ARAM 티어/승률 표시
- [ ] 칼바람 버프/너프 계수 표시
- [ ] 룬 추천 추가
- [ ] UI 폴리싱 (아이콘, 색상, 애니메이션)
- [ ] Streamlit Cloud에서 최종 테스트 (모바일 브라우저 포함)

### Phase 3 — 자동화 (선택)
- [ ] 크롤링 또는 API 연동으로 데이터 자동 수집
- [ ] Riot API 키를 Streamlit Cloud Secrets에 등록
- [ ] 패치 노트 자동 감지

---

## 7. Streamlit Community Cloud 배포 가이드

### 7-1. 배포 조건 체크리스트

| 조건 | 설명 |
|------|------|
| GitHub 레포 | public 또는 private (private도 가능) |
| `requirements.txt` | **반드시 레포 루트**에 위치, 패키지 버전 명시 |
| 엔트리포인트 | 기본값 `streamlit_app.py` (루트), 변경 시 배포 설정에서 지정 |
| Python 버전 | 3.8~3.12 지원, 레포 루트에 `.python-version` 파일로 고정 가능 |
| 시스템 패키지 | 필요 시 `packages.txt`를 루트에 추가 (apt 패키지 이름 나열) |

### 7-2. 배포 절차

```
1. GitHub에 레포 push
2. share.streamlit.io 접속 → GitHub 계정 연결
3. "New app" → 레포/브랜치/엔트리파일 선택
4. (필요 시) Advanced settings → Secrets에 API 키 입력
5. Deploy 클릭 → 수 분 내 배포 완료
6. URL: https://<app-name>.streamlit.app
```

### 7-3. Streamlit Cloud 제약사항 & 대응

| 제약 | 영향 | 대응 |
|------|------|------|
| **RAM 1GB** | 대용량 데이터 로드 시 크래시 | JSON 빌드 데이터는 수 MB 이내로 가벼움, 문제없음 |
| **디스크 쓰기 비영속** | 앱 재시작 시 로컬 파일 소실 | 데이터는 Git 레포 내 JSON으로 관리, 런타임 쓰기 금지 |
| **앱 슬립** | 며칠 미접속 시 앱 슬립 → 재접속 시 콜드 스타트 | `@st.cache_data`로 캐싱하면 콜드 스타트 후 빠르게 복구 |
| **시크릿 관리** | `.streamlit/secrets.toml`은 로컬용 | Cloud 대시보드 Secrets 메뉴에서 별도 등록 |
| **외부 API 호출** | 네트워크 요청 가능하지만 속도 고려 | Riot Data Dragon 응답을 `ttl` 캐싱으로 최소화 |
| **동시 접속** | 무료 플랜은 동시 접속 제한 있음 | 개인 프로젝트 규모면 충분 |

### 7-4. `requirements.txt` 예시
```txt
streamlit>=1.30.0
requests>=2.31.0
```
> 패키지를 최소한으로 유지해야 빌드 시간이 짧고 Cloud 리소스를 아낄 수 있음.
> `pandas`, `numpy` 등은 실제로 필요할 때만 추가.

### 7-5. 캐싱 전략 (Streamlit Cloud 핵심)

```python
@st.cache_data(ttl=3600)
def load_champion_data():
    """Riot Data Dragon에서 챔피언 목록 로드 — 1시간 캐싱"""
    version = requests.get("https://ddragon.leagueoflegends.com/api/versions.json").json()[0]
    url = f"https://ddragon.leagueoflegends.com/cdn/{version}/data/ko_KR/champion.json"
    return requests.get(url).json()

@st.cache_data
def load_build_data():
    """로컬 JSON 빌드 데이터 — 앱 재시작 전까지 영구 캐싱"""
    with open("data/builds.json", "r", encoding="utf-8") as f:
        return json.load(f)
```
- 외부 API 호출: `ttl` 설정으로 주기적 갱신
- 로컬 JSON 파일: `ttl` 없이 영구 캐싱 (Git push로 데이터 업데이트 → Cloud가 자동 재배포)

---

## 8. 주의사항

- **Riot 저작권**: 챔피언/아이템 이미지는 Riot의 Legal 정책에 따라 사용 (비상업적 용도, 출처 표기)
- **데이터 정확성**: 수동 큐레이션 시 패치마다 업데이트 필요
- **ARAM 밸런스 패치**: 칼바람 전용 버프/너프가 자주 바뀌므로 반영 필요
- **Streamlit 한계**: SPA 방식이라 복잡한 인터랙션은 제한적, 하지만 이 프로젝트에는 충분
- **Streamlit Cloud 데이터 업데이트**: builds.json 수정 → Git push만 하면 Cloud가 자동 재배포하므로 별도 서버 관리 불필요
- **secrets.toml 실수 방지**: `.gitignore`에 반드시 포함, GitHub에 API 키 노출 주의
