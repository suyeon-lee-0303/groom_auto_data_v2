# AI Data Insight Agent

### AI 기반 자동 데이터 분석 및 보고서 생성 웹앱

Version 1.0

---

# 1. 프로젝트 개요

## 프로젝트명

**AI Data Insight Agent**

---

## 목표

사용자가 CSV 또는 Excel 데이터를 업로드하면 AI가 데이터 구조를 자동으로 분석하고, 탐색적 데이터 분석(EDA), 다양한 시각화, 머신러닝 관점의 특징 분석, 데이터 품질 진단, 비즈니스 인사이트 및 Markdown/PDF 보고서를 자동 생성하는 웹 기반 데이터 분석 플랫폼을 구축한다.

본 프로젝트는 Python 기반 데이터 분석 도구의 강력함과 LLM의 자연어 해석 능력을 결합하여 데이터 분석 입문자와 실무자 모두가 활용할 수 있는 AI Data Analyst를 목표로 한다.

---

# 2. 핵심 제안 가치(Value Proposition)

* 데이터 업로드 후 클릭 한 번으로 분석 완료
* AI가 데이터 특징을 자연어로 설명
* EDA 자동 수행
* 시각화 자동 생성
* 머신러닝 적용 가능성 자동 분석
* Markdown 및 PDF 보고서 자동 생성
* 발표용 이미지 및 차트 다운로드 지원

---

# 3. 대상 사용자(Persona)

* 데이터 분석 입문자
* 머신러닝 학습자
* 제조업 데이터 분석가
* 스마트팩토리 엔지니어
* 품질관리 담당자
* 연구원
* 대학 강의 및 교육 과정 수강생

---

# 4. 기술 스택

| 영역             | 기술                                     |
| -------------- | -------------------------------------- |
| Frontend       | React 19 + Vite + TypeScript           |
| UI             | Tailwind CSS + shadcn/ui               |
| Charts         | Apache ECharts 또는 Plotly.js            |
| File Upload    | React Dropzone                         |
| Backend        | FastAPI 또는 Vercel Serverless Functions |
| Python 분석      | Pandas, Polars, NumPy                  |
| 시각화            | Plotly, Matplotlib                     |
| ML             | Scikit-learn                           |
| Explainability | SHAP                                   |
| AI             | GPT-5.5 / Gemini 2.5 Pro               |
| Report         | Markdown + PDF (ReportLab)             |

---

# 5. 시스템 아키텍처

```text
사용자

↓

CSV / Excel 업로드

↓

Data Loader

↓

Schema Analyzer

↓

EDA Engine

↓

Visualization Engine

↓

Machine Learning Analyzer

↓

LLM Insight Engine

↓

Markdown Report Generator

↓

PDF Export
```

---

# 6. 주요 기능

## ① Data Upload

지원

* CSV
* XLSX
* TSV

자동 수행

* Encoding Detection
* Delimiter Detection
* Column Type Detection

---

## ② Dataset Summary

자동 생성

* 행 개수
* 열 개수
* 메모리 사용량
* 데이터 타입
* 결측치 개수
* 중복 데이터
* Cardinality
* 범주형 변수 수
* 수치형 변수 수

예시

```
Rows

4,209

Columns

378

Numeric

369

Categorical

8

Target

y
```

---

## ③ Automatic EDA

자동 분석

### Missing Value

* Missing Ratio
* Heatmap

---

### Outlier

* Boxplot
* IQR

---

### Distribution

* Histogram
* KDE

---

### Correlation

* Pearson
* Spearman

---

### Category Analysis

* Category Count
* Frequency

---

### Feature Importance

(ML 기반)

---

# 7. 자동 생성 시각화

기본적으로 데이터 특성에 따라 4~6개의 시각화를 자동 생성합니다.

| 시각화                  | 생성 조건     | 목적        |
| -------------------- | --------- | --------- |
| Histogram            | 수치형 컬럼    | 분포 확인     |
| Box Plot             | 수치형 컬럼    | 이상치 탐지    |
| Correlation Heatmap  | 수치형 ≥ 2개  | 변수 관계 분석  |
| Missing Value Matrix | 결측치 존재    | 데이터 품질 진단 |
| Category Bar Chart   | 범주형 존재    | 빈도 분석     |
| Scatter Plot         | 수치형 2개 이상 | 변수 간 관계   |
| Pair Plot (선택)       | 변수 수 적음   | 다변량 탐색    |

---

# 8. AI Data Interpretation

LLM이 자동으로 해석합니다.

예시

