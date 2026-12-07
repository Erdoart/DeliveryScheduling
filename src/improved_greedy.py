
import random

from .data_loader import load_candidates, get_all_opportunities
from .greedy import (
    create_station_windows,
    find_available_opportunities,
    initialize_station_totals,
    add_asteroid_materials,
    create_chromosome,
    validate_greedy_solution
)


def calculate_score(totals):
    all_materials = [
        amount
        for materials in totals.values()
        for amount in materials.values()
    ]

    return tuple(sorted(all_materials))



def choose_candidate(
    opportunities,
    used_asteroids,
    station_totals,
    candidate_count=5,
    rng=None
):
    if rng is None:
        rng = random.Random()

    candidates = []

    for opportunity in opportunities:
        asteroid_id = opportunity["asteroid_id"]

        if asteroid_id in used_asteroids:
            continue

        new_totals = {
            station: materials.copy()
            for station, materials in station_totals.items()
        }

        add_asteroid_materials(new_totals, opportunity)

        score = calculate_score(new_totals)

        candidates.append((score, opportunity))

    if not candidates:
        return None

    candidates.sort(
        key=lambda item: item[0],
        reverse=True
    )

    best_candidates = candidates[:candidate_count]

    selected_candidate = best_candidates[0][1]

    return selected_candidate



def run_improved_greedy(available, candidate_count=5, seed=None):

    rng = random.Random(seed)

    station_totals = initialize_station_totals()
    used_asteroids = set()
    selected = []

    all_available = [
        opportunity
        for opportunities in available.values()
        for opportunity in opportunities
    ]

    while True:
        candidate = choose_candidate(
            all_available,
            used_asteroids,
            station_totals,
            candidate_count,
            rng
        )

        if candidate is None:
            break

        asteroid_id = candidate["asteroid_id"]

        used_asteroids.add(asteroid_id)
        selected.append(candidate)

        add_asteroid_materials(station_totals, candidate)

    return selected, station_totals




from .evaluator import trappist_schedule


def main():

    #Leximi i dataset-it
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    #Krijimi i int3rvaleve kohore
    windows = create_station_windows()

    #Filtrimi i mundesive
    available = find_available_opportunities(
        windows,
        opportunities
    )

    #Ekzekutimi i Improved Greedy
    selected, final_totals = run_improved_greedy(
        available,
        candidate_count=5,
        seed=42
    )

    #logaritja e fitness-it
    fitness = calculate_score(final_totals)[0]

    print("\nREZULTATET E IMPROVED GREEDY")
    print("Asteroide te caktuar:", len(selected))
    print("Asteroide te pacaktuar:", len(candidates) - len(selected))
    print("Fitness:", fitness)

    #Validimi
    errors = validate_greedy_solution(selected, windows)

    if errors:
        print("\nGabime ne zgjidhje:")
        for error in errors:
            print(error)
        return

    # Krijimi i listes se ID-ve te asteroideve
    asteroid_ids = [
        int(asteroid_id)
        for asteroid_id in candidates.keys()
    ]

    # Krijimi i kromozomit
    chromosome = create_chromosome(
        selected,
        windows,
        asteroid_ids
    )

    print("Gjatesia e kromozomit:", len(chromosome))

    #Kontrolli me ESA Evaluator
    evaluator = trappist_schedule(path="data/candidates.txt")
    result = evaluator.fitness(chromosome)

    print("\nREZULTATI NGA ESA EVALUATOR")
    print("Fitness:", result[0])
    print("Equality constraint 1:", result[1])
    print("Equality constraint 2:", result[2])
    print("Inequality constraint 1:", result[3])
    print("Inequality constraint 2:", result[4])


if __name__ == "__main__":
    main()
