# A2 발표 대본 최종본 (한국어 검수용 + 영어 발표용)

덱: Planning Delivery Routes with TSP Algorithms (28장)
영어 대본은 덱의 발표자 노트와 같은 내용이에요. 한국어로 내용을 확인하고, 녹화는 영어로 진행하면 돼요.
전체 분량: 영어 약 3,337단어, 보통 속도(분당 140단어)로 약 24분

| 발표자 | 슬라이드 | 분량 |
|---|---|---|
| 정채원 | 1–6, 10–12, 16, 22, 24–28 | 약 12.4분 |
| 임효진 | 7(전환), 8, 9, 15, 19, 23(데모) | 약 7.7분 |
| 김현빈 | 13, 14, 17(전환), 18, 20, 21 | 약 3.8분 |

---

## 1. Planning Delivery Routes with TSP Algorithms
발표: 정채원 · 약 26초

**한국어**
안녕하세요, A2팀입니다. 저희 프로젝트는 하나의 실무적인 질문에서 출발했습니다. 더 좋은 배송 경로로 실제 운영 비용을 얼마나 줄일 수 있을까? 이 질문에 답하기 위해, 모든 배송 계획의 핵심인 외판원 문제(TSP)에 집중했고, 정확 알고리즘, 단순 휴리스틱, 메타휴리스틱을 두 가지 기준으로 비교했습니다. 경로가 얼마나 짧은지, 그리고 계획하는 데 얼마나 걸리는지입니다.

**English**
Hello, we are Team A2. Our project starts from one practical question: how can better delivery routes cut operating costs in practice? To answer it, we focus on the Traveling Salesman Problem, the routing core of every delivery plan, and compare exact, naive and metaheuristic algorithms on two things: how short the route is, and how long it takes to plan.

---

## 2. Why the TSP: route length drives delivery cost
발표: 정채원 · 약 66초

**한국어**
먼저 왜 이 문제를 다루는지 말씀드리겠습니다. 첫째는 비용입니다. 라스트마일은 배송에서 가장 비싼 구간으로, 2023년 기준 전체 배송비의 약 53%를 차지합니다. 그리고 연료비와 기사 근무시간은 주행 거리에 비례해 늘어납니다. 둘째는 구조입니다. 실제 배송 계획은 차량 경로 문제(VRP)입니다. 먼저 배송지를 트럭에 배정하고, 그다음 트럭마다 배송지를 어떤 순서로 돌지 정합니다. 이 두 번째 단계가 바로 TSP입니다. 이게 얼마나 중요한지는 UPS를 보면 알 수 있습니다. UPS의 ORION 시스템은 매일 아침, 기사마다 이미 배정된 배송지를 어떤 순서로 돌지 정해 줍니다. 즉 기사 한 명 한 명에 대해 TSP를 푸는 것입니다. 이 순서만 잘 정해도 UPS는 연간 약 1억 마일, 연료 1,000만 갤런을 절감할 것으로 예상했습니다. 그래서 저희 질문은 이것입니다. 어떤 알고리즘이 매일 계획할 수 있을 만큼 빠르면서 짧은 경로를 주는가?

**English**
Let me start with why we study this problem. First, cost: the last mile is the most expensive part of shipping, about fifty-three percent of total shipping cost in 2023, and fuel and driver hours grow with the distance driven. Second, structure: a real delivery plan is a vehicle routing problem. We first assign stops to trucks, and then decide the order in which each truck visits its stops. That second step is exactly the Traveling Salesman Problem. You can see how much this matters at UPS. Every morning, its ORION system decides the order in which each driver visits the stops already assigned to them, in other words, it solves a TSP for every driver. Just by getting that order right, UPS expected to save about one hundred million miles and ten million gallons of fuel a year. So our question is: which algorithm gives short routes, fast enough to plan every day?

---

## 3. What is the Traveling Salesman Problem?
발표: 정채원 · 약 54초

**한국어**
그렇다면 TSP는 정확히 무엇일까요? 입력은 지점들과 모든 지점 쌍 사이의 거리입니다. 규칙은 모든 지점을 정확히 한 번씩 방문하고 출발점으로 돌아오는 것입니다. 목표는 전체 이동 거리를 최소화하는 것입니다. 물류로 말하면, 기사 한 명이 하루 배송지를 돌고 차고지로 돌아오는 가장 짧은 경로입니다. 참고로 이것은 내비게이션과 다릅니다. 내비게이션은 A에서 B까지의 최단 경로 하나를 찾고, 다항 시간에 정확히 풀 수 있습니다. 반면 TSP는 모든 지점의 순서를 정해야 하고, NP-hard 문제입니다. 답은 결국 지점들의 순서일 뿐이라 쉬워 보이지만, 다음 슬라이드에서 왜 그렇지 않은지 보여드리겠습니다.

**English**
So what exactly is the TSP? The input is a set of stops and the distance between every pair of them. The rule is that the tour must visit every stop exactly once and come back to the start. The goal is to make the total distance as short as possible. In logistics terms, it is one driver, one day’s stops, and the shortest loop from the depot and back. Note that this is different from a navigation app, which finds one shortest path from A to B and can be solved exactly in polynomial time. The TSP has to order every stop, and it is NP-hard. The answer is simply an order of the stops, which sounds easy. The next slide shows why it is not.

---

## 4. The number of possible routes explodes: (n−1)!/2
발표: 정채원 · 약 36초

**한국어**
왜 어려울까요? 경로는 지점들의 순서이기 때문에, 가능한 경로의 수는 (n−1)!/2입니다. 10개 지점이면 약 18만 개, 20개 지점이면 6×10^16개입니다. 저희가 쓴 가장 큰 지도는 280개 지점인데, 3×10^562개입니다. 어떤 컴퓨터도 이걸 전부 확인할 수 없습니다. 그래서 더 똑똑한 정확 알고리즘이 필요하거나, 충분히 좋은 경로를 받아들여야 합니다.

