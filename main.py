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
import json

def display_solution(selected, windows, totals):
    print("\n" + "=" * 95)
    print("                 FINAL DELIVERY SCHEDULE")
    print("=" * 95)

    print(f"\nTotal assigned asteroids: {len(selected)}")

    print("\nSTATION SUMMARY")
    print("-" * 95)
    print(
        f"{'Station':<12}"
        f"{'Start':<12}"
        f"{'End':<12}"
        f"{'Asteroids':<12}"
        f"{'Material A':<14}"
        f"{'Material B':<14}"
        f"{'Material C':<14}"
    )

    for i, (start, end) in enumerate(windows, start=1):
        station_asteroids = [
            item for item in selected
            if item["station_id"] == i
        ]

        materials = totals[i]

        print(
            f"{i:<12}"
            f"{start:<12.2f}"
            f"{end:<12.2f}"
            f"{len(station_asteroids):<12}"
            f"{materials['A']:<14.3f}"
            f"{materials['B']:<14.3f}"
            f"{materials['C']:<14.3f}"
        )

    print("\nASTEROID ASSIGNMENTS")
    print("-" * 95)

    for i in range(1, len(windows) + 1):
        station_asteroids = [
            item for item in selected
            if item["station_id"] == i
        ]

        print(f"\nSTATION {i}")
        print(
            f"{'Asteroid ID':<16}"
            f"{'Opportunity ID':<18}"
            f"{'Arrival Time':<16}"
            f"{'Material A':<14}"
            f"{'Material B':<14}"
            f"{'Material C':<14}"
        )

        for item in sorted(
            station_asteroids,
            key=lambda x: x["arrival_time"]
        ):
            print(
                f"{item['asteroid_id']:<16}"
                f"{item['opportunity_id']:<18}"
                f"{item['arrival_time']:<16.3f}"
                f"{item['material_a']:<14.3f}"
                f"{item['material_b']:<14.3f}"
                f"{item['material_c']:<14.3f}"
            )



def save_solution(selected, windows, totals, fitness, evaluator_result, seed, total_asteroids):
    solution = {
        "seed": seed,
        "fitness": fitness,
        "assigned_asteroids": len(selected),
        "unassigned_asteroids": total_asteroids - len(selected),
        "station_windows": [],
        "station_totals": {},
        "assignments": selected,
        "esa_validation": {
            "fitness": evaluator_result[0],
            "equality_constraint_1": evaluator_result[1],
            "equality_constraint_2": evaluator_result[2],
            "inequality_constraint_1": evaluator_result[3],
            "inequality_constraint_2": evaluator_result[4]
        }
    }

    for i, (start, end) in enumerate(windows, start=1):
        solution["station_windows"].append({
            "station_id": i,
            "start": start,
            "end": end
        })

        solution["station_totals"][str(i)] = totals[i]

    with open("best_solution.json", "w", encoding="utf-8") as file:
       json.dump(
         solution,
         file,
         indent=4,
          ensure_ascii=False,
         default=float
        )

    print("\nZgjidhja me e mire u ruajt ne best_solution.json")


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
        seed=6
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
    display_solution(
      sa_selected,
      sa_windows,
      sa_totals
    )

    print("\nREZULTATI NGA ESA EVALUATOR - SIMULATED ANNEALING")
    print("Fitness:", sa_result[0])
    print("Equality constraint 1:", sa_result[1])
    print("Equality constraint 2:", sa_result[2])
    print("Inequality constraint 1:", sa_result[3])
    print("Inequality constraint 2:", sa_result[4])

    # Kontrolli final i validitetit
    tolerance = 1e-9

    feasible = (
        abs(sa_result[1]) <= tolerance
        and abs(sa_result[2]) <= tolerance
        and sa_result[3] <= tolerance
        and sa_result[4] <= tolerance
    )

    if feasible:
        save_solution(
            sa_selected,
            sa_windows,
            sa_totals,
            sa_fitness,
            sa_result,
            seed=6,
            total_asteroids=len(candidates)
        )
    else:
        print("\nGabim: Zgjidhja nuk eshte valide dhe nuk u ruajt!")

if __name__ == "__main__":
    main()
