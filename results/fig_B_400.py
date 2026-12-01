"""6-5(b) 가중치 변형 400판 재실험 그래프 (fig_B.py와 같은 스타일).
입력: B_65b_weights_400.csv (400판), B_65b_weights.csv (100판, 비교용 회색 ◇)
출력: figures/fig_6_5_weights_400.png
실행: results 폴더에서  python fig_B_400.py
"""
import csv
import os
from decimal import ROUND_HALF_UP, Decimal

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT, TEXT2, GRID, BASE_GRAY, DOT_GRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c", "#7a7a7a"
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


def key(variant):  # 100판/400판 CSV의 기준선 이름 차이 통일
    return "default" if variant.startswith("default") else variant


names = {
    "default": "기본 (자기대국)",
    "material=0": "material = 0",
    "advance=0": "advance = 0",
    "frontier=0": "frontier = 0",
    "passed=0": "passed = 0",
    "mobility=0": "mobility = 0",
    "frontier0.35,mobility0": "강화안 1: frontier 0.35, mobility 0",
    "passed0.25,mobility0": "강화안 2: passed 0.25, mobility 0",
    "material0.40,mobility0": "강화안 3: material 0.40, mobility 0",
}

rows = read("B_65b_weights_400.csv")
old = {key(r["variant"]): float(r["a_win_rate"]) for r in read("B_65b_weights.csv")}

labels, wr, ci, colors, wr100, pct = [], [], [], [], [], []
for r in rows:
    k = key(r["variant"])
    labels.append(names.get(k, r["variant"]))
    wr.append(float(r["a_win_rate"]))
    # 라벨: 승수/판수를 Decimal로 사사오입(ROUND_HALF_UP) 소수 한 자리 (예: 165/400 = 41.25 -> 41.3%)
    pct.append((Decimal(int(r["a_wins"]) * 100) / Decimal(int(r["n_games"]))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    ci.append(float(r["ci95_halfwidth"]))
    wr100.append(old.get(k))
    if k == "default":
        colors.append(BASE_GRAY)
    elif r["holm_significant"] == "1":
        colors.append(C[1])
    else:
        colors.append(C[0])

fig, ax = plt.subplots(figsize=SIZE)
y = list(range(len(rows)))[::-1]
ax.axvline(0.5, color="#999999", lw=1, ls="--", zorder=1)
bars = ax.barh(y, wr, 0.62, color=colors, edgecolor="white", linewidth=1, zorder=2)
ax.errorbar(wr, y, xerr=ci, fmt="none", ecolor=TEXT, elinewidth=1, capsize=2.5, zorder=3)
ax.scatter([v for v in wr100 if v is not None], [yy for yy, v in zip(y, wr100) if v is not None],
           marker="D", s=24, facecolor="white", edgecolor="#555555", linewidth=1.2, zorder=4)
for b, v, e, o, pc in zip(bars, wr, ci, wr100, pct):   # 값 라벨은 오차 막대·100판 점보다 오른쪽에
    ax.text(max(v + e, o or 0) + 0.015, b.get_y() + b.get_height() / 2, f"{pc}%", va="center", fontsize=8, color=TEXT, zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
ax.set_yticks(y, labels)
ax.set_xlim(0, 0.75)
ax.set_ylim(-0.6, len(rows) - 0.4)
ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.grid(axis="x", color=GRID)
ax.grid(axis="y", visible=False)
ax.set_xlabel("vs 기본 alphabeta_adv 승률 (오차 막대: 95% CI)")
ax.set_title("6-5 평가 함수 가중치 변형별 승률 (vs 기본형, N=5, depth 4, 400판)", loc="right")
handles = [
    Patch(color=C[0], label="400판 승률"),
    Patch(color=C[1], label="Holm 보정 후 유의"),
    Patch(color=BASE_GRAY, label="기준선 (자기대국)"),
    Line2D([], [], marker="D", ls="none", mfc="white", mec="#555555", mew=1.2, ms=5, label="100판 승률 (참고)"),
]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.35, -0.16), ncols=4, fontsize=7.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_6_5_weights_400.png"), dpi=DPI)
print("saved fig_6_5_weights_400.png")
