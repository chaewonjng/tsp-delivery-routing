# 슬라이드 대본 작성 가이드

> **목적**: 발표 전체 목차와, 각자 맡은 슬라이드에 무엇을 어떤 형식으로 써야 하는지 정한 문서입니다.
> **사용법**: 1장에서 내 슬라이드를 확인하고, 3장 형식대로 4장의 내용을 채워서 저에게 보내 주세요. 디자인은 제가 한 번에 합니다.
> **언어**: 슬라이드에 들어갈 내용(제목, How it works, 장단점 등)은 **영어**로 써 주세요. **발표 대본만 한국어**로 작성해서 보내주시면, 제가 전체 대본을 이해하고 영어로 녹화 진행하겠습니다.

---

## 1. 전체 목차 (24장)

| # | 섹션 | 슬라이드 제목 (방향) | 담당 |
|---|---|---|---|
| 1 | 도입 | Title | 정채원 |
| 2 | 도입 | Logistics firms plan routes for hundreds of stops every day | 정채원 |
| 3 | 도입 | Not "A to B", but "in what order?" | 정채원 |
| 4 | 도입 | (n−1)!/2 possible routes: the problem is NP-hard | 정채원 |
| 5 | 도입 | Two criteria: route quality vs planning time | 정채원 |
| 6 | 도입 | The 2×2 framing and our 8 algorithms | 정채원 |
| 7 | 알고리즘 | Brute Force · Try every possible route | 임효진 |
| 8 | 알고리즘 | Held-Karp · Remember partial routes so nothing is computed twice | 임효진 |
| 9 | 알고리즘 | Nearest Neighbor · Always go to the closest stop | 정채원 |
| 10 | 알고리즘 | 2-opt · Untangle crossing edges until nothing improves | 정채원 |
| 11 | 알고리즘 | SA · Accept worse routes early, settle down later | 정채원 |
| 12 | 알고리즘 | Tabu Search · Remember recent moves and don't undo them | 김현빈 |
| 13 | 알고리즘 | Genetic Algorithm · Breed good routes, but nothing polishes them | 김현빈 |
| 14 | 알고리즘 | ACO · Ants build routes, pheromone remembers good edges | 임효진 |
| 15 | 실험 | How we tested: same start, same time, ten seeds | 김현빈 |
| 16 | 실험 | **Exp 1**: Exact methods hit a wall near 20 stops | 임효진 |
| 17 | 실험 | **Exp 2**: Metaheuristics reach 1–4%, GA lags behind | 김현빈 |
| 18 | 실험 | **Exp 2**: Local search is what really matters | 김현빈 |
| 19 | 실험 | **Exp 3**: Cooling too fast traps SA | 정채원 |
| 20 | 데모 | Live demo: routes, SA replay, results | 임효진 |
| 21 | 운영 관점 | Best average vs most reliable (실험 2 결과를 운영 관점으로 다시 분석) | 정채원 |
| 22 | 운영 관점 | **Exp 4**: Same trucks, 8–19% less driving (트럭 배송 계획 + 별도 데모) | 정채원 |
| 23 | 결론 | Which algorithm for which situation + limits | 정채원 |
| 24 | 결론 | Thank you · Q&A | 정채원 |

**분량**: 임효진 5장 (7, 8, 14, 16, 20) · 김현빈 5장 (12, 13, 15, 17, 18) · 정채원 14장 (나머지 + 번역 + 전체 디자인)

**실험은 4개입니다.**

| 실험 | 질문 | 사용 알고리즘 | 결과 파일 |
|---|---|---|---|
| 실험 1 | 정확한 방법은 몇 곳까지 풀 수 있나? | Brute Force, Held-Karp | `exp1_exact.csv`, `exp1_exact_runtime.png` |
| 실험 2 | 같은 조건에서 어떤 알고리즘이 최적에 가장 가까운가? | NN, 2-opt, SA, Tabu, GA, ACO | `exp2_summary.csv`, `exp2_raw.csv`, `exp2_*.png` |
| 실험 3 | SA는 냉각 속도에 얼마나 민감한가? | SA | `exp3_cooling.csv`, `exp3_*.png` |
| 실험 4 | 좋은 경로가 트럭 여러 대의 배송 계획을 얼마나 줄이나? | NN, 2-opt, SA + 경로 나누기 | `vrp_split.csv`, `vrp_*.png` |