**English**
Why is this hard? A route is an ordering of the stops, so the number of possible routes is (n minus 1) factorial divided by two. Ten stops give about one hundred eighty thousand routes. Twenty stops give six times ten to the sixteenth. Our largest map has 280 stops: three times ten to the five hundred sixty-second power. No computer can check all of them, so we either need a smarter exact method, or we accept a route that is good enough.

---

## 5. Two criteria: route quality and planning time
발표: 정채원 · 약 35초

**한국어**
모든 알고리즘은 두 가지 숫자로 평가합니다. 첫째는 경로 품질로, gap으로 측정합니다. 우리 경로가 최적 경로보다 몇 퍼센트 더 긴지를 뜻하고, 0%면 최적입니다. 사용한 다섯 개 지도는 모두 TSPLIB에서 가져왔고 최적 경로가 공개되어 있어서, gap을 정확하게 계산할 수 있습니다. 둘째는 계획 시간, 초 단위입니다. 결과를 실무적으로 해석하기 위해 간단한 운영 기준도 정했습니다. 10초 이내에, 최적 대비 5% 이내의 경로가 나오면 쓸 수 있는 계획으로 봅니다.

**English**
We judge every algorithm on two numbers. First, route quality, measured as the gap: how much longer our route is than the optimal one, in percent. Zero means optimal. All five maps we use come from TSPLIB with published optimal tours, so the gap is exact. Second, planning time in seconds. To make the results concrete, we use a simple operations yardstick: a plan is usable if it comes out in ten seconds or less and within five percent of optimal.

---

## 6. Our framing: naive vs sophisticated
발표: 정채원 · 약 60초

**한국어**
연구 구조는 proposal의 2×2 표 그대로입니다. 이 표는 수업에서 배운 패러다임과 연결됩니다. 브루트 포스는 완전 탐색, Held-Karp는 동적 계획법, 최근접 이웃(NN)은 그리디 알고리즘입니다. 각 단순한 방법은 같은 계열의 정교한 방법과 비교합니다. 정확 알고리즘에서는 브루트 포스와 Held-Karp 동적 계획법을, 휴리스틱에서는 NN과 정교한 휴리스틱들을 비교합니다. 그중 저희의 핵심 방법은 시뮬레이티드 어닐링(SA)입니다. SA의 개선이 SA만의 것인지, 메타휴리스틱 전반의 것인지 확인하기 위해 정교한 휴리스틱 세 개를 더했습니다. 기억을 쓰는 타부 서치, 집단을 쓰는 유전 알고리즘, 페로몬으로 경로를 만드는 개미 군집 최적화입니다. 아래 표는 각각의 핵심 아이디어와 선택 이유입니다. 2-opt는 이들이 공통으로 쓰는 지역 탐색 이동이자 기준선입니다.

**English**
Here is the framing from our proposal. The main table is the two-by-two, and it maps onto the paradigms from this course: Brute Force is exhaustive search, Held-Karp is dynamic programming, and Nearest Neighbor is a greedy algorithm. Each naive method is compared with a sophisticated one of the same family: Brute Force against Held-Karp dynamic programming for exact methods, and Nearest Neighbor against the sophisticated heuristics. Our core method there is Simulated Annealing. To check whether SA’s gain is specific to SA or shared by metaheuristics in general, we added three more sophisticated heuristics: Tabu Search, which uses memory; a Genetic Algorithm, which uses a population; and Ant Colony Optimization, which builds routes with pheromone. The lower table gives the core idea of each and why we chose it. 2-opt is the local-search move they share, and also a baseline.

---

## 7. Algorithm concepts
발표: 임효진 · 약 5초

**한국어**
다음으로, 저희가 비교한 여덟 개 알고리즘을 하나씩 설명드리겠습니다.

**English**
Next, my teammates will walk you through the eight algorithms we compared.

---

## 8. Brute Force: try every possible route
발표: 임효진 · 약 53초

**한국어**
브루트 포스는 가장 단순한 정확 알고리즘입니다. 0번 도시를 출발점으로 고정하고, 나머지 도시들의 가능한 모든 순서를 비교합니다. 모든 경우를 확인하기 때문에 항상 최적 경로를 찾습니다. 하지만 후보가 (n−1)!개라서 도시가 늘어날수록 경우의 수가 폭발합니다. 실험에서 11개 도시만으로도 2.52초가 걸렸고, 증가 폭 자체도 계속 커집니다. n번째 도시를 추가하면 작업량이 약 n배가 되기 때문에, 10개에서 11개로 갈 때 이미 약 10배 느려졌습니다. 이 팩토리얼 증가를 따라가면 15개 도시는 약 17시간, 20개 도시는 약 2,700년이 걸립니다. 작은 문제에서 정답을 확인하는 기준선으로는 유용하지만, 실제 경로를 계획하는 데는 쓸 수 없습니다.

**English**
Brute Force is the simplest exact algorithm. It fixes city zero as the start and compares every possible order of the remaining cities. Because it checks every case, it always finds the optimal route. But there are (n minus 1) factorial candidates, so the count explodes as cities are added. In our experiment, eleven cities already took 2.52 seconds, and the growth itself keeps speeding up, because adding the n-th city multiplies the work by about n: going from ten to eleven cities was already about ten times slower. Following that factorial growth, fifteen cities would take about seventeen hours, and twenty cities about 2,700 years. It is useful as a correctness baseline for small problems, but it cannot plan a real route.

---

## 9. Held-Karp: never compute the same partial route twice
발표: 임효진 · 약 75초

