from src.simulated_annealing import run_simulated_annealing
from src.data_loader import load_candidates, get_all_opportunities
from src.greedy import (
    create_station_windows,
    find_available_opportunities,
    run_greedy,
    validate_greedy_solution,
    create_chromosome
)
from src.evaluator import trappist_schedule


def main():
    #Leximi i dataset-it
    candidates = load_candidates()
    all_opportunities = get_all_opportunities(candidates)

    print("Dataset u lexua me sukses!")
    print("Numri i asteroideve:", len(candidates))
    print("Numri i mundesive:", len(all_opportunities))

    #Krijimi i intervaleve kohore
    windows = create_station_windows()

    #Filtrimi i mundesive
    available = find_available_opportunities(
        windows,
        all_opportunities
    )

    #Ekzekutimi i Greedy
    selected, final_totals = run_greedy(available)

    #Llogaritja e Fitness
    all_materials = [
        amount
        for materials in final_totals.values()
        for amount in materials.values()
    ]

    fitness = min(all_materials)

    print("\nREZULTATET E GREEDY")
    print("Asteroide te caktuar:", len(selected))
    print("Asteroide te pacaktuar:", len(candidates) - len(selected))
    print("Fitness:", fitness)

    #Validimi i zgjidhjes
    errors = validate_greedy_solution(selected, windows)

    if errors:
        print("\nGabime ne zgjidhje:")
        for error in errors:
            print(error)
        return

    print("\nValidimi kaloi me sukses!")

    #Krijimi i kromozomit
    asteroid_ids = [int(asteroid_id) for asteroid_id in candidates.keys()]

    chromosome = create_chromosome(
       selected,
       windows,
       asteroid_ids
    )

    print("Gjatësia e kromozomit:", len(chromosome))

    #uKontrolli me ESA Evaluator
    evaluator = trappist_schedule(path="data/candidates.txt")
    result = evaluator.fitness(chromosome)

    print("\nREZULTATI NGA ESA EVALUATOR")
    print("Fitness:", result[0])
    print("Equality constraint 1:", result[1])
    print("Equality constraint 2:", result[2])
    print("Inequality constraint 1:", result[3])
    print("Inequality constraint 2:", result[4])



    # Simulated Annealing
    print("\nFILLON SIMULATED ANNEALING")

    sa_selected, sa_windows, sa_totals = run_simulated_annealing(
        all_opportunities,
        windows,
        initial_temperature=1.0,
        cooling_rate=0.995,
        iterations=5000,
        seed=42
    )

    # Llogaritja e fitness-it
    sa_materials = [
        amount
        for materials in sa_totals.values()
        for amount in materials.values()
    ]

    sa_fitness = min(sa_materials)

    print("\nREZULTATET E SIMULATED ANNEALING")
    print("Asteroide te caktuar:", len(sa_selected))
    print("Asteroide te pacaktuar:", len(candidates) - len(sa_selected))
    print("Fitness:", sa_fitness)

    # Afishimi i intervaleve te optimizuara
    print("\nINTERVALET E REJA KOHORE")

    for i, (start, end) in enumerate(sa_windows, start=1):
        print(f"Stacioni {i}: {start:.2f} - {end:.2f}")

    # Validimi i zgjidhjes
    sa_errors = validate_greedy_solution(
        sa_selected,
        sa_windows
    )

    if sa_errors:
        print("\nGabime ne zgjidhje:")
        for error in sa_errors:
            print(error)
        return

    print("\nValidimi kaloi me sukses!")

    # Krijimi i kromozomit
    sa_chromosome = create_chromosome(
        sa_selected,
        sa_windows,
        asteroid_ids
    )

    # Kontrolli me ESA Evaluator
    sa_result = evaluator.fitness(sa_chromosome)

    print("\nREZULTATI NGA ESA EVALUATOR - SIMULATED ANNEALING")
    print("Fitness:", sa_result[0])
    print("Equality constraint 1:", sa_result[1])
    print("Equality constraint 2:", sa_result[2])
    print("Inequality constraint 1:", sa_result[3])
    print("Inequality constraint 2:", sa_result[4])


if __name__ == "__main__":
    main()
