"""6-2 판 크기 확장 (N=4,5,6 pawn) + 6-3 pawn vs cross (N=4,5).
에이전트: alphabeta_eval / alphabeta_adv, depth 4, ordering 끔, 상대 RandomAgent(1), 각 N_GAMES판.
b(분기 계수)·m(대국 길이): 이 대국들에서 실제 등장한 국면 기준 + Random vs Random 1000판 기준 둘 다 기록.
"""
from exp_A_common import RESULTS_DIR, env_info, play_series, random_baseline, write_csv
from pawnchess import Config, RandomAgent
from pawnchess.agents import AlphaBetaAdvancedAgent, AlphaBetaEvalAgent

import os
N_GAMES = int(os.environ.get("N_GAMES", "100"))
SUF = os.environ.get("OUT_SUFFIX", "")
DEPTH = 4
AGENT_SEED, OPP_SEED = 0, 1
CLASSES = {"alphabeta_eval": AlphaBetaEvalAgent, "alphabeta_adv": AlphaBetaAdvancedAgent}

# ---- 6-2 ----
rows62, base62 = [], []
for n in (4, 5, 6):
    cfg = Config(n=n, rule="pawn")
    base62.append(random_baseline(cfg))
    print(base62[-1], flush=True)
    for name, cls in CLASSES.items():
        r = play_series(cfg, lambda: cls(depth=DEPTH, seed=AGENT_SEED),
                        lambda: RandomAgent(OPP_SEED), N_GAMES)
        r["agent"] = name
        rows62.append(r)
        print({k: r[k] for k in ("n", "agent", "games", "win_rate_white", "win_rate_black",
                                 "nodes_per_move", "ms_per_move", "mean_plies", "mean_branching")}, flush=True)
write_csv(f"{RESULTS_DIR}/A_62_boardsize{SUF}.csv", rows62)
write_csv(f"{RESULTS_DIR}/A_62_random_baseline_bm{SUF}.csv", base62)

# ---- 6-3 ----
rows63, base63 = [], []
for n in (4, 5):
    for rule in ("pawn", "cross"):
        cfg = Config(n=n, rule=rule)
        b = random_baseline(cfg)
        b["max_plies"] = cfg.effective_max_plies
        base63.append(b)
        print(b, flush=True)
        r = play_series(cfg, lambda: AlphaBetaAdvancedAgent(depth=DEPTH, seed=AGENT_SEED),
                        lambda: RandomAgent(OPP_SEED), N_GAMES)
        r["agent"] = "alphabeta_adv"
        r["max_plies"] = cfg.effective_max_plies
        rows63.append(r)
        print({k: r[k] for k in ("n", "rule", "games", "win_rate_white", "win_rate_black",
                                 "nodes_per_move", "ms_per_move", "mean_plies", "mean_branching")}, flush=True)
write_csv(f"{RESULTS_DIR}/A_63_pawn_vs_cross{SUF}.csv", rows63)
write_csv(f"{RESULTS_DIR}/A_63_random_baseline_bm{SUF}.csv", base63)
print(env_info())