**한국어**
Held-Karp도 최적 경로를 보장하지만, 같은 부분 문제를 두 번 계산하지 않습니다. 상태를 '방문한 도시들의 집합'과 '마지막 도시'로 나누고, 각 상태마다 최단 거리와 직전 도시를 저장합니다. 작은 집합부터 큰 집합 순서로 값을 채운 뒤, 직전 도시 기록을 따라가며 전체 경로를 복원합니다. 덕분에 브루트 포스보다 훨씬 큰 문제까지 풀 수 있었지만, 상태 수는 여전히 2의 n제곱으로 늘어납니다. 20개 도시에서 7.03초가 걸렸습니다. 괜찮아 보이지만, 문제는 늘어나는 속도입니다. 도시가 하나 늘 때마다 시간은 약 2.2배, 메모리는 2배가 됩니다. 그래서 25개면 약 6분, 30개면 약 4시간 반, 52개면 수천 년이 걸립니다. 실제 하루 배송은 100곳이 넘기 때문에, 실무에서 Held-Karp로는 그 경로를 구할 수 없습니다. 동적 계획법은 한계를 약 12개에서 약 20개로 옮겨 줄 뿐, 한계를 없애지는 못합니다. 정확한 측정값은 실험 1에서 보여드리겠습니다.

**English**
Held-Karp also guarantees the optimal route, but it never computes the same subproblem twice. It splits the state into the set of visited cities and the last city, and stores the shortest distance and the previous city for each state. It fills in the values from small sets to large ones, then follows the parent pointers to rebuild the full route. This let us go much further than Brute Force, but the number of states still grows as two to the n. At twenty cities it needed 7.03 seconds. That sounds fine, but the problem is how fast it grows: every extra city multiplies the time by about 2.2 and doubles the memory. So twenty-five stops would take about six minutes, thirty stops about four and a half hours, and fifty-two stops thousands of years. A real delivery day has a hundred stops or more, so in practice Held-Karp cannot compute those routes. Dynamic programming only moves the limit from about twelve stops to about twenty; it does not remove it. Experiment 1 shows the measurements.

---

## 10. Nearest Neighbor builds a route; 2-opt repairs it
발표: 정채원 · 약 78초

**한국어**
최근접 이웃(NN)은 단순 휴리스틱입니다. 현재 위치에서 아직 방문하지 않은 가장 가까운 지점으로 항상 이동합니다. 280개 지점을 2밀리초 만에 풉니다. 문제는 앞을 내다보지 않는다는 점입니다. 처음에는 짧은 이동을 잘 하지만, 마지막에는 남은 지점들이 흩어져 있어서 지도를 가로지르는 긴 이동을 할 수밖에 없습니다. 280개 지점에서 최적보다 22% 깁니다. 이 경로는 모든 메타휴리스틱의 공통 시작 경로로도 사용했습니다. 이어서 2-opt가 이 경로를 고칩니다. 2-opt는 지역 탐색입니다. 경로에서 간선 두 개를 끊고 반대 방향으로 다시 이어서 교차를 없앱니다. 경로가 짧아질 때만 변경을 받아들이고, 그런 변경이 더 없으면 멈춥니다. 100개 지점 지도에서 NN 경로를 30.7%에서 9.2%까지 몇 밀리초 만에 줄였습니다. 하지만 개선만 받아들이기 때문에, 어떤 변경을 해도 경로가 길어지는 첫 번째 지역 최적해, 즉 막다른 곳에서 멈춥니다.

**English**
Nearest Neighbor is the naive heuristic. From the current stop, it always goes to the nearest stop it has not visited yet. It solves 280 stops in two milliseconds. The problem is that it never looks ahead. Early on it makes nice short moves, but at the end the leftover stops are scattered, and it is forced to make long jumps across the map. On 280 stops its route is 22 percent longer than optimal. We also use this route as the common starting point for every metaheuristic. Next, 2-opt repairs that route. It is a local search: it takes two edges of the route, cuts them, and reconnects the pieces the other way, which removes a crossing. It keeps a change only if the route gets shorter, and it stops when no such change is left. On the hundred-stop map it cut the Nearest Neighbor route from 30.7 percent down to 9.2 percent in a few milliseconds. But because it only ever accepts improvements, it stops at the first local optimum, a dead end where every single change makes the route longer.

---

## 11. Simulated Annealing: accept worse routes early, settle later
발표: 정채원 · 약 45초

**한국어**
시뮬레이티드 어닐링(SA)도 같은 2-opt 변경을 쓰지만, 한 가지가 다릅니다. 2-opt는 경로가 짧아지는 변경만 받아들여서 첫 막다른 곳에서 멈춥니다. SA는 경로가 길어지는 변경도 e^(−Δ/T)의 확률로 받아들입니다. 온도가 높을 때는 자주 받아들이고, 온도가 내려가면 거의 받아들이지 않습니다. 시작 온도는 평균 간선 길이로 정했기 때문에, 처음에는 평균 간선 하나만큼 길어지는 변경을 약 37% 확률로 받아들입니다. 280개 지점에서 SA는 gap을 22.4%에서 평균 3.6%까지, 10초 만에 줄였습니다.

**English**
Simulated Annealing uses the same 2-opt change, with one difference. 2-opt only accepts changes that make the route shorter, so it stops at the first dead end. SA also accepts longer routes, with probability e to the minus delta over T. While the temperature is high, it often accepts them; as the temperature falls, it almost never does. We set the starting temperature to the average edge length, so at first a change that adds one average edge is accepted about 37 percent of the time. On 280 stops, SA brought the gap from 22.4 percent down to 3.6 percent on average, in ten seconds.

---

## 12. Same 100 stops: NN, 2-opt and SA
발표: 정채원 · 약 43초

**한국어**
저희 라이브 데모에서 같은 100개 지점을 보겠습니다. 왼쪽 NN은 최적보다 30.66% 길고, 긴 이동과 교차가 12개 있습니다. 가운데 2-opt는 교차를 모두 없애 9.2%에 도달하지만, 여전히 돌아가는 구간이 남아 있습니다. 오른쪽 SA는 매끄러운 경로를 만듭니다. 지도는 데모에서 한 번 실행한 예시로 2.27%입니다. SA는 5초가 되면 멈추기 때문에 한 번의 실행은 더 좋게도, 더 나쁘게도 나올 수 있고, 그래서 저희는 10개 시드의 평균인 0.64%를 결과로 씁니다. 각 단계가 이전 단계가 못 고친 것을 고칩니다.

