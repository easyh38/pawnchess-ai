"""6-6 리그전: random, bfs, alphabeta_eval, alphabeta_adv(depth 4), N=5 pawn, 쌍마다 100판 색깔 교대."""
import itertools
from exp_B_common import Config, run_pair, write_csv, log
from pawnchess import RandomAgent
from pawnchess.agents import AlphaBetaAdvancedAgent, AlphaBetaEvalAgent, BfsAgent

import os
N_GAMES = int(os.environ.get("N_GAMES", "100"))
SUF = os.environ.get("OUT_SUFFIX", "")
cfg = Config(n=5, rule="pawn")
AG = {"random": lambda sd: RandomAgent(sd),
      "bfs": lambda sd: BfsAgent(seed=sd),
      "alphabeta_eval": lambda sd: AlphaBetaEvalAgent(depth=4, seed=sd),
      "alphabeta_adv": lambda sd: AlphaBetaAdvancedAgent(depth=4, seed=sd)}
rows, allgames = [], []
for j, (a, b) in enumerate(itertools.combinations(AG, 2)):
    s, games = run_pair(cfg, AG[a], AG[b], N_GAMES, seed_base=700 + 10 * j)
    s = {"A": a, "B": b, "distinct_games": len({g["moves"] for g in games}), **s}
    rows.append(s)
    for g in games:
        allgames.append({"A": a, "B": b, **g})
    log(f"{a} vs {b}: A win {s['a_win_rate']:.2f} (A白 {s["a_white_w"]}/{N_GAMES//2}, A黑 {s["a_black_w"]}/{N_GAMES//2}) "
        f"ms A {s['ms_per_move_a']:.2f} B {s['ms_per_move_b']:.2f}, distinct {s['distinct_games']}")
write_csv(f"B_66_league{SUF}.csv", rows)
write_csv(f"B_66_games{SUF}.csv", allgames)
