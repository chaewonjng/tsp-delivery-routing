# TASK 체크리스트

> 끝낸 항목은 `- [ ]` → `- [o]`로 표시해 주세요. 자세한 설명은 README.md를 봐 주세요.

**진행 순서**: A, B 코드 완성 → B가 본 실험 실행 → 결과 공유 → 각자 해석, 슬라이드 → PM 취합 → 리허설

---

## PM

**담당 알고리즘**: Nearest Neighbor, 2-opt, Simulated Annealing (3개)

### 결과물
**완료**
- [o] 데이터 5개 (`data/`)
- [o] 실험 pipeline: `common.py`, `check.py`, `run_all.py`
- [o] 알고리즘 3개: `heuristics.py` (NN, 2-opt), `sa.py` (SA)
- [o] SA 애니메이션: `animate_sa.py`
- [o] 문서: `README.md`, `TASK.md`

**남은 것**
- [ ] 해석 글 (NN, 2-opt, SA, 실험 3)
- [ ] SA 애니메이션 GIF (발표용)
- [ ] 슬라이드 최종본 (A, B 슬라이드 합친 것)

### 할 일
- [o] 데이터 5개 준비 (TSPLIB, 정제 불필요)
- [o] 실험 pipeline 설계 및 구현 (공통 코드, 채점, 실험 자동 실행)
- [o] NN, 2-opt, SA 구현 + SA 파라미터 튜닝
- [o] SA 애니메이션 구현
- [o] README, TASK, 역할 분배
- [ ] 슬라이드 템플릿 찾고 디자인구성
- [ ] 해석 작성 (NN, 2-opt, SA, 실험 3)
- [ ] 슬라이드 취합

---

## 팀원 A

**담당 알고리즘**: Brute Force, Held-Karp DP, ACO (3개)

### 결과물
- [ ] 알고리즘 코드: `exact.py` (Brute Force, Held-Karp), `aco.py` (ACO)
- [ ] check 통과 화면 캡처 (`check.py exact`, `check.py aco`)
- [ ] 사용한 ACO 파라미터 값
- [ ] 해석 글 (실험 1 + ACO)
- [ ] 슬라이드 2~3장

### 할 일
- [ ] Brute Force, Held-Karp 구현 → `python check.py exact` 통과
- [ ] ACO 구현 → `python check.py aco` 통과
- [ ] 코드를 B에게 전달
- [ ] 해석 작성 (실험 1 + ACO)
- [ ] 슬라이드 2~3장 + 발표

---

## 팀원 B

**담당 알고리즘**: Tabu Search, Genetic Algorithm (2개) + 알고리즘 파일 넘겨받아서 전체실험 실행 & 돌려서 결과정리

### 결과물
- [ ] 알고리즘 코드: `metaheuristics.py` (Tabu, GA)
- [ ] check 통과 화면 캡처 (`check.py meta`)
- [ ] 사용한 Tabu, GA 파라미터 값
- [ ] 본 실험 결과: `results/` 폴더 전체
- [ ] 해석 글 (실험 2)
- [ ] 슬라이드 2~3장

### 할 일
- [ ] Tabu, GA 구현 → `python check.py meta` 통과
- [ ] A 코드 받아서 `python run_all.py` 본 실험 실행 (약 25분)
- [ ] `results/` 폴더 공유
- [ ] 해석 작성 (실험 2)
- [ ] 슬라이드 2~3장 + 발표

---

## 마감

| 항목 | 담당 | 마감 |
|---|---|---|
| 코드 + check 캡처 | A, B | 11월 4일 23시 |
| 본 실험 결과 공유 | B | 11월 6일 23시 |
| 해석 + 슬라이드 | 전원 | 11월 7일 23시 |
| 슬라이드 취합 & 발표영상 촬영 | PM | 11월 8일 17시 |