**English**
This is our live demo on the same hundred stops. On the left, Nearest Neighbor is 30.66 percent longer than optimal, with long jumps and twelve crossings. In the middle, 2-opt removes every crossing and reaches 9.2 percent, but the route still takes detours. On the right, SA gives a smooth tour. The map shows one example run from the demo at 2.27 percent. SA stops after a fixed five seconds, so a single run can land higher or lower; that is why we report the average over ten seeds, 0.64 percent. Each step fixes what the previous one could not.

---

## 13. Tabu Search: remember recent moves and don’t undo them
발표: 김현빈 · 약 48초

**한국어**
타부 서치는 SA와 같은 2-opt 이동을 쓰지만, 지역 최적해를 벗어나는 방식이 다릅니다. SA는 확률에 기대고, 타부는 기억에 기댑니다. 매 단계 가장 좋은 후보 이동을 고르는데, 그 이동이 경로를 길게 만들어도 선택합니다. 문제는 다음 단계에서 그 이동을 바로 되돌릴 수 있다는 것이라서, 방금 제거한 간선은 일정 기간 다시 쓰지 못하게 금지합니다. 가장 큰 지도인 a280에서 최악의 실행이 4.81%였고 편차도 가장 작아서, 메타휴리스틱 중 가장 안정적이었습니다. 하지만 이 단기 기억만으로는 깊은 지역 최적해를 항상 빠져나오지는 못합니다. berlin52에서는 일부 실행이 갇혀서, 그 지도에서는 편차가 가장 컸습니다.

**English**
Tabu Search uses the same 2-opt move as SA, but it escapes local optima in a different way. SA relies on chance; Tabu relies on memory. At every step, it picks the best candidate move, even if that move makes the route longer. The risk is that the next step simply undoes it, so the edges we just removed are forbidden for a while. On the largest map, a280, its worst run was 4.81% with the smallest spread, the most stable of the metaheuristics. However, this short-term memory cannot always climb out of deep local optima. On berlin52, some runs got stuck, so its spread there was the largest of all.

---

## 14. Genetic Algorithm: breed routes, but nothing polishes them
발표: 김현빈 · 약 44초

**한국어**
GA는 경로 하나를 개선하는 대신, 50개 경로를 한꺼번에 진화시킵니다. 좋은 경로를 선택하고, 교차로 조합하고, 가끔 구간을 뒤집는 돌연변이를 주고, 가장 좋은 두 개는 항상 남깁니다. 이번 프로젝트에서는 경로를 다듬는 과정이 없으면 어떻게 되는지 보려고 지역 탐색을 일부러 넣지 않았습니다. 결과는 분명했습니다. 교차와 돌연변이는 경로를 섞기만 할 뿐, 다듬지는 못합니다. a280에서 GA는 9.80%로, 1초도 안 걸리는 2-opt의 9.03%보다도 나빴습니다. 실무에서 GA를 보통 지역 탐색과 함께 쓰는 이유가 바로 이것입니다.

**English**
GA does not improve one route; it evolves fifty routes at once. It selects good routes, combines them with crossover, sometimes reverses a segment as a mutation, and always keeps the best two. In this project, we deliberately left out local search to see what happens when nothing polishes the routes. The result was clear. Crossover and mutation only shuffle routes; they never refine them. On a280, GA reached 9.80 percent, which is worse than 2-opt at 9.03 percent, even though 2-opt finishes in a fraction of a second. This is exactly why GA is usually combined with local search in practice.

---

## 15. Ant Colony: ants build routes, pheromone remembers good edges
발표: 임효진 · 약 48초

**한국어**
ACO에서는 여러 마리의 개미가 처음부터 경로를 만들고, 좋은 경로의 간선에 페로몬이 쌓입니다. 다음 지점은 페로몬이 많고 가까울수록 선택될 확률이 높지만, 선택이 확률적이라서 개미들은 다른 경로도 탐색합니다. 매 라운드 페로몬의 일부가 증발하고, 가장 좋은 개미의 경로는 2-opt로 다듬습니다. 개미 20마리, 알파 1, 베타 3, 증발률 0.2로 설정했을 때, ACO는 ch150에서 평균 gap 1.06%로 모든 알고리즘 중 가장 좋았습니다. 280개 지점 지도에서는 경로를 만드는 데 시간이 훨씬 오래 걸렸고, 2-opt 없이는 NN 수준에 머물렀습니다. 결국 둘의 조합이 핵심이었습니다.

**English**
In ACO, many ants build routes from scratch, and pheromone builds up on the edges of good routes. The next stop is more likely when it has more pheromone and is closer, but because the choice is random, ants also explore other routes. Each round, part of the pheromone evaporates, and the best ant route is polished with 2-opt. With twenty ants, alpha one, beta three and an evaporation rate of 0.2, ACO reached a mean gap of 1.06 percent on ch150, the best of all algorithms. On the 280-stop map, building routes takes much longer, and without 2-opt, ACO stayed at nearest-neighbor quality. So the combination of the two was what mattered.

---

## 16. The eight algorithms at a glance
발표: 정채원 · 약 41초

**한국어**
여덟 개 알고리즘을 한 장으로 정리하면 이렇습니다. 정확 알고리즘 두 개는 항상 최적이지만, 지점이 하나 늘 때마다 시간이 몇 배씩 커집니다. 브루트 포스는 15개 지점에 약 17시간, Held-Karp는 30개 지점에 약 4시간 반이 걸립니다. NN은 즉시 답을 주지만 약 22% 길고, 2-opt는 이를 지역적으로 고치지만 지역 최적해에 갇힙니다. 네 개의 메타휴리스틱은 각자 탈출하는 방법을 더합니다. SA는 나쁜 이동을 받아들이고, 타부는 기억을, GA는 집단을, ACO는 페로몬으로 경로를 만듭니다. 이제 실험으로 확인해 보겠습니다.

