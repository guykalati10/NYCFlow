import os

import matplotlib.pyplot as plt


def plot_fitness_progress(fitness_history: list[float]) -> None:
    os.makedirs("output", exist_ok=True)

    generations = range(1, len(fitness_history) + 1)

    plt.figure(figsize=(9, 5))
    plt.plot(generations, fitness_history)
    plt.title("NYCFlow GA Fitness Progress")
    plt.xlabel("Generation")
    plt.ylabel("Best Fitness")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("output/fitness_progress.png")
    plt.show(block=False)
    plt.pause(0.001)
