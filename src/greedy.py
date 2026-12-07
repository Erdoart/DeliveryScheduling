from .data_loader import load_candidates, get_all_opportunities
from .evaluator import trappist_schedule
def create_station_windows(n_stations=12, start_time=0, end_time=80, gap=1):
    windows = []

    total_gap = (n_stations - 1) * gap
    available_time = end_time - start_time - total_gap
    window_duration = available_time / n_stations

    current_time = start_time

    for _ in range(n_stations):
        station_start = current_time
        station_end = station_start + window_duration

        windows.append((station_start, station_end))

        current_time = station_end + gap

    return windows

def find_available_opportunities(windows, all_opportunities):
    available = {}

    for station_id, (start, end) in enumerate(windows, start=1):

        station_opportunities = []

        for opportunity in all_opportunities:

            if opportunity["station_id"] != station_id:
                continue

            arrival_time = opportunity["arrival_time"]

            if start <= arrival_time <= end:
                station_opportunities.append(opportunity)

        available[station_id] = station_opportunities

    return available   

def initialize_station_totals(n_stations=12):
    totals = {}

    for station_id in range(1, n_stations + 1):
        totals[station_id] = {
            "A": 0.0,
            "B": 0.0,
            "C": 0.0
        }

    return totals     

def add_asteroid_materials(totals, opportunity):
    station_id = opportunity["station_id"]

    totals[station_id]["A"] += opportunity["material_a"]
    totals[station_id]["B"] += opportunity["material_b"]
    totals[station_id]["C"] += opportunity["material_c"]



def choose_best_opportunity(opportunities, used_asteroids, station_totals):

    best_opportunity = None
    best_score = None

    for opportunity in opportunities:

        asteroid_id = opportunity["asteroid_id"]

        if asteroid_id in used_asteroids:
            continue

        station_id = opportunity["station_id"]

        # Kopjojme sasite aktuale te materialeve
        simulated_totals = {
            sid: materials.copy()
            for sid, materials in station_totals.items()
        }

        # Simulojme shtimin e asteroidit
        simulated_totals[station_id]["A"] += opportunity["material_a"]
        simulated_totals[station_id]["B"] += opportunity["material_b"]
        simulated_totals[station_id]["C"] += opportunity["material_c"]

        # Marrim te gjitha 36 vlerat
        all_materials = [
            amount
            for materials in simulated_totals.values()
            for amount in materials.values()
        ]

        # Rendisim nga materiali me i vogel te me i madhi
        score = tuple(sorted(all_materials))

        if best_score is None or score > best_score:
            best_score = score
            best_opportunity = opportunity

    return best_opportunity


def run_greedy(available):

    used_asteroids = set()
    selected_opportunities = []

    totals = initialize_station_totals()

    # Bashkojme mundesite e te gjitha stacioneve
    all_available = [
        opportunity
        for opportunities in available.values()
        for opportunity in opportunities
    ]

    # Vazhdojme derisa te mos kete me mundesi
    while True:

        best = choose_best_opportunity(
            all_available,
            used_asteroids,
            totals
        )

        if best is None:
            break

        # Regjistrojme asteroidin e zgjedhur
        used_asteroids.add(best["asteroid_id"])

        # Ruajme mundesine e zgjedhur
        selected_opportunities.append(best)

        # Perditesojme sasite e materialeve
        add_asteroid_materials(totals, best)

    return selected_opportunities, totals

def create_chromosome(selected_opportunities, windows, asteroid_ids):
    chromosome = []

    #Shtojme intervalet kohore
    for start, end in windows:
        chromosome.extend([start, end])

    #Ruajme caktimet e asteroideve
    assignments = {}

    for opportunity in selected_opportunities:
        asteroid_id = opportunity["asteroid_id"]

        assignments[asteroid_id] = (
            opportunity["station_id"],
            opportunity["opportunity_id"]
        )

    #Shtojme nga nje treshe per secilin asteroid
    for asteroid_id in asteroid_ids:

        station_id, opportunity_id = assignments.get(
            asteroid_id, (0, 0)
        )

        chromosome.extend([
            asteroid_id,
            station_id,
            opportunity_id
        ])

    return chromosome