**English**
Here are all eight algorithms on one page. The two exact methods are always optimal, but their time multiplies with every extra stop: Brute Force would need about seventeen hours for fifteen stops, and Held-Karp about four and a half hours for thirty. Nearest Neighbor is instant but about twenty-two percent too long, and 2-opt fixes it locally but gets stuck at a local optimum. The four metaheuristics each add a way to escape: SA accepts worse moves, Tabu uses memory, GA uses a population, and ACO builds routes with pheromone. Now let’s test them.

---

## 17. Experiments
발표: 김현빈 · 약 4초

**한국어**
이제 이 알고리즘들이 실험에서 실제로 어떤 성능을 보였는지 보겠습니다.

**English**
Now let’s see how they actually performed in our experiments.

---

## 18. Same start, same time, ten seeds
발표: 김현빈 · 약 37초

**한국어**
공정하게 비교하려면 알고리즘을 뺀 나머지는 모두 같아야 합니다. 그래서 세 가지를 고정했습니다. 첫째, 모든 메타휴리스틱은 같은 NN 경로에서 시작합니다. 둘째, 반복 횟수가 아니라 실행 시간을 고정했습니다. 알고리즘마다 한 번 반복하는 비용이 크게 다르기 때문입니다. 셋째, 메타휴리스틱은 무작위성이 있어서 10개 시드로 실행하고 평균과 표준편차를 보고합니다. 다섯 개 데이터셋은 모두 최적 경로가 알려진 TSPLIB 데이터라서, 각 결과가 최적에서 얼마나 떨어졌는지 정확히 측정할 수 있습니다.

**English**
For a fair comparison, everything except the algorithm must be the same. So we fixed three things. First, every metaheuristic starts from the same nearest-neighbor route. Second, we fixed the running time, not the number of iterations, because one iteration costs very different amounts in each algorithm. Third, metaheuristics are random, so we ran ten seeds and report the mean and the standard deviation. All five datasets come from TSPLIB with known optimal tours, so we can measure exactly how far each result is from the optimum.

---

## 19. Exp 1 · Exact methods can’t plan a real delivery day
발표: 임효진 · 약 95초

**한국어**
실험 1은 정확 알고리즘이 실용적인 시간 안에 몇 개 지점까지 풀 수 있는지 확인합니다. berlin52의 앞 n개 도시를 쓰면서 n을 늘렸습니다. 6개에서 11개 도시까지 브루트 포스와 Held-Karp가 같은 최적 길이를 냈고, 이는 두 구현이 모두 맞다는 확인입니다. 하지만 브루트 포스는 11개 도시에서 이미 2.52초가 걸렸고, 도시 하나마다 약 10배씩 늘었습니다. Held-Karp는 중복 계산을 피해서 20개 도시까지 갔지만, 7.03초가 걸렸고 도시 하나마다 약 2.2배씩 늘어납니다. 문제는 7초가 아니라 늘어나는 속도입니다. Held-Karp는 방문한 집합과 마지막 지점의 모든 조합마다 값을 저장하기 때문에, 지점이 하나 늘 때마다 표는 두 배, 시간은 약 2.2배가 됩니다. 표를 보시면 25개는 약 6분에 5GB, 30개는 약 4시간 반에 187GB로 노트북 메모리를 훨씬 넘습니다. 40개는 1년 가까이, 52개는 수천 년이 걸립니다. 저희가 20개에서 측정을 멈춘 이유도 이것입니다. 실제 하루 배송은 100곳이 넘기 때문에, 실무에서는 정확 알고리즘으로 경로를 구할 수 없습니다. 동적 계획법은 한계를 약 12개에서 약 20개로 옮길 뿐 없애지는 못합니다. 그래서 휴리스틱이 필요합니다.

**English**
Experiment 1 asks how many stops exact methods can handle in a practical time. We took the first n cities of berlin52 and increased n. From 6 to 11 cities, Brute Force and Held-Karp returned the same optimal length, which confirms both are correct. But Brute Force already took 2.52 seconds at eleven cities and grew about ten times per extra city. Held-Karp avoids repeated work and reached twenty cities, but even then it needed 7.03 seconds and grows about 2.2 times per city. Seven seconds is not the problem; the growth is. Held-Karp stores one value for every pair of a visited set and a last stop, so every extra stop doubles its table and multiplies the time by about 2.2. The table shows where that leads. Twenty-five stops take about six minutes and five gigabytes. Thirty stops take about four and a half hours and one hundred eighty-seven gigabytes, far beyond a laptop. Forty stops take almost a year, and fifty-two stops thousands of years. We stopped measuring at twenty for exactly this reason. A real delivery day has a hundred stops or more, so in practice an exact algorithm cannot give us the route. Dynamic programming only moves the limit from about twelve stops to about twenty; it does not remove it. That is why we need heuristics.

---

## 20. Exp 2 · Metaheuristics reach 1–2%, GA lags behind
발표: 김현빈 · 약 42초

**한국어**
같은 경로에서 같은 시간으로 시작했을 때, 다섯 개 데이터셋의 평균 gap은 SA 1.20%, ACO 1.45%, 타부 1.71%였습니다. NN 시작 경로가 23.9%였으니 아주 큰 개선입니다. 다만 이 세 알고리즘의 차이는 표준편차 범위 안이라서, 하나가 확실히 이긴다기보다 비슷한 수준이라고 보는 게 맞습니다. 셋의 공통점은 2-opt가 멈추는 지역 최적해를 벗어나는 방법이 있다는 것입니다. 14개 지점에서는 모든 메타휴리스틱이 최적을 찾았지만, 지점 수가 늘수록 차이가 벌어졌습니다.

