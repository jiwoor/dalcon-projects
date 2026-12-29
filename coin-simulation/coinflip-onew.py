# Coinflip - All graphs in one figure

import random
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
from math import ceil

# ----- Constants - simulation environment -----
POPULATION = 100
INITIAL_MONEY = 100
ITERATIONS = 100
STAKE = 1
assert INITIAL_MONEY % STAKE == 0
GINI_CALC = 1
SNAP_CALC = 1

def gini(moneys):
    wealth = np.sort(moneys)
    n = len(wealth)

    return (2 * np.sum(np.arange(1, n + 1) * wealth)
            / (n * np.sum(wealth))) - (n + 1) / n

def simulate(population, initial_money, iterations, stake):
    moneys = [initial_money] * population
    ppl_w_money = list(range(population))
    ginis = [(0, 0)]
    death_times = [0]
    snapshots = {0: np.array(moneys)}

    for t in range(iterations):
        n = len(ppl_w_money)

        if n < 2:
            print("(almost) Everyone is broke!")
            break

        # Select two different people
        i, j = random.sample(range(n), 2)

        p1 = ppl_w_money[i]
        p2 = ppl_w_money[j]

        # Coin flip
        moneys[p1] += stake
        moneys[p2] -= stake

        # Remove broke players
        if moneys[p2] == 0:
            ppl_w_money[j] = ppl_w_money[-1]
            ppl_w_money.pop()
            death_times.append(t+1)

        if (t+1) % GINI_CALC == 0:
            ginis.append((t+1, gini(moneys)))

        if (t+1) % SNAP_CALC == 0:
            snapshots[t+1] = np.array(moneys)

    return moneys, ppl_w_money, ginis, death_times, snapshots

moneys, ppl_w_money, ginis, death_times, snapshots = simulate(
    POPULATION, INITIAL_MONEY, ITERATIONS, STAKE
)

# moneys = [i for i in moneys if i > 0] # Omits broke people

fig, axs = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")

# ----- Gini over Time -----
ax3 = axs[1,0]

t_list, gini_list = zip(*ginis)
ax3.plot(t_list, gini_list)
ax3.set_xlabel("Time")
ax3.set_ylabel("Gini coefficient")
ax3.set_title("Gini coefficient vs. time")

# ----- Alive over time -----
final_alive = len(ppl_w_money)
ax4 = axs[1,1]

times = death_times + [ITERATIONS]
alive = list(range(POPULATION, final_alive - 1, -1))
alive.append(final_alive)

ax4.step(times, alive, where="post")
ax4.set_xlim(0, ITERATIONS)
ax4.set_ylim(0, POPULATION + 1)
ax4.set_xlabel("Time")
ax4.set_ylabel("Alive population")
ax4.set_title("Population vs. time")

# ----- Histogram and Lorenz Curve over Time -----
ax5 = axs[0, 0]
ax6 = axs[0, 1]

snap_times = sorted(snapshots)

# Precalculate histogram bins
max_wealth = max(s.max() for s in snapshots.values())
bins = np.arange(0, max_wealth + 2 * STAKE, STAKE)

# Initial histogram
counts, _ = np.histogram(snapshots[snap_times[0]], bins=bins)

bars = ax5.bar(
    bins[:-1],
    counts,
    width=np.diff(bins),
    align="edge",
    edgecolor="black"
)

ax5.set_xlim(bins[0], bins[-1])
# ax5.set_yscale("log")
ax5.set_ylim(0, POPULATION)
ax5.set_xlabel("Wealth")
ax5.set_ylabel("# of people")
ax5.set_title("Wealth distribution")

hist_title = ax5.text(
    0.5, 0.95,
    "t = 0",
    transform=ax5.transAxes,
    ha="center",
    va="top",
    fontsize=12
)

# Initial Lorenz curve
x = np.linspace(0, 1, POPULATION + 1)

ax6.plot(x, x, "--", label="Perfect equality")

lorenz_line, = ax6.plot(
    x, x, label="Lorenz curve"
)

ax6.set_xlim(0, 1)
ax6.set_ylim(0, 1)
ax6.set_xlabel("Cumulative population")
ax6.set_ylabel("Cumulative wealth")
ax6.set_title("Lorenz Curve")
ax6.legend()

def update(frame):
    t = snap_times[frame]
    wealths = snapshots[t]

    # Update histogram
    counts, _ = np.histogram(wealths, bins=bins)

    for bar, count in zip(bars, counts):
        bar.set_height(count)

    hist_title.set_text(f"t = {t:,}")

    # Update Lorenz curve
    wealths = np.sort(wealths)

    y = np.insert(
        np.cumsum(wealths) / np.sum(wealths),
        0, 0
    )

    lorenz_line.set_ydata(y)

    return (*bars, lorenz_line, hist_title)

ani = FuncAnimation(
    fig,
    update,
    frames=len(snap_times),
    interval=33,
    repeat=True,
    blit=True
)

# ---- additional stats
print(f"Number of broke people: {POPULATION-final_alive}")
print(f"Richest: ${max(moneys):,}")

wealth = np.sort(moneys)
top10 = wealth[-int(POPULATION*0.1):]
share = np.sum(top10) / np.sum(wealth) * 100

print(f"Top 10% share: ${np.sum(top10):,} ({share:.2f}%)")
print(f"Gini: {gini(moneys):.6f}")

plt.show()