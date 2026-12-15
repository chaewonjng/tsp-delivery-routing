# 팀원 A 작업 공유

- 마지막 업데이트: 2026-11-05
- 담당: A
- 작업 브랜치: `role-a`
- 범위: `algorithms/exact.py`, `algorithms/aco.py`

## 완료한 작업

### Exact 알고리즘

- `brute_force(dist)`를 구현했습니다. 도시 0을 시작점으로 고정하고 나머지 도시 순열을 모두 검사해 최단 경로와 길이를 반환합니다. 시간 복잡도는 `O(n!)`입니다.
- `held_karp(dist)`를 비트마스크 동적 계획법으로 구현했습니다. 최적 경로 길이뿐 아니라 부모 포인터를 저장해 경로도 복원합니다. 반환 길이는 복원한 경로에서 `tour_length(tour, dist)`로 다시 계산합니다. 시간 복잡도는 `O(n²·2ⁿ)`입니다.
- DP 비용과 부모 정보는 숫자 배열에 저장합니다. n=20 입력에서 유효한 경로 복원을 확인했습니다.

### Ant Colony Optimization

- `ant_colony(dist, init_tour, time_limit, seed, n_ants=20)`를 구현했습니다. 매 반복의 최선 개미 경로에 2-opt를 적용하는 ACO + 2-opt 방식입니다.
- 경로 생성 시 pheromone과 역거리 가시성에 따른 roulette 선택을 사용합니다. 매 반복에서 pheromone을 증발시키고, 개미 경로와 2-opt로 개선한 반복 최선 경로에 pheromone을 추가합니다.
- 초기 최선 경로를 `init_tour`로 두어 결과가 시작 경로보다 나빠지지 않게 했습니다. 난수는 `random.Random(seed)`로 고정하고, 더 나은 경로가 나올 때마다 `history`에 기록합니다.
- 사용 파라미터: 개미 수 `20`, `alpha=1.0`, `beta=3.0`, 증발률 `0.20`, 경로 deposit scale `1.0`, 반복 최선 경로의 추가 강화 가중치 `1.0`.

## 검증

아래 두 전용 채점 명령이 모두 `모두 통과!`로 끝났습니다.

```text
python check.py exact
python check.py aco
```
추가 검증:

- 무작위 비대칭 거리 행렬 n=3~9에서 Brute Force와 Held–Karp의 최적 길이가 모두 일치했습니다.
- `berlin52` 앞 20개 도시에서 Held–Karp가 유효한 경로를 복원했습니다. 실행 시간은 이 환경에서 약 9.93초였습니다.
- ACO + 2-opt를 실험 2의 실제 시간 예산과 seed 0으로 한 번씩 실행했습니다. 모두 유효한 경로를 반환했고 NN 초기 경로보다 길지 않았습니다. 실행 시간과 경로 길이 / NN 길이는 `burma14` 1.00초, 3323 / 4048; `berlin52` 3.00초, 7542 / 8980; `kroA100` 5.01초, 21609 / 27807; `ch150` 7.02초, 6632 / 8191; `a280` 10.03초, 2703 / 3157이었습니다. 이는 시간 예산과 2-opt 결합을 확인한 단일 실행이며, 본 실험의 다중 seed 요약 결과로 인용하면 안 됩니다.

## 팀에서 이어서 할 일

- B가 같은 컴퓨터에서 `python run_all.py` 본 실험을 실행한 뒤 `results/`를 공유하면, `exp1_exact.csv`와 `exp1_exact_runtime.png`로 Exact 실행 시간 해석을 작성합니다.
- 같은 결과 폴더의 `exp2_summary.csv`에서 ACO 행을 확인해 SA와 비교한 해석을 작성합니다.
- 위 수치 기반 해석을 Exact + ACO 발표 슬라이드 2~3장으로 정리합니다.

## 실행 안내

프로젝트 루트에서 아래 명령으로 A 담당 채점을 다시 실행할 수 있습니다.

```bash
python check.py exact
python check.py aco
```

