"""6-1(b) 깊이 제한(depth 4), N=5,6 pawn: alphabeta_eval / alphabeta_adv × ordering off/on.
(1) Random 상대 대국 N_GAMES판: 에이전트 자신의 노드 수·수당 시간 (대국 경로는 ordering에 따라 달라질 수 있음)
(2) 짝 비교: Random vs Random 대국에서 뽑은 같은 국면 집합에서 off/on 노드 수 합 비교 (경로 차이 제거)
"""
import os
import random
import time

from exp_A_common import RESULTS_DIR, env_info, play_series, write_csv
from pawnchess import Config, CountingGame, Game, RandomAgent
from pawnchess.agents import AlphaBetaAdvancedAgent, AlphaBetaEvalAgent

N_GAMES = int(os.environ.get("N_GAMES", "50"))
SUF = os.environ.get("OUT_SUFFIX", "")
DEPTH = 4
AGENT_SEED, OPP_SEED = 0, 1
N_POSITIONS = int(os.environ.get("N_POSITIONS", "100"))
CLASSES = {"alphabeta_eval": AlphaBetaEvalAgent, "alphabeta_adv": AlphaBetaAdvancedAgent}

rows = []
for n in (5, 6):
    cfg = Config(n=n, rule="pawn")
    for name, cls in CLASSES.items():
        for ordering in (False, True):
            r = play_series(cfg, lambda: cls(depth=DEPTH, seed=AGENT_SEED, ordering=ordering),
                            lambda: RandomAgent(OPP_SEED), N_GAMES)
            r["agent"] = name
            r["ordering"] = ordering
            rows.append(r)
            print({k: r[k] for k in ("n", "agent", "ordering", "games", "nodes_per_move", "ms_per_move", "win_rate")}, flush=True)
for r in rows:
    base = next(x for x in rows if x["n"] == r["n"] and x["agent"] == r["agent"] and not x["ordering"])
    r["node_reduction"] = 1 - r["nodes_per_move"] / base["nodes_per_move"]
    r["time_reduction"] = 1 - r["ms_per_move"] / base["ms_per_move"]
write_csv(f"{RESULTS_DIR}/A_61b_depth4_games{SUF}.csv", rows)


def sample_positions(cfg, k, seed=2024):
    g = Game(cfg)
    rng = random.Random(seed)
    pos = []
    while len(pos) < k:
        s = g.initial_state()
        while not g.is_terminal(s) and len(pos) < k:
            pos.append(s)
            s = g.result(s, rng.choice(g.actions(s)))
    return pos


prow = []
for n in (5, 6):
    cfg = Config(n=n, rule="pawn")
    positions = sample_positions(cfg, N_POSITIONS)
    for name, cls in CLASSES.items():
        res = {}
        for ordering in (False, True):
            cg = CountingGame(Game(cfg))
            agent = cls(depth=DEPTH, seed=AGENT_SEED, ordering=ordering)
            t0 = time.perf_counter()
            for s in positions:
                agent.choose_action(cg, s)
            res[ordering] = (cg.result_calls, time.perf_counter() - t0)
        prow.append({"n": n, "agent": name, "positions": len(positions),
                     "nodes_off": res[False][0], "nodes_on": res[True][0],
                     "node_reduction": 1 - res[True][0] / res[False][0],
                     "time_off_s": res[False][1], "time_on_s": res[True][1],
                     "time_reduction": 1 - res[True][1] / res[False][1]})
        print(prow[-1], flush=True)
write_csv(f"{RESULTS_DIR}/A_61b_depth4_paired_positions{SUF}.csv", prow)
print(env_info())