**English**
Starting from the same route with the same time, the mean gap over five datasets was 1.20 percent for SA, 1.45 percent for ACO, and 1.71 percent for Tabu. Since the nearest-neighbor start was 23.9 percent, this is a huge improvement. However, the differences among these three are within their standard deviations, so they perform at a similar level rather than one being the clear winner. What they share is a way to escape the local optimum where 2-opt stops. On fourteen stops, every metaheuristic found the optimum, but the gaps widened as the number of stops grew.

---

## 21. Exp 2 · Local search is what really matters
발표: 김현빈 · 약 51초

**한국어**
수렴 그래프를 보면 차이가 더 분명합니다. 타부는 0.1초 만에 3%까지 떨어지지만, 이후 약 2.3%에 머뭅니다. SA는 처음 0.5초 동안 개선이 없지만, 온도가 내려가면서 꾸준히 약 0.3%까지 도달합니다. 반면 GA는 약 1초 후 7.2%에서 완전히 멈춥니다. 경로를 다듬는 지역 탐색이 없기 때문입니다. ACO도 마찬가지입니다. 초기 테스트에서 2-opt 없이는 a280에서 약 22%로 NN과 같은 수준에 머물렀고, 2-opt를 붙이면 상위권에 듭니다. 결국 알고리즘을 가른 것은 지역 탐색이 있느냐 없느냐였습니다. 예외는 ch150으로, 2-opt만으로도 1.81%에 도달했습니다.

**English**
The convergence plot makes the difference even clearer. Tabu drops to 3 percent in just 0.1 seconds, but then stays around 2.3 percent. SA shows no improvement for the first half second, but as the temperature falls, it steadily reaches about 0.3 percent. GA, on the other hand, stops completely at 7.2 percent after about one second, because it has no local search to refine its routes. ACO tells the same story: in our early test without 2-opt, it stayed at about 22 percent on a280, the same as nearest neighbor; with 2-opt, it ranks near the top. So what separated the algorithms was whether they had local search. One exception is ch150, where 2-opt alone reached 1.81 percent.

---

## 22. Exp 3 · Cooling too fast traps SA
발표: 정채원 · 약 59초

**한국어**
실험 3은 100개 지점 지도에서 SA 내부를 들여다봅니다. 왼쪽은 저희 데모의 Inside SA 화면이고, 그래프의 빨간 선은 SA가 현재 들고 있는 경로입니다. 온도가 높은 처음 0.5초 동안은 오히려 나빠져서 최적보다 약 150%까지 길어지고, 최고 경로는 전혀 개선되지 않습니다. 이것이 탐색 단계입니다. 온도가 내려가면서 경로가 빠르게 안정되고 최적 근처에서 끝납니다. 오른쪽은 냉각 속도만 바꿔서 각각 10개 시드로 실행한 결과입니다. 너무 빨리 식혀서 시간의 10%만에 얼어붙으면 2.21%로, 시간 제한에 맞춘 냉각의 0.61%보다 약 3.6배 나빴습니다. 시간에 맞춘 냉각은 저희가 원래 쓰는 SA 설정이고, 실험 2에서는 같은 설정이 평균 0.64%였습니다. SA는 정해진 시간이 되면 멈추기 때문에 실행할 때마다 진행하는 단계 수가 조금씩 달라지고, 두 평균의 차이는 표준편차보다 훨씬 작습니다. 너무 천천히 식히면 0.69%로 손해가 작았는데, SA가 지금까지 본 최고 경로를 항상 저장하기 때문입니다.

**English**
Experiment 3 looks inside SA, on the hundred-stop map. On the left is the Inside SA view of our demo. In its chart, the red line is the route SA currently holds. In the first half second, while the temperature is high, it actually gets worse, up to about 150 percent longer than optimal, and the best route does not improve at all. That is the search phase. As the temperature drops, the route settles quickly and ends near the optimum. On the right, we changed only the cooling speed, with ten seeds each. Cooling too fast, frozen after ten percent of the time, gave 2.21 percent: about 3.6 times worse than cooling matched to the time limit, at 0.61 percent. Cooling too slowly cost little, 0.69 percent, because SA always keeps the best route it has seen.

---

## 23. Try it: tsp-route-lab.netlify.app
발표: 임효진 · 약 183초

**시연 동작 순서** (약 3분)
1. Compare routes 탭 → burma14 클릭 (Exact gap 0%) → berlin52 클릭 (Exact가 "Can't finish in practice"로 바뀌는 것 보여주기) → kroA100 클릭 (표의 NN 30.66% · 0.2 ms vs SA 0.64% · 5 s 가리키기) → 아래 NN · 2-opt · SA 경로 지도로 스크롤
2. Inside SA 탭 → Play → 오른쪽 그래프의 빨간 선이 처음에 올라가는 구간, 수락 확률 37% → ≈0%, 파란 선이 노란 2-opt 선(9.2%) 아래로 내려가는 것 가리키기
3. Results 탭 → 첫 그래프(Brute Force 2.52 s, Held-Karp 7.03 s) → 두 번째 그래프(Tabu 빠르게 하락, SA 계속 개선, GA 정체) → Gap by problem size 그래프와 표(SA 1.20%) → Worst day 버튼 클릭 (a280: Tabu 4.81% vs SA 5.86%)

