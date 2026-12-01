"""실험 A조 공통 도구 (6-1, 6-2, 6-3).

- PerAgentCounter: 에이전트를 감싸, 그 에이전트가 choose_action 안에서 부른
  actions/result 호출만 따로 센다 (상대·대국 진행분 제외 → 순수 탐색 노드 수).
- play_series: 색을 교대로 바꾸며 n판을 두고, 색깔별 승패, 수당 시간·노드,
  대국 길이(m), 실제 등장 국면의 합법 수(b)를 모은다.
노드 수 = result() 호출 횟수 (README 3-6과 같은 정의). actions 호출 수도 함께 기록.
"""
import os
import platform
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from pawnchess import BLACK, WHITE, CountingGame, Game  # noqa: E402

RESULTS_DIR = os.path.dirname(os.path.abspath(__file__))


def env_info() -> str:
    return f"{platform.processor() or platform.machine()} | Python {platform.python_version()} | {platform.system()} {platform.release()}"


class PerAgentCounter:
    def __init__(self, agent):
        self.agent = agent
        self.name = getattr(agent, "name", type(agent).__name__)
        self.move_nodes: list[int] = []     # 수마다 result 호출 수
        self.move_actions: list[int] = []   # 수마다 actions 호출 수
        self.move_times: list[float] = []

    def choose_action(self, game, state):
        cg = CountingGame(game)
        t0 = time.perf_counter()
        a = self.agent.choose_action(cg, state)
        self.move_times.append(time.perf_counter() - t0)
        self.move_nodes.append(cg.result_calls)
        self.move_actions.append(cg.actions_calls)
        return a


def play_one(game, white, black):
    """한 판. (winner, plies, 각 국면의 합법 수 목록) 반환."""
    agents = {WHITE: white, BLACK: black}
    s = game.initial_state()
    branching = []
    plies = 0
    while not game.is_terminal(s):
        branching.append(len(game.actions(s)))
        a = agents[game.to_move(s)].choose_action(game, s)
        s = game.result(s, a)
        plies += 1
    return s.winner, plies, branching


def play_series(config, make_agent, make_opp, n_games, time_budget=None):
    """A(make_agent) vs 상대(make_opp) n판, 짝수 판 A=백 / 홀수 판 A=흑.
    time_budget(초)을 넘으면 그 시점까지(짝수 판 단위) 끊고 실제 판 수를 기록한다."""
    game = Game(config)
    A = PerAgentCounter(make_agent())
    B = make_opp()
    res = {"white": [0, 0, 0], "black": [0, 0, 0]}   # A 관점 [승, 패, 무]
    plies_list, branching = [], []
    t_start = time.perf_counter()
    played = 0
    for i in range(n_games):
        a_white = i % 2 == 0
        w, b = (A, B) if a_white else (B, A)
        winner, plies, br = play_one(game, w, b)
        played += 1
        plies_list.append(plies)
        branching.extend(br)
        slot = res["white" if a_white else "black"]
        a_color = WHITE if a_white else BLACK
        if winner == 0:
            slot[2] += 1
        elif winner == a_color:
            slot[0] += 1
        else:
            slot[1] += 1
        if time_budget and played % 2 == 0 and time.perf_counter() - t_start > time_budget:
            break
    wall = time.perf_counter() - t_start
    nodes = A.move_nodes
    return {
        "n": config.n, "rule": config.rule, "agent": A.name,
        "games": played, "games_requested": n_games,
        "white_w": res["white"][0], "white_l": res["white"][1], "white_d": res["white"][2],
        "black_w": res["black"][0], "black_l": res["black"][1], "black_d": res["black"][2],
        "win_rate": (res["white"][0] + res["black"][0]) / played,
        "win_rate_white": res["white"][0] / max(1, sum(res["white"])),
        "win_rate_black": res["black"][0] / max(1, sum(res["black"])),
        "moves": len(nodes),
        "nodes_total": sum(nodes),
        "nodes_per_move": sum(nodes) / max(1, len(nodes)),
        "nodes_per_move_max": max(nodes) if nodes else 0,
        "actions_per_move": sum(A.move_actions) / max(1, len(nodes)),
        "ms_per_move": 1e3 * sum(A.move_times) / max(1, len(nodes)),
        "ms_per_move_max": 1e3 * max(A.move_times) if nodes else 0.0,
        "mean_plies": statistics.mean(plies_list),
        "mean_branching": statistics.mean(branching) if branching else 0.0,
        "wall_s": wall,
    }


def random_baseline(config, n_games=1000, seed=12345):
    """Random vs Random으로 본 평균 합법 수(b)와 평균 대국 길이(m) — 에이전트 영향 없는 기준값."""
    from pawnchess import RandomAgent
    game = Game(config)
    w, b = RandomAgent(seed), RandomAgent(seed + 1)
    plies_list, branching = [], []
    for _ in range(n_games):
        _, plies, br = play_one(game, w, b)
        plies_list.append(plies)
        branching.extend(br)
    return {"n": config.n, "rule": config.rule, "games": n_games,
            "mean_plies": statistics.mean(plies_list),
            "mean_branching": statistics.mean(branching),
            "root_branching": len(game.actions(game.initial_state()))}


def write_csv(path, rows):
    import csv
    if not rows:
        return
    keys = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
