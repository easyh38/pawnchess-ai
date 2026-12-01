"""6-1(a) 전수 탐색: N=3,4 pawn, 초기 국면 1회 탐색 (minimax / alphabeta / alphabeta+ordering).
노드 = choose_action 한 번 동안의 result() 호출 수. 루트 값은 별도(카운트 밖) 호출로 계산.
"""
import time

from exp_A_common import RESULTS_DIR, env_info, write_csv
from pawnchess import Config, CountingGame, Game
from pawnchess.agents import AlphaBetaAgent, MinimaxAgent

SEED = 0
INF = float("inf")


def root_value(agent, game, s):
    me = game.to_move(s)
    if isinstance(agent, MinimaxAgent):
        return agent.minimax(game, s, me)
    return agent.alphabeta(game, s, me, -INF, INF)


rows = []
for n in (3, 4):
    cfg = Config(n=n, rule="pawn")
    for label, make in [("minimax", lambda: MinimaxAgent(seed=SEED)),
                        ("alphabeta", lambda: AlphaBetaAgent(seed=SEED)),
                        ("alphabeta+ordering", lambda: AlphaBetaAgent(seed=SEED, ordering=True))]:
        agent = make()
        cg = CountingGame(Game(cfg))
        s = cg.initial_state()
        t0 = time.perf_counter()
        move = agent.choose_action(cg, s)
        dt = time.perf_counter() - t0
        nodes, acts = cg.result_calls, cg.actions_calls
        val = root_value(make(), Game(cfg), s)
        rows.append({"n": n, "agent": label, "nodes_result": nodes, "actions_calls": acts,
                     "time_s": dt, "root_value_white": val, "chosen_move": str(move)})
        print(rows[-1], flush=True)

# 감소율 (minimax 대비)
for r in rows:
    base = next(x for x in rows if x["n"] == r["n"] and x["agent"] == "minimax")
    r["reduction_vs_minimax"] = 1 - r["nodes_result"] / base["nodes_result"]

write_csv(f"{RESULTS_DIR}/A_61a_fullsearch.csv", rows)
print(env_info())
