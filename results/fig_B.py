"""실험 B조 보고서 그래프 (6-4, 6-5). B_*.csv를 읽어 results/figures/*.png 생성 (fig_A.py와 같은 스타일).
실행: results 폴더에서  python fig_B.py
※ 6-4는 승률과 시간을 한 그래프의 두 y축(이중 축)에 겹치지 않고, 같은 x축(depth)을 공유하는 좌우 2개 패널로 그렸다.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, PercentFormatter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT, TEXT2, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#ececec"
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


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=DPI)
    plt.close(fig)
    print("saved", name)


# ---------- 5. 깊이별 성능 (vs adv_d4) ----------
rows = [r for r in read("B_64_depth.csv") if r["opponent"] == "adv_d4"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=SIZE)
ax1.axhspan(0.40, 0.60, color=BAND, zorder=0, label="50% ±10%p (100판 오차 범위)")
ax1.axhline(0.5, color="#999999", lw=1, ls="--", zorder=1)
markers = {5: "o", 6: "s"}
all_depths = sorted({int(r["depth"]) for r in rows})
for i, n in enumerate((5, 6)):
    rs = sorted((r for r in rows if int(r["N"]) == n), key=lambda r: int(r["depth"]))
    d = [int(r["depth"]) for r in rs]
    wr = [float(r["a_win_rate"]) for r in rs]
    ms = [float(r["ms_per_move_a"]) for r in rs]
    ax1.plot(d, wr, "-" + markers[n], color=C[i], lw=2, ms=6, label=f"N={n}", zorder=3)
    ax2.plot(d, ms, "-" + markers[n], color=C[i], lw=2, ms=6, label=f"N={n}", zorder=3)
    dy = 7 if n == 5 else -13
    for x, y in zip(d, wr):
        ax1.annotate(f"{y:.0%}", (x, y), textcoords="offset points", xytext=(0, dy), ha="center", fontsize=7.5)
    for x, y in zip(d, ms):   # N=5는 오른쪽 아래, N=6은 왼쪽 위에 표기 (겹침 방지)
        off, ha = ((7, -11), "left") if n == 5 else ((-7, 3), "right")
        ax2.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=off, ha=ha, fontsize=7.5)
ax1.set_ylim(0, 1)
ax1.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax1.set_ylabel("vs adv_d4 승률")
ax1.set_title("승률 (d=4는 자기대국)")
ax1.legend(loc="upper left", fontsize=7.5)
ax2.set_yscale("log")
ax2.set_ylim(0.5, 200)
ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
ax2.set_ylabel("수당 시간 (ms, 로그 축)")
ax2.set_title("수당 시간")
ax2.legend(loc="upper left", fontsize=7.5)
for ax in (ax1, ax2):
    ax.set_xticks(all_depths)
    ax.set_xlabel("탐색 깊이 depth")
    ax.set_xlim(min(all_depths) - 0.6, max(all_depths) + 0.5)
fig.suptitle("6-4 깊이별 성능: alphabeta_adv(depth d) vs alphabeta_adv(depth 4), 각 100판",
             fontsize=10, fontweight="bold")
save(fig, "fig_6_4_depth.png")

# ---------- 6. 가중치 변형 ----------
rows = read("B_65b_weights.csv")
names = {
    "default(자기대국)": "기본 (자기대국)",
    "material=0": "material = 0",
    "advance=0": "advance = 0",
    "frontier=0": "frontier = 0",
    "passed=0": "passed = 0",
    "mobility=0": "mobility = 0",
    "frontier0.35,mobility0": "강화안 1: frontier 0.35, mobility 0",
    "passed0.25,mobility0": "강화안 2: passed 0.25, mobility 0",
    "material0.40,mobility0": "강화안 3: material 0.40, mobility 0",
}
labels = [names.get(r["variant"], r["variant"]) for r in rows]
wr = [float(r["a_win_rate"]) for r in rows]
fig, ax = plt.subplots(figsize=SIZE)
y = list(range(len(rows)))[::-1]
ax.axvspan(0.43, 0.58, color=BAND, zorder=0)
ax.axvline(0.5, color="#999999", lw=1, ls="--", zorder=1)
colors = ["#9c9c9c" if r["variant"].startswith("default") else C[0] for r in rows]
bars = ax.barh(y, wr, 0.62, color=colors, edgecolor="white", linewidth=1, zorder=2)
for b, v in zip(bars, wr):
    ax.text(v + 0.008, b.get_y() + b.get_height() / 2, f"{v:.0%}", va="center", fontsize=8, color=TEXT)
ax.set_yticks(y, labels)
ax.set_xlim(0, 0.75)
ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.grid(axis="x", color=GRID)
ax.grid(axis="y", visible=False)
ax.set_xlabel("vs 기본 alphabeta_adv 승률 (N=5, depth 4, 100판)")
ax.set_title("6-5 평가 함수 가중치 변형별 승률")
ax.set_ylim(-0.6, len(rows) - 0.1)
ax.text(0.505, len(rows) - 0.3, "자기대국 기준선 범위 43~58%", fontsize=7.5, color=TEXT2, va="center", ha="center", bbox=dict(facecolor=BAND, edgecolor="none", pad=1.5), zorder=4)
save(fig, "fig_6_5_weights.png")
