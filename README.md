# AI Data Insight Agent

CSV/Excel 데이터를 업로드하면 자동으로 스키마를 분석하고, 탐색적 데이터 분석(EDA)과 시각화를 생성해주는 데이터 분석 웹앱입니다. 전체 기획은 [`doc/SPEC AI Data Insight Agent by Jun.md`](doc/SPEC%20AI%20Data%20Insight%20Agent%20by%20Jun.md) · OpenAI 확장 스펙은 [`doc/SPEC AI Data Insight Agent v2.md`](doc/SPEC%20AI%20Data%20Insight%20Agent%20v2.md)에 정리되어 있으며, 이 저장소는 **자동 EDA + 시각화**와 **OpenAI Phase 1(AI 인사이트·질문하기)** 범위를 구현합니다.

## 현재까지 구현된 기능

- **파일 업로드 자동 분석**: CSV/TSV/XLSX 업로드 시 인코딩·구분자·헤더 유무를 자동 감지해 파싱
- **스키마 자동 분류**: 수치형/범주형/이진(binary)/ID성/고카디널리티 컬럼을 자동 판별 (특정 데이터셋에 하드코딩되지 않은 범용 로직)
- **자동 EDA**: 결측치, IQR 기반 이상치, 분포 통계, Pearson/Spearman 상관관계, 범주형 빈도, RandomForest 기반 Feature Importance
- **자동 시각화**: 데이터 특성에 따라 Histogram / Box Plot / Correlation Heatmap / Missing Value Matrix / Category Bar Chart / Scatter Plot / Pair Plot 중 4~6개를 선별 생성 (Plotly)
- **AI Executive Summary**: EDA 컨텍스트 기반 OpenAI 요약 (개요·품질·특징·추천 모델·난이도)
- **AI Feature / Chart Interpretation**: Feature Importance·차트 메타 자연어 해석
- **AI 질문하기**: 데이터셋 컨텍스트를 반영한 자연어 Q&A 채팅
- **예제 데이터 선택**: Mercedes-Benz Greener Manufacturing(제조 데이터), Naval Propulsion Plant Gas Turbine(헤더 없는 센서 데이터) 샘플을 클릭 한 번으로 로드해 기본 분석 실행
- **웹 UI**: 테이블 · 요약 · 차트 · 질문하기 탭, 다크모드 지원

## 기술 스택

| 영역 | 기술 |
| --- | --- |
| Backend | FastAPI, Pandas, NumPy, Scikit-learn, OpenAI |
| 시각화 | Plotly (백엔드에서 Figure JSON 생성 → 프론트에서 Plotly.js로 렌더링) |
| Frontend | React 19, Vite, TypeScript, Tailwind CSS v4 |
| 테스트 | Pytest (백엔드) |

## 디렉터리 구조

```
backend/           FastAPI 기반 EDA 엔진 + REST API + OpenAI agents
  app/
    api/           라우터 (datasets, sample-datasets, ai)
    services/      data_loader / schema_analyzer / eda_engine / visualization_engine / ai/
  tests/           pytest 테스트 스위트
frontend/          React + Vite 웹 UI
  src/
    api/           백엔드 API 클라이언트 + 타입 정의
    components/    Header, Tabs, TableTab, SummaryTab, ChartsTab, AskTab 등
    hooks/         useDataset(데이터셋 상태 관리), useDarkMode
data/              예제 데이터셋 (Mercedes Benz, Naval Propulsion Plant)
doc/               기술 명세서 및 참고 노트북
```

## 실행 방법

### 백엔드

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # OPENAI_API_KEY 값을 본인 키로 설정
uvicorn app.main:app --reload --port 8000
```

`OPENAI_API_KEY`가 없으면 EDA/시각화는 동작하지만 AI 엔드포인트는 `503`을 반환합니다.

### 프론트엔드

```bash
cd frontend
npm install
npm run dev
```

Vite dev 서버가 `/api` 요청을 `http://localhost:8000`으로 프록시하도록 설정되어 있습니다 (`vite.config.ts`). 브라우저에서는 `http://localhost:5173`으로 접속합니다.

### 테스트

```bash
cd backend && source .venv/bin/activate && pytest -v
```

## 주요 API 엔드포인트

| Method | Path | 설명 |
| --- | --- | --- |
| POST | `/api/v1/datasets` | 파일 업로드 → 스키마 분석 결과 반환 |
| GET | `/api/v1/datasets/{id}/summary` | Dataset Summary (행/열/메모리/결측치/중복 등) |
| GET | `/api/v1/datasets/{id}/eda?target=` | 결측치/이상치/분포/상관관계/카테고리/Feature Importance |
| GET | `/api/v1/datasets/{id}/visualizations?target=` | 자동 생성 시각화 (4~6개) |
| GET | `/api/v1/datasets/{id}/rows?page=&page_size=&search=` | 테이블 뷰용 페이지네이션/검색 |
| POST | `/api/v1/datasets/{id}/ai/summary?target=` | AI Executive Summary |
| POST | `/api/v1/datasets/{id}/ai/features?target=` | AI Feature Interpretation (`target` 필수) |
| POST | `/api/v1/datasets/{id}/ai/charts` | AI Chart Interpretation (body: chart_type, columns, title?) |
| POST | `/api/v1/datasets/{id}/ai/ask` | AI Data Q&A (body: question, target?, history?) |
| GET | `/api/v1/sample-datasets` | 예제 데이터셋 목록 |
| POST | `/api/v1/sample-datasets/{id}/load` | 예제 데이터셋 로드 + 기본 분석 즉시 반환 |

## 다음 단계 (미구현)

스펙 v2 Phase 2+ 대비 다음 항목은 아직 구현되지 않았습니다.

- AutoML 결과 해석, 모델 추천·비교, AI 전처리 전략, Insight Report
- What-if 시뮬레이션, SHAP 기반 예측 설명, 데이터 과학자 리뷰 모드
- Markdown / PDF 보고서 자동 생성
- 다국어 UI (현재 국기 버튼은 UI만 존재하는 placeholder)
