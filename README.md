# AI Data Insight Agent

CSV/Excel 데이터를 업로드하면 자동으로 스키마를 분석하고, 탐색적 데이터 분석(EDA)과 시각화를 생성해주는 데이터 분석 웹앱입니다. 전체 기획은 [`doc/SPEC AI Data Insight Agent by Jun.md`](doc/SPEC%20AI%20Data%20Insight%20Agent%20by%20Jun.md)에 정리되어 있으며, 이 저장소는 그중 **Phase 1 MVP(자동 EDA + 시각화)** 범위를 구현합니다.

## 현재까지 구현된 기능

- **파일 업로드 자동 분석**: CSV/TSV/XLSX 업로드 시 인코딩·구분자·헤더 유무를 자동 감지해 파싱
- **스키마 자동 분류**: 수치형/범주형/이진(binary)/ID성/고카디널리티 컬럼을 자동 판별 (특정 데이터셋에 하드코딩되지 않은 범용 로직)
- **자동 EDA**: 결측치, IQR 기반 이상치, 분포 통계, Pearson/Spearman 상관관계, 범주형 빈도, RandomForest 기반 Feature Importance
- **자동 시각화**: 데이터 특성에 따라 Histogram / Box Plot / Correlation Heatmap / Missing Value Matrix / Category Bar Chart / Scatter Plot / Pair Plot 중 4~6개를 선별 생성 (Plotly)
- **예제 데이터 선택**: Mercedes-Benz Greener Manufacturing(제조 데이터), Naval Propulsion Plant Gas Turbine(헤더 없는 센서 데이터) 샘플을 클릭 한 번으로 로드해 기본 분석 실행
- **웹 UI**: 테이블(검색/페이지네이션/컬럼 선택) · 요약(Dataset Summary + EDA 하이라이트 + target 선택) · 차트(Plotly 시각화) · 질문하기(추후 LLM 연동 예정, 현재는 자리만 마련) 탭 구성, 다크모드 지원

## 기술 스택

| 영역 | 기술 |
| --- | --- |
| Backend | FastAPI, Pandas, NumPy, Scikit-learn |
| 시각화 | Plotly (백엔드에서 Figure JSON 생성 → 프론트에서 Plotly.js로 렌더링) |
| Frontend | React 19, Vite, TypeScript, Tailwind CSS v4 |
| 테스트 | Pytest (백엔드 62개 케이스) |

## 디렉터리 구조

```
backend/           FastAPI 기반 EDA 엔진 + REST API
  app/
    api/           라우터 (datasets, sample-datasets)
    services/      data_loader / schema_analyzer / eda_engine / visualization_engine / data_browser / sample_datasets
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
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 프론트엔드

```bash
cd frontend
npm install
npm run dev
```

Vite dev 서버가 `/api` 요청을 `http://localhost:8000`으로 프록시하도록 설정되어 있습니다 (`vite.config.ts`).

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
| GET | `/api/v1/sample-datasets` | 예제 데이터셋 목록 |
| POST | `/api/v1/sample-datasets/{id}/load` | 예제 데이터셋 로드 + 기본 분석 즉시 반환 |

## 다음 단계 (미구현)

스펙 대비 다음 항목은 아직 구현되지 않았습니다.

- LLM 기반 자연어 인사이트 해석 및 "질문하기" 챗봇
- Markdown / PDF 보고서 자동 생성
- SHAP 기반 Explainable AI, AutoML(XGBoost/LightGBM/CatBoost 학습·비교)
- 다국어 UI (현재 국기 버튼은 UI만 존재하는 placeholder)
