# Coin Flip
import random
import matplotlib.pyplot as plt

def setup(ppl: int, money):
    return [money] * ppl

def coinflip(players, a, b, money):
    players[a] += money
    players[b] -= money


pop = setup(100, 100)

for i in range(1000000):
    ppl_w_money = [idx for idx, balance in enumerate(pop) if balance > 0]

    if len(ppl_w_money) < 2:
        break
    p1, p2 = random.sample(ppl_w_money, 2)
    coinflip(pop, p1, p2, 1)

pop_sort = sorted(pop)
print(pop_sort)

plt.figure(figsize=(10, 5))
plt.bar(range(len(pop_sort)), pop_sort, color='steelblue')
plt.title("Test Graph")
plt.xlabel("Person #")
plt.ylabel("Money")
plt.grid(axis='y', linestyle="--", alpha=0.7)
plt.tight_layout()
plt.show()
