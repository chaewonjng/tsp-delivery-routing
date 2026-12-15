# 팀원 B 작업 공유

- 작성일: 2026-11-05
- 담당: B (현빈)
- 작업 브랜치: `role-b`
- 범위: `algorithms/metaheuristics.py`, 본 실험 실행(`run_all.py`)

## 완료한 작업

### Tabu Search

- `tabu_search(dist, init_tour, time_limit, seed, tenure=None, n_candidates=None)`를 구현했습니다.
- SA와 같은 2-opt move(`two_opt_delta`, `apply_two_opt`, `valid_move`)를 사용합니다.
- 매 반복마다 후보 move 중 tabu가 아닌 가장 좋은 move를 고릅니다. 경로가 길어지는 move도 선택할 수 있어서 local optimum을 빠져나옵니다.
- tabu 속성: move로 끊은 간선 2개를 tenure 반복 동안 다시 잇지 못하게 막습니다. 방금 푼 교차로 되돌아가는 cycling을 방지합니다.
- aspiration: tabu인 move라도 지금까지의 best보다 짧아지면 허용합니다.
- 사용 파라미터: `tenure = max(10, n // 10)`, 후보 move 수 `10 * n`개(전체 이웃이 그보다 적으면 전부 검사).

### Genetic Algorithm

- `genetic_algorithm(dist, init_tour, time_limit, seed, pop_size=50)`를 local search 없이 구현했습니다.
- 초기 개체군: `init_tour`(NN 경로) 1개 + 랜덤 경로 49개.
- 선택: tournament selection(k=3) / 교배: Order Crossover(OX) / 돌연변이: inversion(구간 뒤집기).
- 엘리트 보존: 상위 2개 개체를 다음 세대로 그대로 넘겨서 best가 절대 나빠지지 않게 했습니다.
- 사용 파라미터: 개체 수 `50`, 돌연변이율 `0.2`, tournament 크기 `3`, 엘리트 수 `2`.

### 공통 규칙

- 반복 횟수가 아니라 `time_limit`(초) 동안만 실행합니다.
- 난수는 `random.Random(seed)` 하나만 사용합니다.
- best가 갱신될 때마다 `history`에 `(경과시간, best_length)`를 기록합니다.

## 검증

```text
python3 check.py meta   → 모두 통과!
python3 check.py        → 모두 통과! (A의 exact.py, aco.py 포함 전체)
python3 run_all.py --quick → 에러 없이 완료
```

## 본 실험

- A의 `exact.py`, `aco.py`(role-a 브랜치 버전)를 합친 뒤 한 컴퓨터에서 한 번에 실행했습니다.
- 실행 환경: MacBook, 전원 연결, 다른 프로그램 종료 상태
- 실행 명령: `python3 run_all.py`
- 결과 폴더 `results/`는 카톡방에 압축 파일로 공유했습니다.
  - `.gitignore`에 `results/`가 등록되어 있어서, 브랜치에 올릴 때는 GitHub 웹에서 직접 업로드했습니다. (업로드했다면 이 줄 유지, 안 했다면 삭제)

## 팀에서 이어서 할 일

- 각자 `results/`에서 담당 파일을 확인해 해석을 작성합니다.
  - A: `exp1_exact.csv`, `exp1_exact_runtime.png`, `exp2_summary.csv`의 ACO 행
  - PM: `exp2_routes.png`, `exp3_sa_trace.png`, `exp3_cooling.png`
  - B: `exp2_summary.csv`, `exp2_gap_vs_n.png`, `exp2_convergence.png`
- B는 실험 2 해석과 슬라이드 2~3장(알고리즘 품질 비교)을 작성합니다.

## 실행 안내 (Mac 기준)

```bash
python3 -m pip install matplotlib
python3 check.py meta
python3 run_all.py
```
