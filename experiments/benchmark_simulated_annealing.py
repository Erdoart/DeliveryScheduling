import time
import csv
from pathlib import Path

from src.data_loader import load_candidates, get_all_opportunities
from src.greedy import (
    create_station_windows,
    find_available_opportunities,
    run_greedy,
    create_chromosome
)
from src.simulated_annealing import run_simulated_annealing

from src.evaluator import trappist_schedule

def run_sa_experiment(all_opportunities, windows, seeds):
    results = []

    evaluator = trappist_schedule(path="data/candidates.txt")

    asteroid_ids = [
        int(asteroid_id)
        for asteroid_id in load_candidates().keys()
    ]

    best_fitness = float("-inf")
    best_solution = None
    best_windows = None

    for seed in seeds:
        start_time = time.perf_counter()

        selected, sa_windows, totals = run_simulated_annealing(
            all_opportunities,
            windows,
            initial_temperature=1.0,
            cooling_rate=0.995,
            iterations=5000,
            seed=seed
        )

        execution_time = time.perf_counter() - start_time

        materials = [
            amount
            for station in totals.values()
            for amount in station.values()
        ]

        fitness = min(materials)

        chromosome = create_chromosome(
            selected,
            sa_windows,
            asteroid_ids
        )

        evaluator_result = evaluator.fitness(chromosome)

        feasible = (
            evaluator_result[1] == 0
            and evaluator_result[2] == 0
            and evaluator_result[3] <= 0
            and evaluator_result[4] <= 0
        )

        if not feasible:
            raise ValueError(
                f"Zgjidhja me seed {seed} nuk eshte valide!"
            )

        if fitness > best_fitness:
            best_fitness = fitness
            best_solution = selected.copy()
            best_windows = sa_windows.copy()

        results.append({
            "seed": seed,
            "fitness": fitness,
            "assigned_asteroids": len(selected),
            "unassigned_asteroids": 340 - len(selected),
            "execution_time": execution_time
        })

        print(
            f"Seed: {seed} | "
            f"Fitness: {fitness:.6f} | "
            f"Asteroide: {len(selected)} | "
            f"Koha: {execution_time:.2f} sekonda"
        )

    return results, best_solution, best_windows


def calculate_statistics(results):

    fitness_values = [
        result["fitness"]
        for result in results
    ]

    times = [
        result["execution_time"]
        for result in results
    ]

    best_fitness = max(fitness_values)
    worst_fitness = min(fitness_values)
    average_fitness = sum(fitness_values) / len(fitness_values)

    average_time = sum(times) / len(times)

    print("\n===== STATISTIKAT E SIMULATED ANNEALING =====")

    print(f"Ekzekutime gjithsej: {len(results)}")
    print(f"Fitness me i mire: {best_fitness:.6f}")
    print(f"Fitness me i dobet: {worst_fitness:.6f}")
    print(f"Fitness mesatar: {average_fitness:.6f}")
    print(f"Koha mesatare: {average_time:.2f} sekonda")


def save_results_to_csv(results):

    output_dir = Path(__file__).resolve().parent / "results"
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / "simulated_annealing_benchmark.csv"

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "seed",
            "fitness",
            "assigned_asteroids",
            "unassigned_asteroids",
            "execution_time"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(results)

    print(f"\nRezultatet u ruajten ne: {file_path}")


def main():

    # Leximi i dataset-it
    candidates = load_candidates()
    all_opportunities = get_all_opportunities(candidates)

    # Krijimi i intervaleve fillestare
    windows = create_station_windows()

    # Seed-et per 30 ekzekutime
    seeds = list(range(30))

    print("FILLON BENCHMARK I SIMULATED ANNEALING")
    print("Numri i ekzekutimeve:", len(seeds))

    # Ekzekutimi i eksperimenteve
    results, best_solution, best_windows = run_sa_experiment(
       all_opportunities,
       windows,
       seeds
    )

    # Llogaritja e statistikave
    calculate_statistics(results)

    # Ruajtja ne CSV
    save_results_to_csv(results)

    # Kontrollimi i zgjidhjes me te mire ne ESA Evaluator
       # Kontrollimi i zgjidhjes me te mire ne ESA Evaluator
    from src.evaluator import trappist_schedule

    asteroid_ids = [
        int(asteroid_id)
        for asteroid_id in candidates.keys()
    ]

    best_chromosome = create_chromosome(
        best_solution,
        best_windows,
        asteroid_ids
    )

    evaluator = trappist_schedule(path="data/candidates.txt")
    best_result = evaluator.fitness(best_chromosome)

    print("\n===== ESA EVALUATOR - BEST SA SOLUTION =====")
    print("Fitness:", best_result[0])
    print("Equality constraint 1:", best_result[1])
    print("Equality constraint 2:", best_result[2])
    print("Inequality constraint 1:", best_result[3])
    print("Inequality constraint 2:", best_result[4])


if __name__ == "__main__":
    main()