
from .data_loader import load_candidates, get_all_opportunities

from .greedy import (
    create_station_windows,
    find_available_opportunities,
    create_chromosome,
    validate_greedy_solution,
    run_greedy
)

from .improved_greedy import (
    run_improved_greedy,
    calculate_score
)

from .evaluator import trappist_schedule



def run_multi_start(available, windows, repetitions=30, candidate_count=5):
    #Zgjidhja fillestare nga Greedy
    best_solution, best_totals = run_greedy(available)

    best_fitness = calculate_score(best_totals)[0]
    errors = validate_greedy_solution(best_solution, windows)

    if errors:
      raise ValueError(f"Greedy fillestar nuk eshte valid: {errors}")
    best_seed = "Greedy"

    print(f"Greedy fillestar | Fitness: {best_fitness:.6f}")

    #Provojme Improved Greedy disa here
    for seed in range(1, repetitions + 1):

      selected, totals = run_improved_greedy(
         available,
         candidate_count=candidate_count,
         seed=seed
        )

      errors = validate_greedy_solution(
         selected,
         windows
        )

      if errors:
         print(f"Seed {seed} nuk kaloi validimin.")
         continue

      fitness = calculate_score(totals)[0]

      print(
          f"Ekzekutimi {seed:02d} | "
          f"Fitness: {fitness:.6f}"
      )

      if fitness > best_fitness:
          best_fitness = fitness
          best_solution = selected
          best_totals = totals
          best_seed = seed

    return best_solution, best_totals, best_fitness, best_seed


def main():

    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    windows = create_station_windows()

    available = find_available_opportunities(
        windows,
        opportunities
    )

    print("\nFILLON MULTI-START GREEDY\n")

    selected, totals, fitness, seed = run_multi_start(
        available,
        windows,
        repetitions=30,
        candidate_count=5
    )

    print("\n========== REZULTATI FINAL ==========")
    print("Seed me i mire:", seed)
    print("Asteroide te caktuar:", len(selected))
    print("Asteroide te pacaktuar:", len(candidates) - len(selected))
    print("Fitness me i mire:", fitness)

    errors = validate_greedy_solution(selected, windows)

    if errors:
        print("\nGabime ne zgjidhje:")
        for error in errors:
            print(error)
        return

    print("\nValidimi kaloi me sukses!")

    asteroid_ids = [int(asteroid_id) for asteroid_id in candidates.keys()]

    chromosome = create_chromosome(
     selected,
      windows,
     asteroid_ids
    )
    
    evaluator = trappist_schedule(
        path="data/candidates.txt"
    )

    result = evaluator.fitness(chromosome)

    print("\n========== ESA EVALUATOR ==========")
    print("Fitness:", result[0])
    print("Equality constraint 1:", result[1])
    print("Equality constraint 2:", result[2])
    print("Inequality constraint 1:", result[3])
    print("Inequality constraint 2:", result[4])


if __name__ == "__main__":
    main()
