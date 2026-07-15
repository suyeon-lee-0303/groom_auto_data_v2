# AI Data Insight Agent v2

## OpenAI 기반 AI 분석 및 예측 기능 추가 명세서

---

# 프로젝트 목표

기존

> "데이터를 자동으로 분석"

↓

개선

> "데이터를 이해하고
> 분석 결과를 해석하며
> 예측 모델을 만들고
> 개선 방향까지 제안하는 AI Data Scientist"

---

# 전체 아키텍처

```
CSV Upload

↓

Data Profiling

↓

EDA

↓

Feature Engineering

↓

Machine Learning

↓

OpenAI Analysis
    ↓
자연어 해석

↓

Insight Report

↓

Prediction Explanation

↓

Question Answering
```

---

# 전체 기능 구성

## 1. AI Executive Summary

현재

```
행 개수

열 개수

결측치
```

↓

추가

GPT가 데이터를 읽고

자동으로 요약

예시

> 보험료(charges)는 흡연 여부(smoker)의 영향을 가장 크게 받으며,
> BMI와 연령 역시 중요한 변수입니다.

데이터 품질은 양호하지만
BMI 결측치가 일부 존재합니다.

이 데이터는 보험료 예측 회귀모델 구축에 적합합니다.

---

자동 생성 항목

* 데이터 개요
* 데이터 품질
* 주요 특징
* 추천 모델
* 예상 난이도

---

# 2. AI 데이터 품질 평가

현재

결측치만 표시

↓

GPT 추가

평가 항목

★★★★★

예시

```
데이터 품질 : 92점

장점

- 중복 거의 없음
- 이상치 적절
- Target 분포 양호

주의사항

- BMI 결측치
- smoker 불균형

추천 전처리

- Median Imputation

- One-Hot Encoding
```

---

# 3. AI Feature Interpretation

현재

Feature Importance만 출력

예)

```
Smoker

63%
```

↓

GPT 설명

예시

```
흡연 여부가 보험료에 가장 큰 영향을 미칩니다.

흡연자는 비흡연자 대비 평균 보험료가 크게 증가하는 경향이 있습니다.

보험사 입장에서 위험도가 높기 때문입니다.
```

각 Feature마다

AI 해석 제공

---

# 4. AI Correlation Insight

현재

상관계수만 표시

↓

GPT

자동 해석

예시

```
BMI와 Charges는

중간 수준의 양의 상관관계를 가집니다.

Age와 Charges는

선형 관계가 존재합니다.

Children 변수는 영향이 매우 적습니다.
```

---

# 5. AI 차트 해석

차트 생성 후

GPT가 자동 설명

예시

Histogram

↓

```
보험료 분포는 오른쪽으로 긴 꼬리를 갖는 분포입니다.

고액 보험료 가입자가 일부 존재합니다.

Log Transform을 고려할 수 있습니다.
```

Scatter Plot

↓

```
흡연자 그룹에서

보험료 증가폭이 매우 큽니다.
```

---

# 6. AI 이상치 분석

현재

139개

↓

GPT

```
이상치는 대부분 흡연자의 고액 보험료입니다.

실제 데이터일 가능성이 높습니다.

삭제보다 유지가 적절합니다.
```

또는

```
센서 오류 가능성이 있습니다.
```

---

# 7. AI 결측치 처리 추천

예시

```
BMI 결측치는

0.4%

삭제보다

Median Imputation을 추천합니다.

RandomForest 기반 Imputation도 가능합니다.
```

---

# 8. AI 전처리 추천

GPT가 자동 생성

```
추천 전처리

✔ Missing Value

✔ Encoding

✔ Scaling

✔ Log Transform

✔ Feature Selection

✔ Interaction Feature

✔ Polynomial Feature
```

---

# 9. AI 머신러닝 모델 추천

데이터 특성을 읽고

GPT가 추천

예시

```
추천 모델

★★★★★ XGBoost

★★★★ Random Forest

★★★★ LightGBM

★★★ Linear Regression

★★ CatBoost
```

추천 이유 포함

---

# 10. AutoML 결과 해석

모델 학습 후

GPT

```
Random Forest

R² = 0.89

MAE = 1200

예측력이 우수합니다.

다만 일부 고액 보험료에서 오차가 증가합니다.
```

---

# 11. AI 모델 비교

자동 생성

| Model   | 장점    | 단점    | 추천도   |
| ------- | ----- | ----- | ----- |
| Linear  | 빠름    | 성능 낮음 | ★★    |
| RF      | 안정적   | 느림    | ★★★★★ |
| XGBoost | 최고 성능 | 튜닝 필요 | ★★★★★ |

---

# 12. Explain Prediction