**한국어**
이제 라이브 데모를 보여드리겠습니다. 데모는 세 개의 탭으로 되어 있습니다. 첫 번째는 Compare routes입니다. 작은 지도부터 큰 지도 순서로 하나씩 눌러 보겠습니다. 14개 지점인 burma14에서는 정확 알고리즘인 Held-Karp가 1초도 안 걸려 최적 경로를 찾기 때문에 gap이 0입니다. 이제 berlin52를 누르면, 지점이 52개로 늘었을 뿐인데 정확 알고리즘 칸이 "실제로는 끝낼 수 없음"으로 바뀝니다. Held-Karp의 실행 시간은 지점 하나마다 약 2.2배씩 지수적으로 늘어나서, 52개 지점이면 수천 년이 걸리기 때문입니다. 그래서 이 크기부터는 단순 휴리스틱과 메타휴리스틱만 비교할 수 있습니다. 이 표는 지도마다 각 방법이 경로를 구하는 데 걸린 시간과, 그 경로가 최적 경로보다 얼마나 긴지(gap)를 보여줍니다. 예를 들어 kroA100에서 NN은 0.2밀리초 만에 끝나지만 30.66% 길고, SA는 5초가 걸리지만 평균 0.64%만 깁니다. 표 아래에서는 각 알고리즘이 실제로 만든 경로를 볼 수 있습니다. NN은 긴 이동과 교차가 많고, 2-opt는 교차는 없지만 돌아가는 구간이 남고, SA는 매끄러운 경로를 만듭니다. 두 번째는 Inside SA입니다. kroA100에서 SA를 5초 동안 실행한 과정을 재생합니다. 재생을 누르고 오른쪽 그래프를 보시면, 빨간 선이 SA가 현재 들고 있는 경로입니다. 처음에는 경로가 짧아지는 게 아니라 오히려 길어집니다. 온도가 높아서, 평균 간선 하나만큼 길어지는 변경도 약 37% 확률로 받아들이기 때문입니다. 이렇게 해서 2-opt가 멈추는 막다른 곳을 벗어납니다. 온도가 내려가면 수락 확률이 거의 0으로 떨어지고 경로가 안정되며, 파란 선인 최고 경로는 9.2%인 2-opt 선보다 훨씬 아래에서 끝납니다. 세 번째는 Results입니다. 첫 번째 그래프는 정확 알고리즘의 실행 시간을 로그 스케일로 보여줍니다. 브루트 포스는 11개 지점에서 이미 2.52초, Held-Karp는 20개 지점에서 7.03초입니다. 두 번째 그래프는 각 알고리즘을 5초 동안 한 번 실행한 예시입니다. 타부가 가장 빨리 떨어지고, SA는 끝까지 계속 개선되고, GA는 일찍 멈춥니다. 마지막 그래프는 문제 크기별 gap입니다. 왼쪽의 작은 지도부터 오른쪽의 큰 지도 순서로 읽고, 낮을수록 좋습니다. NN은 20~30% 근처에 머물고, 2-opt와 GA는 5~10% 정도, SA·타부·ACO는 몇 퍼센트 이내입니다. 아래 표에 정확한 평균이 있고, SA가 1.20%로 가장 낮습니다. Average를 Worst day로 바꾸면 가장 큰 지도에서 결과가 달라집니다. 타부의 최악 실행은 4.81%로 SA의 5.86%보다 좋습니다. 즉 평균은 SA가 가장 좋고, 가장 큰 지도에서 가장 예측 가능한 것은 타부입니다.

**English**
Now let me show our live demo. It has three tabs.
(Compare routes 탭 클릭) First, Compare routes. I will click through the maps from small to large.
(burma14 클릭) On burma14, with fourteen stops, the exact method, Held-Karp, finds the optimal route in a fraction of a second, so its gap is zero. (Exact 칸 0% 가리키기)
(berlin52 클릭) Now berlin52. With only fifty-two stops, the exact column says it can’t finish in practice. (Exact 칸 "Can't finish in practice" 가리키기) Held-Karp’s running time grows exponentially, about 2.2 times per extra stop, so fifty-two stops would take thousands of years. From here on, we can only compare the naive method and the metaheuristic. For each map, this table shows how long each one takes and how much longer its route is than the optimal tour.
(kroA100 클릭) For example, on kroA100, nearest neighbor takes 0.2 milliseconds but is 30.66 percent longer, (Naive 칸 가리키기) while SA takes five seconds and is only 0.64 percent longer on average. (Metaheuristic 칸 가리키기)
(아래 경로 지도로 스크롤) Below the table are the actual routes: nearest neighbor with long jumps and crossings, 2-opt with no crossings but some detours, and SA with a smooth loop.
(Inside SA 탭 클릭) Second, Inside SA. This replays one SA run on kroA100 for five seconds.
(Play 클릭) When I press play, watch the chart on the right. The red line is the current route. (빨간 선 가리키기) At first it gets longer, not shorter, because the temperature is high and SA accepts a change one average edge longer about 37 percent of the time. (수락 확률 37% 가리키기) That is how it escapes the dead end where 2-opt stops. As the temperature falls, the acceptance chance drops to almost zero, (수락 확률 ≈0% 가리키기) the route settles, and the best route, the blue line, ends well below the 2-opt line at 9.2 percent. (파란 선과 노란 2-opt 점선 가리키기)
(Results 탭 클릭) Third, Results.
(첫 번째 그래프 가리키기) The first chart is the exact-method runtime on a log scale: Brute Force reaches 2.52 seconds at only eleven stops, and Held-Karp 7.03 seconds at twenty.
(두 번째 그래프 가리키기) The second chart follows one example run of each algorithm for five seconds: Tabu drops fastest, SA keeps improving, and GA stalls early.
(아래 Gap by problem size 그래프로 스크롤) The last chart is the gap by problem size. Read it from small maps on the left to large maps on the right; lower is better. Nearest neighbor stays around twenty to thirty percent, 2-opt and GA land around five to ten, and SA, Tabu and ACO stay within a few percent.
(아래 표의 SA 행 가리키기) The table below gives the exact means, and SA has the lowest, 1.20 percent.
(Worst day 버튼 클릭) When I switch from Average to Worst day, the largest map tells a different story: Tabu’s worst run is 4.81 percent, better than SA’s 5.86. (a280 열의 Tabu와 SA 가리키기) So SA is best on average, and Tabu is the most predictable on the largest map.

---

## 24. Operations view & conclusion
발표: 정채원 · 약 5초

**한국어**
마지막으로, 이 결과가 실제 배송 운영에서 어떤 의미인지 보겠습니다.

**English**
Finally, let’s look at what these results mean for real delivery operations.

