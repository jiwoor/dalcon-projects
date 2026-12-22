import random
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
import scipy
import statistics

# ----- Constants - simulation environment -----
POPULATION = 10000
INITIAL_MONEY = 100
ITERATIONS = 1000000
STAKE = 5
GINI_CALC = 1000
SNAP_CALC = 5000

moneys = []
ppl_w_money = []
ginis = []
death_times = [0]
snapshots = {}

def gini(moneys):
    wealth = np.sort(moneys)
    n = len(wealth)

    return (2 * np.sum(np.arange(1, n + 1) * wealth)
            / (n * np.sum(wealth))) - (n + 1) / n

def simulate(population, initial_money, iterations, stake):
    global moneys
    global ppl_w_money
    moneys = [initial_money] * population
    ppl_w_money = list(range(population))
    snapshots[0] = moneys.copy()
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
            death_times.append(t)

        if t % GINI_CALC == 0:
            ginis.append((t, gini(moneys)))
            if t % SNAP_CALC == 0:
                snapshots[t] = moneys.copy()

simulate(POPULATION, INITIAL_MONEY, ITERATIONS, STAKE)

# moneys = [i for i in moneys if i > 0] # Omits broke people

fig, axs = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")


# ----- Histogram -----
ax1 = axs[0,0]
ax1.hist(moneys, bins=25, edgecolor="black", density=False)

# # distribution curve
# kde = scipy.stats.gaussian_kde(moneys)
# x = np.linspace(0, max(moneys), 500)
# y = kde(x)
# ax1.plot(x, y, color='r')

ax1.set_xlabel("Money ($)")
ax1.set_ylabel("# of people")
ax1.set_title("Wealth distribution")

# ----- Lorenz Curve -----
ax2 = axs[0,1]
wealth = np.sort(moneys)

x = np.linspace(0, 1, len(moneys) + 1)
y = np.insert(np.cumsum(wealth) / np.sum(wealth), 0, 0)

ax2.plot(x, x, "--", label="Perfect equality")
ax2.plot(x, y, label="Lorenz curve")
ax2.fill_between(x, x, y, alpha=0.2)

ax2.set_xlabel("Cumulative population")
ax2.set_ylabel("Cumulative wealth")
ax2.set_title("Lorenz Curve")
ax2.legend()

# ----- Gini over Time -----
ax3 = axs[1,0]

t_list, gini_list = zip(*ginis)
ax3.plot(t_list, gini_list)
ax3.set_xlabel("Time")
ax3.set_ylabel("Gini coefficient")
ax3.set_title("Gini coefficient vs. time")

# ----- Alive over time -----
final_alive = POPULATION-len(death_times)
ax4 = axs[1,1]
ax4.plot(death_times, range(POPULATION, final_alive, -1))
ax4.set_xlabel("Time")
ax4.set_ylabel("Alive population")
ax4.set_title("Population vs. time")

fig2, axs2 = plt.subplots(1, 2, figsize=(12, 4), layout="constrained")

# ----- Histogram over Time
ax5 = axs2[0]
ax6 = axs2[1]
snap_times = list(snapshots.keys())
def update(frame):
    ax5.clear()
    t = snap_times[frame]
    wealths = snapshots[t]
    ax5.hist(wealths, bins=np.arange(0, 800, 25), edgecolor='black')
    ax5.set_ylim(0, POPULATION)
    ax5.set_xlabel("Wealth")
    ax5.set_ylabel("# of people")
    ax5.set_title(f"t = {t:,}")

    ax6.clear()
    wealths = np.sort(wealths)
    x = np.linspace(0, 1, len(wealths) + 1)
    y = np.insert(np.cumsum(wealths) / np.sum(wealths), 0, 0)
    ax6.plot(x, x, "--", label="Perfect equality")
    ax6.plot(x, y, label="Lorenz curve")
    ax6.fill_between(x, x, y, alpha=0.2)
    ax6.set_xlabel("Cumulative population")
    ax6.set_ylabel("Cumulative wealth")
    ax6.set_title("Lorenz Curve")
    ax6.legend()
        

ani = FuncAnimation(fig2, update, frames=len(snap_times), interval=16, repeat=True)


# ---- additional stats
print(f"Number of broke people: {POPULATION-final_alive+1}")
print(f"Richest: {max(moneys)}")
plt.show()