사용자가

```
40세

흡연

BMI 34
```

입력

↓

GPT

```
예상 보험료

21,300$

예측 이유

- 흡연 영향

+12,000$

- BMI 영향

+3,400$

- 연령 영향

+2,100$
```

SHAP 결과를 자연어로 설명

---

# 13. AI What-if 분석

슬라이더

```
BMI

35

↓

28
```

GPT

```
예상 보험료가

약 18% 감소할 것으로 예상됩니다.
```

---

# 14. AI Insight Report

버튼

```
Generate Report
```

생성

```
Executive Summary

데이터 품질

EDA

Feature Importance

Correlation

Prediction

Business Insight

Action Items
```

PDF

Markdown

HTML

Word

지원

---

# 15. AI 질문하기(Chat)

현재

질문하기 탭

↓

GPT + Data Context

예시

```
왜 보험료가 높습니까?

↓

흡연 여부 때문입니다.
```

```
가장 중요한 변수는?

↓

Smoker입니다.
```

```
Linear Regression을 쓰면?

↓

성능은 낮아질 것으로 예상됩니다.
```

---

# 16. 코드 생성

GPT

자동 생성

```
pandas

sklearn

xgboost

lightgbm
```

Python 코드

자동 생성

예시

```
train.py

predict.py

eda.py
```

다운로드 가능

---

# 17. AI 데이터 과학자 모드

가장 차별화되는 기능

GPT가

EDA 이후

자동 리뷰

예시

```
제가 데이터 과학자라면

다음 순서로 진행하겠습니다.

① BMI 결측치 보완

② Log Transform

③ XGBoost

④ SHAP 분석

⑤ Calibration

⑥ Error Analysis

예상 R²

0.91
```

---

# 18. AI 예측 개선 제안

GPT

```
현재 모델 정확도

87%

정확도를 높이려면

- Feature Engineering

- Interaction Feature

- Hyperparameter Tuning

- Ensemble

을 추천합니다.
```

---

# OpenAI API 설계

## Backend (Vercel Serverless Functions)

```
api/
 ├── summarize.ts
 ├── explain-feature.ts
 ├── explain-chart.ts
 ├── explain-model.ts
 ├── suggest-preprocessing.ts
 ├── recommend-model.ts
 ├── generate-report.ts
 ├── ask-data.ts
 ├── explain-prediction.ts
 └── improve-model.ts
```

---

## Frontend (React + Vite)

```
src/
 ├── pages/
 ├── components/
 │      SummaryCard
 │      InsightCard
 │      AIRecommendation
 │      AIChat
 │      ReportViewer
 │      ModelComparison
 │      PredictionExplanation
 │
 ├── api/
 │      openai.ts
 │
 └── types/
```

---

## OpenAI Prompt 전략

시스템 프롬프트를 다음과 같이 역할별로 분리하면 응답 품질과 유지보수성이 향상됩니다.

| Agent                        | 역할                       |
| ---------------------------- | ------------------------ |
| Data Profiling Agent         | 데이터 품질 진단 및 EDA 요약       |
| EDA Interpretation Agent     | 통계량·상관관계·시각화 해석          |
| ML Advisor Agent             | 모델 추천, 성능 비교, 개선 방향 제안   |
| Prediction Explanation Agent | 개별 예측 결과와 SHAP 기반 설명     |
| Report Writer Agent          | Markdown/HTML/PDF 보고서 생성 |
| Data Q&A Agent               | 데이터셋 맥락을 반영한 자연어 질의응답    |

---

# 개발 우선순위(MVP → Pro)

### Phase 1 (MVP)

* AI Executive Summary
* AI Feature Interpretation
* AI Chart Interpretation
* AI Data Q&A

### Phase 2 (Professional)

* AutoML 결과 해석
* 모델 추천 및 비교
* AI 전처리 전략
* AI Insight Report 생성

### Phase 3 (Enterprise)

* What-if 시뮬레이션
* SHAP 기반 예측 설명
* 데이터 과학자 리뷰 모드
* 다국어 보고서 및 발표 자료 생성
* 분석 이력 및 협업 기능

이와 같은 구조로 확장하면 현재의 **자동화 EDA 도구**는 단순한 통계 시각화 앱을 넘어, **데이터 업로드 → EDA → 모델링 → AI 해석 → 보고서 생성 → 질의응답**까지 하나의 워크플로우에서 수행하는 **AI Data Scientist Agent**로 발전시킬 수 있습니다. 특히 OpenAI의 자연어 추론 능력을 활용해 통계 결과를 실무자가 이해하기 쉬운 비즈니스 인사이트로 변환하는 것이 가장 큰 차별화 요소가 될 것입니다.
