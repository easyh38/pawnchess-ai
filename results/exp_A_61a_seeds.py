"""6-1(a) 보조: 루트 수 섞기(seed)에 따른 alphabeta / alphabeta+ordering 노드 수 변동 (N=3,4 pawn, seed 0~19)."""
import statistics
from exp_A_common import RESULTS_DIR, write_csv
from pawnchess import Config, CountingGame, Game
from pawnchess.agents import AlphaBetaAgent

rows = []
for n in (3, 4):
    for ordering in (False, True):
        vals = []
        for seed in range(20):
            cg = CountingGame(Game(Config(n=n, rule="pawn")))
            AlphaBetaAgent(seed=seed, ordering=ordering).choose_action(cg, cg.initial_state())
            vals.append(cg.result_calls)
        rows.append({"n": n, "agent": "alphabeta+ordering" if ordering else "alphabeta", "seeds": 20,
                     "nodes_min": min(vals), "nodes_mean": statistics.mean(vals), "nodes_max": max(vals)})
        print(rows[-1])
write_csv(f"{RESULTS_DIR}/A_61a_seed_variation.csv", rows)