---

## 25. Best average vs most reliable
발표: 정채원 · 약 54초

**한국어**
이제 같은 실험을 운영 관점에서 보겠습니다. 실제로 배차 담당자는 하루에 한 번 계획을 돌리고 그 결과를 씁니다. 그래서 평균만큼 최악의 날도 중요합니다. 280개 지점에서 SA는 평균 3.59%로 가장 좋지만 결과가 흔들려서, 10번 중 최악은 5.86%였습니다. 타부는 평균이 4.13%로 조금 나쁘지만, 최악의 날도 4.81%였고 편차가 가장 작았습니다. 그래서 장기적으로 비용을 최소화하는 게 목표라면 SA를, 예를 들어 기사 근무시간을 보장해야 해서 매일 계획이 예측 가능해야 한다면 타부가 더 안전한 선택입니다. 실무에서는 SA를 몇 번 돌려서 가장 좋은 경로를 쓰는 방법도 있습니다.

**English**
Now we look at the same experiment from an operations point of view. In practice, a dispatcher runs the planner once a day and uses that result, so the worst day matters as much as the average. On the 280-stop map, SA has the best average, 3.59 percent, but its results swing: the worst of ten runs was 5.86 percent. Tabu’s average is a bit worse, 4.13 percent, but its worst day was only 4.81 percent, with by far the smallest spread. So if the goal is the lowest long-run cost, use SA; if each day’s plan must be predictable, for example to guarantee drivers’ working hours, Tabu is the safer choice. In practice you can also run SA a few times and keep the best route.

---

## 26. Exp 4 · Same trucks, 8–19% less driving
발표: 정채원 · 약 74초

**한국어**
실험 4는 트럭 여러 대를 다루면서 실제 물류에 한 걸음 더 다가갑니다. route first, cluster second라는 고전적인 방법을 썼습니다. 먼저 NN, 2-opt, SA로 큰 경로 하나를 만듭니다. 그다음 차고지에서 출발해 그 경로를 따라가다가 트럭이 가득 차면 돌려보냅니다. 모든 알고리즘을 같은 방식으로 나누기 때문에, 차이는 오직 처음 경로의 품질에서만 나옵니다. 차고지는 중앙에 하나, 배송지마다 소포 하나로 가정했습니다. 100개 지점 지도에서 20곳짜리 트럭 5대를 쓰면, SA 기반 계획이 NN 기반 계획보다 18% 덜 달립니다. 그림에서 NN 트럭들의 담당 구역은 서로 겹치고 지도를 가로지르는 반면, SA 트럭들은 각자 자기 구역을 맡습니다. 전체적으로 절감 폭은 8~19%였습니다. 10곳짜리 작은 트럭에서는 차고지 왕복이 거리 대부분을 차지해서 절감이 약 8%로 줄었습니다. 즉 트럭 크기 같은 운영 조건도 좋은 알고리즘의 가치에 영향을 줍니다.

**English**
Experiment 4 takes one step closer to real logistics, with several trucks. We use a classic method called route first, cluster second. First we build one big tour with NN, 2-opt or SA. Then, starting from the depot, we follow that tour and send a truck back whenever it is full. Every algorithm is split the same way, so any difference comes only from the quality of the first tour. We assume one depot at the center and one parcel per stop. With five trucks of twenty stops on the hundred-stop map, the SA-based plan drives 18 percent less than the NN-based plan. In the picture, the NN trucks’ territories overlap and cross the map, while the SA trucks each cover their own area. Overall, the saving was 8 to 19 percent. With small trucks of ten stops, the gain shrinks to about 8 percent, because trips back to the depot take up most of the distance. So operating conditions like truck size also shape how much a better algorithm is worth.

---

## 27. Which algorithm for which situation
발표: 정채원 · 약 63초

**한국어**
정리하면, 상황별로 이렇게 고르면 됩니다. 20개 지점 이하라면 Held-Karp를 쓰세요. 최적이고, 20개 지점에서 약 7초입니다. 수백 개 지점이고 평균 비용을 최소화하는 게 목표라면 SA입니다. 280개 지점에서 10초에 3.59%였습니다. 매일 비슷한 품질이 필요하다면 타부를 쓰세요. 280개 지점에서 최악의 날이 4.81%였습니다. 시간이 거의 없다면 2-opt가 0.05초에 경로를 주지만 최대 9% 정도 깁니다. NN 단독과 지역 탐색 없는 GA는 피해야 합니다. 한계도 있습니다. 실제 도로망이 아닌 벤치마크 지도를 썼고, 차고지 하나와 같은 크기의 소포를 가정했고, 시간은 노트북 한 대의 Python 기준입니다. 한 문장으로 말하면, 정확 알고리즘은 정답이지만 규모가 커지면 불가능하고, NN은 빠르지만 틀리며, 지역 탐색을 갖춘 메타휴리스틱은 몇 초 안에 최적의 몇 퍼센트 이내에 도달합니다.

**English**
To wrap up, here is which algorithm to use when. With twenty stops or fewer, use Held-Karp: it is optimal and takes about seven seconds at twenty stops. With hundreds of stops, if the goal is the lowest average cost, use SA: 3.59 percent on 280 stops in ten seconds. If the plan must be equally good every day, use Tabu: on 280 stops its worst day was 4.81 percent. If there is almost no time, 2-opt gives a route in 0.05 seconds, at up to nine percent longer. Avoid Nearest Neighbor alone and GA without local search. Our limits: we used benchmark maps, not road networks; one depot and equal parcels; and Python timings on one laptop. In one sentence: exact methods are right but impossible at scale, Nearest Neighbor is fast but wrong, and metaheuristics with local search get within a few percent in seconds.

---

## 28. Thank you for listening.
발표: 정채원 · 약 5초

**한국어**
들어주셔서 감사합니다. 질문 있으시면 편하게 해 주세요.

**English**
Thank you for listening. We are happy to take any questions.

---