21번 "평균 1등 vs 가장 안정적"은 새 실험이 아니라 **실험 2의 결과(`exp2_raw.csv`)를 운영 관점으로 다시 분석**한 것입니다.

**데모는 20번 한 장에서만** 보여줍니다. 데모 사이트는 김현빈이 만들고, 20번 슬라이드 내용은 **임효진이 완성된 데모를 직접 써 보면서** 채웁니다. 트럭 배송 계획(실험 4)은 22번에서 별도 데모로 보여줍니다.

---

## 2. 공통 규칙 5가지

1. **제목은 문장 하나로 쓰기.** 주제가 아니라 그 슬라이드의 결론이나 핵심 아이디어를 씁니다.
   - ❌ "Held-Karp"  ✅ "Held-Karp · Remember partial routes so nothing is computed twice"
   - ❌ "Experiment 1 results"  ✅ "Exact methods hit a wall near 20 stops"
2. **화면 글은 3줄 이내.** 자세한 설명은 화면이 아니라 대본으로 말합니다.
3. **큰 숫자 하나.** 슬라이드마다 청중이 기억할 숫자 하나를 정합니다. (예: `n=20 in 7 s`)
4. **숫자는 `RESULTS.md`에서만 가져오기.** 직접 계산하거나 기억으로 쓰지 않습니다.
5. **대본(한국어)은 "왜"까지 말하기.** "SA가 더 좋았다"가 아니라 "왜 더 좋았는지"를 말합니다. 30~60초 분량.

---

## 3. 형식 (그대로 복사해서 채우기)

슬라이드에 들어갈 항목은 영어로, 발표 대본만 한국어로 씁니다.

### 알고리즘 슬라이드

```markdown
## 슬라이드 N · (알고리즘 이름)
- 제목 (한 문장): 
- 분류: Exact / Heuristic / Local search / Metaheuristic 중 하나
- 왜 이 알고리즘을 골랐나 (프로젝트에서의 역할, 한두 줄): 
- 핵심 특징 (다른 알고리즘과 무엇이 다른가, 한두 줄): 
- How it works (3단계, 각 한 줄):
  1. 
  2. 
  3. 
- 시간 복잡도 또는 계산 방식 (있으면): 
- 사용 파라미터 (있으면): 
- 큰 숫자 (결과 하나): 
- 장점 (한 줄): 
- 단점 (한 줄): 
- 발표 대본 (한국어, 30~60초):
```

### 실험 슬라이드

```markdown
## 슬라이드 N · (실험 이름)
- 제목 (결론 한 문장): 
- 이 실험으로 확인하려는 질문 (한 줄): 
- 실험 설정 (데이터, 비교 대상, 조건): 
- 넣을 그림/표: results/파일명 또는 RESULTS.md 표 번호
- 큰 숫자: 
- 화면 본문 (3줄 이내):
- 왜 이런 결과가 나왔나 (한두 줄): 
- 마무리 한 줄 (슬라이드 아래 강조 박스): 
- 발표 대본 (한국어, 30~60초):
```

### 데모 슬라이드 (20번)

```markdown
## 슬라이드 20 · 데모 시연
- 제목: 
- 데모 링크: 
- 시연 순서 (각 한 줄, 무엇을 클릭하고 무엇을 보여줄지):
  1. Route Explorer: 
  2. Inside SA: 
  3. Results: 
- 시연 대본 (한국어, 2~3분):
```

### 작성 예시 (SA, 정채원 담당)

```markdown
## 슬라이드 11 · Simulated Annealing
- 제목: SA · Accept worse routes early, settle down later
- 분류: Metaheuristic
- 왜 이 알고리즘을 골랐나: Core algorithm of this project. Tests whether one method can fix both
  the slowness of exact methods and the poor quality of NN, with a simple single-route search.
- 핵심 특징: Uses the same 2-opt change as 2-opt, but sometimes accepts worse routes,
  so it can escape local optima.
- How it works:
  1. Start from the NN route and try a random 2-opt change
  2. Always accept improvements; accept worse ones with probability e^(−Δ/T)
  3. Lower the temperature T over time, so it accepts fewer bad moves
- 계산 방식: Each change is evaluated in O(1), so it tries many routes in the same time
- 사용 파라미터: T0 = average edge length, cooled to 1/1000 by the time limit
- 큰 숫자: 280 stops: 22.4% → 3.6% in 10 s
- 장점: Escapes the local optima that stop 2-opt
- 단점: Results vary between runs (a280 std 1.59)
- 발표 대본 (한국어): 2-opt는 경로가 짧아지는 변경만 받아들이기 때문에, 처음 만난 막다른 지점에서
  멈춥니다. SA는 온도가 높을 때 오히려 길어지는 변경도 받아들입니다. 실제로 kroA100에서는
  처음 0.5초 동안 현재 경로가 최적보다 155%까지 길어졌습니다. 나빠 보이지만, 이 덕분에
  막다른 지점을 빠져나올 수 있습니다. 온도가 내려가면서 경로가 정리되고, 최종적으로
  최적 대비 약 0.3%까지 도달했습니다. 같은 문제에서 2-opt는 9.2%에서 멈췄습니다.
```

