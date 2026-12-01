"""실험 A조 보고서 그래프 (6-1, 6-2, 6-3). A_*.csv를 읽어 results/figures/*.png 생성.
실행: results 폴더에서  python fig_A.py
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# 범주형 색: 고정 순서 (blue, orange, aqua, yellow, magenta)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SIZE, DPI = (6.5, 3.8), 200

plt.rcParams.update({
    "font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 9,
    "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TEXT, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False, "axes.titlesize": 10,
    "axes.titleweight": "bold",
})


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def fmt_int(v):
    return f"{v:,.0f}"


def bar_labels(ax, bars, texts, log=False):
    for b, t in zip(bars, texts):
        h = b.get_height()
        y = h * 1.15 if log else h
        ax.text(b.get_x() + b.get_width() / 2, y, t, ha="center", va="bottom",
                fontsize=7.5, color=TEXT)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=DPI)
    plt.close(fig)
    print("saved", name)


# ---------- 1. 전수 탐색 노드 수 ----------
rows = read("A_61a_fullsearch.csv")
agents = ["minimax", "alphabeta", "alphabeta+ordering"]
labels = {"minimax": "minimax", "alphabeta": "alphabeta", "alphabeta+ordering": "alphabeta + 수 순서"}
fig, ax = plt.subplots(figsize=SIZE)
ns = [3, 4]
w = 0.26
for i, ag in enumerate(agents):
    vals = [float(next(r for r in rows if int(r["n"]) == n and r["agent"] == ag)["nodes_result"]) for n in ns]
    xs = [k + (i - 1) * (w + 0.02) for k in range(len(ns))]
    bars = ax.bar(xs, vals, w, color=C[i], label=labels[ag], edgecolor="white", linewidth=1)
    bar_labels(ax, bars, [fmt_int(v) for v in vals], log=True)
ax.set_yscale("log")
ax.set_ylim(10, 4e7)
ax.set_xticks(range(len(ns)), [f"N={n} (pawn)" for n in ns])
ax.set_ylabel("노드 수 (result 호출, 로그 축)")
ax.set_title("6-1(a) 전수 탐색: 초기 국면 1회 탐색 노드 수 (루트 값 모두 동일)")
ax.legend(loc="upper left", ncols=3)
save(fig, "fig_6_1_fullsearch.png")

# ---------- 2. 수 순서 짝 비교 ----------
rows = read("A_61b_depth4_paired_positions.csv")
fig, ax = plt.subplots(figsize=SIZE)
groups = [(int(r["n"]), r["agent"]) for r in rows]
off = [float(r["nodes_off"]) for r in rows]
on = [float(r["nodes_on"]) for r in rows]
red = [float(r["node_reduction"]) for r in rows]
w = 0.36
x = list(range(len(rows)))
b1 = ax.bar([k - w / 2 - 0.01 for k in x], off, w, color=C[0], label="수 순서 끔", edgecolor="white", linewidth=1)
b2 = ax.bar([k + w / 2 + 0.01 for k in x], on, w, color=C[1], label="수 순서 켬", edgecolor="white", linewidth=1)
bar_labels(ax, b1, [fmt_int(v) for v in off])
bar_labels(ax, b2, [fmt_int(v) for v in on])
for k, (o, r) in enumerate(zip(off, red)):
    ax.text(k, o * 1.13, f"-{r:.0%}", ha="center", va="bottom", fontsize=8.5,
            fontweight="bold", color=TEXT)
ax.set_xticks(x, [f"N={n}\n{a}" for n, a in groups])
ax.set_ylim(0, max(off) * 1.3)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.set_ylabel("국면 100개 탐색 노드 합")
ax.set_title("6-1(b) 깊이 4 수 순서 효과 (같은 국면 100개, 굵은 글씨 = 노드 감소율)")
ax.legend(loc="upper left")
save(fig, "fig_6_1_ordering.png")

# ---------- 3. 판 크기 확장 ----------
base = read("A_62_random_baseline_bm.csv")
g62 = read("A_62_boardsize.csv")
ns = [4, 5, 6]
bm = [float(next(r for r in base if int(r["n"]) == n)["mean_branching"])
      ** float(next(r for r in base if int(r["n"]) == n)["mean_plies"]) for n in ns]
ev = [float(next(r for r in g62 if int(r["n"]) == n and r["agent"] == "alphabeta_eval")["nodes_per_move"]) for n in ns]
ad = [float(next(r for r in g62 if int(r["n"]) == n and r["agent"] == "alphabeta_adv")["nodes_per_move"]) for n in ns]
full = read("A_61a_fullsearch.csv")
mm4 = float(next(r for r in full if r["n"] == "4" and r["agent"] == "minimax")["nodes_result"])
ab4 = float(next(r for r in full if r["n"] == "4" and r["agent"] == "alphabeta")["nodes_result"])

fig, ax = plt.subplots(figsize=SIZE)
ax.plot(ns, bm, "-o", color=C[0], lw=2, ms=6, label="b^m 추정 (Random 기준, 전수 탐색 규모)")
ax.plot(ns, ev, "-s", color=C[1], lw=2, ms=6, label="깊이 4 alphabeta_eval 수당 노드")
ax.plot(ns, ad, "-^", color=C[2], lw=2, ms=6, label="깊이 4 alphabeta_adv 수당 노드")
ax.plot([4], [mm4], "D", color=C[3], ms=8, mec="white", mew=1.5, label="N=4 실측 minimax (전수)")
ax.plot([4], [ab4], "P", color=C[4], ms=9, mec="white", mew=1.5, label="N=4 실측 alphabeta (전수)")
for n, v in zip(ns, bm):
    ax.annotate(f"{v:.1e}", (n, v), textcoords="offset points", xytext=(-9, -3), ha="right", va="top", fontsize=7.5)
for n, v in zip(ns, ev):
    ax.annotate(f"{v:.0f}", (n, v), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=7.5)
for n, v in zip(ns, ad):
    ax.annotate(f"{v:.0f}", (n, v), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7.5)
ax.annotate(f"{mm4:,.0f}", (4, mm4), textcoords="offset points", xytext=(10, -3), fontsize=7.5)
ax.annotate(f"{ab4:,.0f}", (4, ab4), textcoords="offset points", xytext=(10, -3), fontsize=7.5)
ax.set_yscale("log")
ax.set_xticks(ns, [f"N={n}" for n in ns])
ax.set_xlim(3.5, 6.3)
ax.set_ylim(1, 1e22)
ax.set_ylabel("노드 수 (로그 축)")
ax.set_title("6-2 판 크기 확장: 전수 탐색 규모 vs 깊이 4 탐색 (pawn)")
ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_6_2_boardsize.png")

# ---------- 4. pawn vs cross ----------
rows = read("A_63_pawn_vs_cross.csv")
fig, axes = plt.subplots(1, 2, figsize=SIZE)
ns = [4, 5]
w = 0.36
for ax, key, ylabel, fmt in [(axes[0], "nodes_per_move", "수당 노드 수", lambda v: f"{v:,.0f}"),
                             (axes[1], "ms_per_move", "수당 시간 (ms)", lambda v: f"{v:.1f}")]:
    for i, rule in enumerate(["pawn", "cross"]):
        vals = [float(next(r for r in rows if int(r["n"]) == n and r["rule"] == rule)[key]) for n in ns]
        xs = [k + (i - 0.5) * (w + 0.02) for k in range(len(ns))]
        bars = ax.bar(xs, vals, w, color=C[i], label=rule, edgecolor="white", linewidth=1)
        bar_labels(ax, bars, [fmt(v) for v in vals])
    ax.set_xticks(range(len(ns)), [f"N={n}" for n in ns])
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.1)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
axes[0].set_title("수당 노드 수")
axes[1].set_title("수당 시간")
axes[0].legend(loc="upper left")
fig.suptitle("6-3 pawn vs cross (alphabeta_adv, 깊이 4, Random 상대 100판)", fontsize=10, fontweight="bold")
save(fig, "fig_6_3_rules.png")
