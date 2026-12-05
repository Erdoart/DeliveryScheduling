
import csv
from pathlib import Path
from time import perf_counter
from statistics import mean, median, stdev

import matplotlib.pyplot as plt

from src.data_loader import load_candidates, get_all_opportunities
from src.greedy import (
    create_station_windows,
    find_available_opportunities,
    run_greedy
)


def benchmark(repetitions=30, warmup_runs=2):

    #Pergatitja e dataset-it
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    windows = create_station_windows()
    available = find_available_opportunities(
        windows,
        opportunities
    )

    #Warm-up: ekzekutime paraprake
    for _ in range(warmup_runs):
        run_greedy(available)

    execution_times = []
    selected_count = None
    fitness = None

    #Matja e kohes se ekzekutimit
    for i in range(repetitions):

        start_time = perf_counter()

        selected, final_totals = run_greedy(available)

        end_time = perf_counter()

        elapsed_time = end_time - start_time
        execution_times.append(elapsed_time)

        current_fitness = min(
            amount
            for materials in final_totals.values()
            for amount in materials.values()
        )

        #Kontrollojme nese rezultati mbetet i njejte
        if selected_count is None:
            selected_count = len(selected)
            fitness = current_fitness

        elif len(selected) != selected_count or current_fitness != fitness:
            raise ValueError("Rezultatet e Greedy ndryshuan!")

        print(
            f"Ekzekutimi {i + 1:02d}: "
            f"{elapsed_time * 1000:.4f} ms"
        )

    #Llogaritja e statistikave
    average_time = mean(execution_times)
    median_time = median(execution_times)
    minimum_time = min(execution_times)
    maximum_time = max(execution_times)
    standard_deviation = stdev(execution_times)

    # Krijimi i folderit per rezultate
    results_dir = Path(__file__).resolve().parent / "results"
    results_dir.mkdir(exist_ok=True)

    #Ruajtja e rezultateve ne CSV
    csv_path = results_dir / "greedy_benchmark.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(["Execution", "Time (ms)"])

        for i, elapsed_time in enumerate(execution_times, start=1):
            writer.writerow([i, elapsed_time * 1000])

    #Krijimi i grafikut
    plt.figure(figsize=(10, 5))

    plt.plot(
        range(1, repetitions + 1),
        [t * 1000 for t in execution_times],
        marker="o",
        label="Execution time"
    )

    plt.axhline(
        average_time * 1000,
        linestyle="--",
        label="Average time"
    )

    plt.xlabel("Execution number")
    plt.ylabel("Time (milliseconds)")
    plt.title("Greedy Algorithm - Benchmark")
    plt.xticks(range(1, repetitions + 1))
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    graph_path = results_dir / "greedy_benchmark.png"
    plt.savefig(graph_path, dpi=300)
    plt.close()

    # 8. Shfaqja e rezultateve
    print("\n========== GREEDY BENCHMARK ==========")
    print("Numri i ekzekutimeve:", repetitions)
    print("Warm-up:", warmup_runs)
    print("Asteroide te caktuar:", selected_count)
    print("Fitness:", fitness)

    print("\nSTATISTIKAT")
    print(f"Mesatarja:          {average_time * 1000:.4f} ms")
    print(f"Mediana:            {median_time * 1000:.4f} ms")
    print(f"Minimumi:           {minimum_time * 1000:.4f} ms")
    print(f"Maksimumi:          {maximum_time * 1000:.4f} ms")
    print(f"Devijimi standard:  {standard_deviation * 1000:.4f} ms")

    print("\nREZULTATET U RUAJTEN:")
    print("CSV:", csv_path)
    print("Grafiku:", graph_path)


if __name__ == "__main__":
    benchmark()