```
Target 변수는 오른쪽으로 약간 치우친 분포를 보입니다.

심각한 이상치는 존재하지 않습니다.

결측치는 전체의 0.2% 수준으로 매우 적습니다.

Binary Feature가 전체 Feature의 대부분을 차지합니다.

범주형 변수는 Target과 높은 관련성을 보이는 것으로 추정됩니다.
```

---

# 9. 머신러닝 관점 분석

AI가 자동으로 추천합니다.

예시

```
Prediction Type

Regression

Recommended Models

• XGBoost

• LightGBM

• CatBoost

Reason

Target이 연속형 변수이며
Binary Feature가 많고
Categorical 변수도 포함되어 있으므로
Gradient Boosting 계열이 적합합니다.
```

추가 분석

* 데이터 누수(Data Leakage) 가능성
* 고카디널리티 변수 탐지
* 불균형 데이터 여부
* Feature Scaling 필요 여부
* Encoding 전략 추천

---

# 10. AI Insight Report

LLM이 자동 생성

예시

```
① 데이터 개요

② 데이터 품질 평가

③ Feature 특징

④ 주요 변수

⑤ 머신러닝 적용 가능성

⑥ 추천 모델

⑦ 예상 성능

⑧ 추가 수집하면 좋은 데이터

⑨ 비즈니스 활용 방안
```

---

# 11. Markdown Report

자동 생성

예시

```markdown
# Data Analysis Report

## Dataset Summary

...

## Missing Values

...

## Visualization

...

## Insights

...

## Machine Learning Recommendation

...

## Conclusion
```

---

# 12. PDF Report

포함

* 표
* 차트
* AI 요약
* 추천 모델
* 데이터 품질

발표용으로 바로 활용 가능

---

# 13. 사용자 인터페이스

```
Dashboard

├── Upload
├── Dataset Summary
├── Data Preview
├── EDA
├── Visualization
├── ML Recommendation
├── AI Insight
├── Report
└── Export
```

---

# 14. 추가 기능 (Advanced)

### AI Chat

```
이 데이터의 이상치는?

↓

LLM 답변
```

---

### 자연어 질의

```
Target과 가장 관련 있는 Feature는?
```

---

### Auto Feature Engineering

추천

* One-Hot Encoding
* Label Encoding
* Target Encoding
* Missing Value Imputation
* Feature Selection

---

### Auto ML

버튼 하나

↓

```
Train

↓

Cross Validation

↓

Feature Importance

↓

Prediction

↓

Evaluation
```

---

# 15. 기업 실무 활용 사례

| 산업  | 활용 예              |
| --- | ----------------- |
| 제조  | 생산시간 예측, 설비 효율 분석 |
| 반도체 | 공정 품질 예측          |
| 자동차 | 테스트 시간 예측         |
| 금융  | 대출 승인, 신용평가       |
| 의료  | 환자 위험도 분석         |
| 물류  | 배송 시간 예측          |
| 마케팅 | 고객 세분화 및 이탈 예측    |

---

# 16. 향후 확장 로드맵

### Phase 1 (MVP)

* CSV/XLSX 업로드
* 자동 EDA
* 4~6개 시각화
* AI 인사이트
* Markdown/PDF 보고서

### Phase 2 (Advanced Analytics)

* AutoML(XGBoost, LightGBM, CatBoost)
* SHAP 기반 Explainable AI
* Optuna 하이퍼파라미터 최적화
* 모델 비교 및 성능 리포트

### Phase 3 (Agentic AI)

* 데이터와 대화하는 AI 분석 에이전트
* 반복 분석 워크플로 자동화
* MCP(Model Context Protocol) 기반 외부 데이터 연계
* 멀티 LLM Router(GPT, Gemini, Claude)로 분석 및 보고서 품질 비교
* 분석 이력과 프로젝트를 저장하는 장기 메모리 지원

## 바이브코딩 교육용 관점의 차별화

이 프로젝트는 단순한 EDA 도구가 아니라 **"AI 데이터 분석가(Data Analyst Agent)"**를 구현하는 실습 과제로 확장하는 것을 권장합니다. 학습자는 데이터 업로드부터 EDA, 시각화, 머신러닝 모델 추천, LLM 기반 해석, Markdown/PDF 보고서 생성까지 하나의 AI 에이전트 워크플로를 구현하게 되며, 이를 통해 **Pandas·Scikit-learn·LLM·React/Vite·FastAPI를 통합한 현대적인 AI Native 데이터 분석 애플리케이션**을 경험할 수 있습니다. 이는 제조업 데이터셋(예: Mercedes-Benz Greener Manufacturing)뿐 아니라 금융, 공공데이터, 스마트팩토리, 연구 데이터 등 다양한 실무 데이터에도 그대로 적용 가능한 범용 아키텍처입니다.