def validate_greedy_solution(selected, windows):

    errors = []

    asteroid_ids = [
        item["asteroid_id"] for item in selected
    ]

    if len(asteroid_ids) != len(set(asteroid_ids)):
        errors.append("Ka asteroide te perseritur.")

    for opportunity in selected:
        station_id = opportunity["station_id"]
        arrival = opportunity["arrival_time"]

        start, end = windows[station_id - 1]

        if not (start <= arrival <= end):
            errors.append(
                f"Koha e arritjes nuk perputhet per asteroidin "
                f"{opportunity['asteroid_id']}."
            )

    ordered_windows = sorted(windows)

    for i in range(len(ordered_windows) - 1):
        current_end = ordered_windows[i][1]
        next_start = ordered_windows[i + 1][0]

        if next_start - current_end < 1:
            errors.append("Nuk respektohet pauza prej 1 dite.")

    return errors





if __name__ == "__main__":

    windows = create_station_windows()

    for station_id, window in enumerate(windows, start=1):
        print(
           f"Stacioni {station_id}: {window[0]:.2f} - {window[1]:.2f}"
        )

    candidates = load_candidates()
    all_opportunities = get_all_opportunities(candidates)

    available = find_available_opportunities(
        windows,
        all_opportunities
    )

    print("\nMundësitë brenda intervaleve kohore:")

    for station_id, opportunities in available.items():
        print(
            f"Stacioni {station_id}: "
            f"{len(opportunities)} mundësi"
        )
    
    totals = initialize_station_totals()

    print("\nSasitë fillestare të materialeve:")

    for station_id, materials in totals.items():
        print(f"Stacioni {station_id}: {materials}")

    test_opportunity = all_opportunities[0]

    add_asteroid_materials(totals, test_opportunity)

    print("\nPas shtimit të mundësisë së parë:")
    print(totals[test_opportunity["station_id"]])

    test_opportunities = [
        {
            "asteroid_id": 1,
            "station_id": 1,
            "material_a": 5,
            "material_b": 1,
            "material_c": 2
        },
        {
            "asteroid_id": 2,
            "station_id": 1,
            "material_a": 2,
            "material_b": 4,
            "material_c": 3
        }
    ]

    test_totals = initialize_station_totals()

    test_totals[1] = {
        "A": 10,
        "B": 4,
        "C": 7
    }

    selected = choose_best_opportunity(
        test_opportunities,
        set(),
        test_totals
    )

    print("\nTestimi i Greedy Algorithm:")
    print("Asteroidi i zgjedhur:", selected["asteroid_id"])
    

    selected, final_totals = run_greedy(available)

    print("\nREZULTATET E GREEDY ALGORITHM")
    print("Asteroidë të caktuar:", len(selected))
    print("Asteroidë të papërdorur:", 340 - len(selected))

    print("\nMaterialet për secilin stacion:")

    for station_id, materials in final_totals.items():
        print(f"Stacioni {station_id}: {materials}")

    all_materials = [
        amount
        for materials in final_totals.values()
        for amount in materials.values()
    ]

    print("\nFitness fillestar:", min(all_materials))

    errors = validate_greedy_solution(selected, windows)

    print("\nKontrolli i zgjidhjes:")

    if errors:
        for error in errors:
            print(error)
    else:
        print("Te gjitha kontrollet kaluan me sukses!")
   
    asteroid_ids = [int(asteroid_id) for asteroid_id in candidates.keys()]

    chromosome = create_chromosome(
        selected,
        windows,
        asteroid_ids
    )

    evaluator = trappist_schedule(path="data/candidates.txt")
    result = evaluator.fitness(chromosome)

    print("\nREZULTATI NGA ESA EVALUATOR")
    print("Fitness:", result[0])
    print("Equality constraint 1:", result[1])
    print("Equality constraint 2:", result[2])
    print("Inequality constraint 1:", result[3])
    print("Inequality constraint 2:", result[4])


    print("\nTESTIMI I CHROMOSOME")
    print("Numri total i vlerave:", len(chromosome))
    print("24 vlerat e para:", chromosome[:24])
    print("Shembulli i pare i asteroidit:", chromosome[24:27])

    asteroid_part = chromosome[24:]

    print("Numri i vlerave per asteroidet:", len(asteroid_part))
    print("Numri i tresheve:", len(asteroid_part) // 3)

    asteroid_ids = asteroid_part[::3]

    print("Numri i ID-ve unike:", len(set(asteroid_ids)))
    print("ID-te jane nga 1 deri ne 340:",
          sorted(asteroid_ids) == list(range(1, 341)))
    # Testimi me evaluator-in zyrtar te ESA-s
