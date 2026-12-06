
import csv
from pathlib import Path
from time import perf_counter
from statistics import mean, median, stdev

import matplotlib.pyplot as plt

from src.data_loader import load_candidates, get_all_opportunities
from src.greedy import (
    create_station_windows,
    find_available_opportunities,
    create_chromosome
)
from src.improved_greedy import (
    run_improved_greedy,
    calculate_score,
    validate_greedy_solution
)
from src.evaluator import trappist_schedule


def benchmark(repetitions=30):

    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)
    asteroid_ids = [int(asteroid_id) for asteroid_id in candidates.keys()]

    windows = create_station_windows()
    available = find_available_opportunities(
        windows,
        opportunities
    )

    for seed in range(100, 102):
      run_improved_greedy(
        available,
        candidate_count=5,
        seed=seed
      )

    evaluator = trappist_schedule(path="data/candidates.txt")

    results = []

    for seed in range(1, repetitions + 1):

        start = perf_counter()

        selected, totals = run_improved_greedy(
            available,
            candidate_count=5,
            seed=seed
        )

        end = perf_counter()

        execution_time = (end - start) * 1000
        fitness = calculate_score(totals)[0]

        # Validimi i zgjidhjes
        errors = validate_greedy_solution(selected, windows)

        chromosome = create_chromosome(
           selected,
           windows,
          asteroid_ids
        )
        evaluator_result = evaluator.fitness(chromosome)

        feasible = (
            evaluator_result[1] == 0
            and evaluator_result[2] == 0
            and evaluator_result[3] <= 0
            and evaluator_result[4] <= 0
        )

        if errors or not feasible:
            raise ValueError(f"Zgjidhja me seed {seed} nuk eshte valide!")

        results.append({
            "seed": seed,
            "selected": len(selected),
            "fitness": fitness,
            "time_ms": execution_time
        })

        print(
            f"Seed {seed:02d} | "
            f"Fitness: {fitness:.6f} | "
            f"Asteroide: {len(selected)} | "
            f"Koha: {execution_time:.4f} ms"
        )

    fitness_values = [r["fitness"] for r in results]
    times = [r["time_ms"] for r in results]

    results_dir = Path(__file__).resolve().parent / "results"
    results_dir.mkdir(exist_ok=True)

    # Ruajtja ne CSV
    csv_path = results_dir / "improved_greedy_benchmark.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Seed",
            "Selected Asteroids",
            "Fitness",
            "Time (ms)"
        ])

        for result in results:
            writer.writerow([
                result["seed"],
                result["selected"],
                result["fitness"],
                result["time_ms"]
            ])

    # Grafiku i fitness-it
    plt.figure(figsize=(10, 5))
    plt.plot(
        range(1, repetitions + 1),
        fitness_values,
        marker="o"
    )
    plt.xlabel("Execution")
    plt.ylabel("Fitness")
    plt.title("Improved Greedy - Fitness per Execution")
    plt.xticks(range(1, repetitions + 1))
    plt.grid(True)
    plt.tight_layout()

    graph_path = results_dir / "improved_greedy_fitness.png"
    plt.savefig(graph_path, dpi=300)
    plt.close()

    print("\n========== IMPROVED GREEDY BENCHMARK ==========")
    print("Ekzekutime:", repetitions)
    print("Asteroide te caktuar:", results[0]["selected"])

    print(f"Fitness me i mire: {max(fitness_values):.6f}")
    print(f"Fitness mesatar:   {mean(fitness_values):.6f}")
    print(f"Fitness me i dobet: {min(fitness_values):.6f}")

    print(f"\nKoha mesatare:     {mean(times):.4f} ms")
    print(f"Mediana:           {median(times):.4f} ms")
    print(f"Minimumi:          {min(times):.4f} ms")
    print(f"Maksimumi:         {max(times):.4f} ms")
    print(f"Devijimi standard: {stdev(times):.4f} ms")

    print("\nCSV:", csv_path)
    print("Grafiku:", graph_path)


if __name__ == "__main__":
    benchmark()
