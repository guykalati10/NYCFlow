import os

import matplotlib.pyplot as plt


def plot_fitness_progress(fitness_history: list[float]) -> None:
    os.makedirs("output", exist_ok=True)

    generations = range(1, len(fitness_history) + 1)
    final_fitness = fitness_history[-1] if fitness_history else 0

    plt.figure(figsize=(10, 6))
    plt.plot(
        generations,
        fitness_history,
        marker="o",
        markersize=3,
        linewidth=1.8,
    )
    plt.title(f"NYCFlow GA Fitness Progress - Final: {final_fitness:.2f}")
    plt.xlabel("Generation")
    plt.ylabel("Best Fitness")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig("output/fitness_progress.png")
    plt.show(block=False)
    plt.pause(0.001)