---

## 4. 담당 슬라이드와 꼭 들어갈 내용

### 임효진

| 슬라이드 | 꼭 들어갈 내용 (RESULTS.md 기준, 슬라이드에는 영어로) |
|---|---|
| **7. Brute Force** | 제목: Brute Force · Try every possible route / 분류: Exact (naive) / 선정 이유: 정답을 보장하는 가장 단순한 기준선. "정확한 방법이 얼마나 빨리 한계에 오는지" 보여주는 출발점 / 특징: 아무 요령 없이 전부 확인 / How: 0번 도시 고정 → (n−1)!개 순서 전부 확인 → 가장 짧은 것 선택 / 복잡도: O(n!) / 큰 숫자: n=11에서 2.5초, 도시 1곳당 약 10배 / 장점: 항상 정답, 가장 단순 / 단점: 경우의 수가 (n−1)!로 폭발 |
| **8. Held-Karp DP** | 제목: Held-Karp · Remember partial routes so nothing is computed twice / 분류: Exact (sophisticated) / 선정 이유: 수업에서 배운 DP로 Brute Force를 개선한 정확한 방법. "똑똑한 정확한 방법도 결국 한계가 있는가" 확인 / 특징: 같은 부분 문제를 다시 계산하지 않음 / How: 상태 = (방문한 도시 집합, 현재 도시), 비트마스크로 표현 → 작은 집합부터 큰 집합으로 채움 → parent로 경로 복원 / 복잡도: O(n²·2ⁿ) / 큰 숫자: n=20에서 7초, 도시 1곳당 약 2.2배 / 장점: 정답 보장 + Brute Force보다 훨씬 빠름 / 단점: 여전히 지수 시간, 2ⁿ개 상태를 저장해야 해서 실질 한계 n≈20~25 |
| **14. ACO + 2-opt** | 제목: ACO · Ants build routes, pheromone remembers good edges / 분류: Metaheuristic (구성 기반) / 선정 이유: TSP에서 성능이 좋다고 알려진 대표적인 "경로를 직접 만들어 가는" 방법 (proposal 3.1) / 특징: 경로 하나를 고치는 SA·Tabu와 달리, 개미 여러 마리가 매번 경로를 처음부터 만든다 / How: 개미 20마리가 pheromone과 거리로 다음 도시 선택 → 매 반복 20% 증발, 짧은 경로에 pheromone 추가 → 반복마다 최고 경로를 2-opt로 다듬음 / 파라미터: 개미 20, α=1, β=3, 증발률 0.2 / 큰 숫자: ch150에서 1.06%로 1위 / 장점: 중간 규모에서 가장 좋고 편차가 작음 / 단점: 큰 문제에선 반복이 부족 (a280 5.20%), 2-opt 없이는 약함 (2-opt 없을 때 a280에서 NN과 같은 22%) |
| **16. 실험 1** | 제목: Exact methods hit a wall near 20 stops / 질문: 정확한 방법은 몇 곳까지 풀 수 있나? / 설정: berlin52의 앞 6~20개 도시, Brute Force는 11개까지 / 그림: `exp1_exact_runtime.png` / 큰 숫자: Held-Karp n=20에서 7초 → n=30이면 약 5시간 (추정) / 본문: n=6~11에서 두 방법의 답이 모두 같음(정확성 검증), BF는 도시당 약 10배, HK는 약 2.2배 / 마무리: "Exact methods guarantee the best route, but only up to about 20 stops" |
| **20. 데모 시연** | 제목: Live demo: routes, SA replay, results / 김현빈이 만든 데모를 직접 써 보고 채우기 / 시연 순서 예시: ① Route Explorer에서 a280을 NN vs SA로 비교 (긴 간선과 꼬임이 사라짐) ② Inside SA에서 ▶ 재생 (경로가 흔들리다 정리됨, gap 그래프) ③ Results에서 [Average] → [Worst day] 전환 (SA는 평균 1위, Tabu는 가장 안정적) / 데모가 DEMO_GUIDE.md 4장 검수 기준을 만족하는지도 같이 확인 |

