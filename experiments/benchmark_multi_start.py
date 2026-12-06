
import time
import pandas as pd

from src.data_loader import load_candidates, get_all_opportunities
from src.greedy import (
    create_station_windows,
    find_available_opportunities,
    validate_greedy_solution,
    create_chromosome
)
from src.multi_start_greedy import run_multi_start
from src.evaluator import trappist_schedule


def main():
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)
    asteroid_ids = [int(asteroid_id) for asteroid_id in candidates.keys()]

    windows = create_station_windows()
    available = find_available_opportunities(
        windows,
        opportunities
    )

    evaluator = trappist_schedule(path="data/candidates.txt")

    results = []

    # Bejme 5 eksperimente te plota
    for execution in range(1, 6):

        start = time.perf_counter()

        selected, totals, fitness, seed = run_multi_start(
            available,
            repetitions=30,
            candidate_count=5
        )

        end = time.perf_counter()
        execution_time = (end - start) * 1000

        errors = validate_greedy_solution(selected, windows)

        if errors:
            print("Gabim ne validim:", errors)
            return

        chromosome = create_chromosome(selected, windows, asteroid_ids)

        evaluator_result = evaluator.fitness(chromosome)

        feasible = (
            evaluator_result[1] == 0
            and evaluator_result[2] == 0
            and evaluator_result[3] <= 0
            and evaluator_result[4] <= 0
        )

        if not feasible:
            print("ESA Evaluator zbuloi kufizime te paplotesuara!")
            print("Rezultati i evaluator:", evaluator_result)
            return
      

        results.append({
            "Execution": execution,
            "Selected Asteroids": len(selected),
            "Fitness": fitness,
            "Best Seed": seed,
            "Time (ms)": execution_time
        })

        print(
            f"Ekzekutimi {execution} | "
            f"Fitness: {fitness:.6f} | "
            f"Koha: {execution_time:.2f} ms"
        )

    df = pd.DataFrame(results)

    df.to_csv(
        "experiments/results/multi_start_benchmark.csv",
        index=False
    )

    print("\nREZULTATET FINALE")
    print(df.to_string(index=False))

    print("\nFitness mesatar:", df["Fitness"].mean())
    print("Fitness me i mire:", df["Fitness"].max())
    print("Koha mesatare:", df["Time (ms)"].mean())


if __name__ == "__main__":
    main()
