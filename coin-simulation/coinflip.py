import random
import matplotlib.pyplot as plt
import numpy as np
import scipy

POPULATION = 10000
INITIAL_MONEY = 100
ITERATIONS = 1000000
STAKE = 5

moneys = [INITIAL_MONEY] * POPULATION
ppl_w_money = list(range(POPULATION))

def simulate(population, initial_money, iterations, stake):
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

simulate(POPULATION, INITIAL_MONEY, ITERATIONS, STAKE)

# ----- Histogram -----

fig, axs = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")

axs[0].hist(moneys, bins=50, edgecolor="black", density=True)

# kde = scipy.stats.gaussian_kde(moneys)
# x = np.linspace(0, max(moneys), 500)
# y = kde(x)
# axs[0].plot(x, y, color='r')

axs[0].set_xlabel("Money ($)")
axs[0].set_ylabel("% of population")
axs[0].set_title("Wealth Distribution")

# ----- Lorenz Curve -----

wealth = np.sort(moneys)

x = np.linspace(0, 1, POPULATION + 1)
y = np.insert(np.cumsum(wealth) / np.sum(wealth), 0, 0)

axs[1].plot(x, x, "--", label="Perfect equality")
axs[1].plot(x, y, label="Lorenz curve")
axs[1].fill_between(x, x, y, alpha=0.2)

axs[1].set_xlabel("Cumulative population")
axs[1].set_ylabel("Cumulative wealth")
axs[1].set_title("Lorenz Curve")
axs[1].legend()

# ----- Gini over Time


plt.show()