### 김현빈

| 슬라이드 | 꼭 들어갈 내용 (RESULTS.md 기준, 슬라이드에는 영어로) |
|---|---|
| **12. Tabu Search** | 제목: Tabu Search · Remember recent moves and don't undo them / 분류: Metaheuristic (기억 기반) / 선정 이유: SA의 "무작위성"과 대비되는 "기억"으로 local optimum을 빠져나오는 방법 (proposal 3.1). SA와 같은 2-opt 변경을 써서 탈출 방식만 비교 가능 / 특징: 매번 가장 좋은 변경을 고르는 결정적 방식 + 최근 변경 금지 / How: 2-opt 후보 10n개 평가 → tabu가 아닌 것 중 최선 선택 (길어져도 선택) → 방금 끊은 간선은 tenure 동안 다시 못 이음 (best보다 좋아지면 예외) / 파라미터: tenure = max(10, n/10), 후보 10n개 / 큰 숫자: a280 최악 4.81%, 편차 0.41로 가장 안정적 / 장점: 초반에 가장 빨리 좋아지고 결과가 일정함 / 단점: 깊은 local optimum에서 정체 (kroA100 약 2.3%, berlin52 일부 seed) |
| **13. Genetic Algorithm** | 제목: Genetic Algorithm · Breed good routes, but nothing polishes them / 분류: Metaheuristic (개체군 기반) / 선정 이유: 경로 여러 개를 동시에 진화시키는 대표적인 방법 (proposal 3.1). local search 없이 구현해서 "local search가 없으면 어떻게 되나"를 보여주는 역할 / 특징: 경로 하나가 아니라 50개를 동시에 다룸 / How: NN 경로 1개 + 랜덤 49개로 시작 → 토너먼트 선택, OX 교배, 구간 뒤집기 돌연변이 → 상위 2개는 그대로 보존 / 파라미터: 개체 50, 돌연변이율 0.2, k=3, 엘리트 2 / 큰 숫자: a280 9.80%, 거의 즉시 끝나는 2-opt(9.03%)보다도 나쁨 / 장점: 여러 경로를 동시에 탐색 / 단점: local search가 없어서 약 1초 뒤 정체 |
| **15. 실험 방법** | 제목: How we tested: same start, same time, ten seeds / 데이터 5개 (14~280곳, 모두 공식 최적해 있음, 실제 지점 기반 포함) / 같은 NN 시작 경로 / 같은 시간 (1, 3, 5, 7, 10초) / seed 10개 평균과 표준편차 / 한 컴퓨터에서 한 번에 실행 / 지표: gap(%) = 최적 대비 몇 % 더 긴지 / 실험 4개 소개 (1장의 표) |
| **17. 실험 2 (1)** | 제목: Metaheuristics reach 1–4%, GA lags behind / 질문: 같은 조건에서 어떤 알고리즘이 최적에 가장 가까운가? / 그림: `exp2_gap_vs_n.png` / 큰 숫자: 5개 평균 SA 1.20%, ACO 1.45%, Tabu 1.71% vs GA 5.75%, NN 23.9% / 본문: SA·ACO·Tabu의 차이는 표준편차 범위 안 → 비슷한 수준, 규모가 커질수록 차이가 벌어짐 / 마무리: "Escaping local optima is what separates them from 2-opt" |
| **18. 실험 2 (2)** | 제목: Local search is what really matters / 그림: `exp2_convergence.png` / 본문: GA(local search 없음)는 2-opt보다도 나쁨, ACO는 2-opt를 붙이자 1위권 / ch150에서는 2-opt도 1.81%로 좋은 지점에 도달 (예외) / 마무리: "Without local search, even a metaheuristic falls behind" |

### 정채원

1~6, 9~11, 19, 21~24번은 같은 형식으로 제가 작성합니다.

---

## 5. 제출

- 파일 이름: `script_임효진.md`, `script_김현빈.md`
- 레포에 올리거나 저에게 전달
- 마감: **11월 14일(토) 자정 (24:00)**
