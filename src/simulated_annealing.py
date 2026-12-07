
import random
import math

from .greedy import (
    initialize_station_totals,
    add_asteroid_materials,
    run_greedy,
    find_available_opportunities,
    choose_best_opportunity
)

from .improved_greedy import calculate_score

def generate_neighbor(current_solution, available, rng=None):

    if rng is None:
        rng = random.Random()

    #Kopjojme zgjidhjen aktuale
    neighbor = current_solution.copy()

    #Bashkojme mundesite e te gjitha stacioneve
    all_opportunities = [
        opportunity
        for opportunities in available.values()
        for opportunity in opportunities
    ]

    #Asteroidet qe jane aktualisht te caktuar
    used_asteroids = {
        opportunity["asteroid_id"]
        for opportunity in neighbor
    }

    #krijojme listen e levizjeve te mundshme
    possible_moves = []

    #LEVIZJA 1 dhe 2:
    #Ndryshimi i mundesise ose i stacionit
    if neighbor:
        selected_index = rng.randrange(len(neighbor))
        current = neighbor[selected_index]

        alternatives = [
            opportunity
            for opportunity in all_opportunities
            if opportunity["asteroid_id"] == current["asteroid_id"]
            and opportunity != current
        ]

        if alternatives:
            new_opportunity = rng.choice(alternatives)

            new_neighbor = neighbor.copy()
            new_neighbor[selected_index] = new_opportunity

            possible_moves.append(new_neighbor)

    #LEVIZJA 3:
    #Caktimi i nje asteroidi te pacaktuar
    unassigned = [
        opportunity
        for opportunity in all_opportunities
        if opportunity["asteroid_id"] not in used_asteroids
    ]

    if unassigned:
        new_neighbor = neighbor.copy()
        new_neighbor.append(rng.choice(unassigned))

        possible_moves.append(new_neighbor)

    #Nese nuk ka levizje te mundshme
    if not possible_moves:
        return neighbor

    #zgjedhim rastesisht nje levizje
    return rng.choice(possible_moves)




def evaluate_solution(solution):
    #Krijojme totalet fillestare per 12 stacionet
    station_totals = initialize_station_totals()

    #Llogarisim materialet e secilit asteroid te caktuar
    for opportunity in solution:
        add_asteroid_materials(
            station_totals,
            opportunity
        )

    #Fitness eshte materiali minimal
    fitness = calculate_score(station_totals)[0]

    return fitness, station_totals

def generate_neighbor_windows(windows, rng=None):

    if rng is None:
        rng = random.Random()

    # Kopjojme intervalet ekzistuese
    new_windows = windows.copy()

    # Zgjedhim rastesisht nje stacion
    station_index = rng.randrange(len(new_windows))

    start, end = new_windows[station_index]

    # Zgjedhim nese do ta ndryshojme fillimin apo fundin
    if rng.choice(["start", "end"]) == "start":
        new_start = start + rng.uniform(-2, 2)
        new_end = end
    else:
        new_start = start
        new_end = end + rng.uniform(-2, 2)

    # Vendosim intervalin e ri
    new_windows[station_index] = (new_start, new_end)

    return new_windows


def validate_windows(windows):

    for start, end in windows:

        if (
            not math.isfinite(start)
            or not math.isfinite(end)
            or start < 0
            or end > 80
        ):
            return False

        if start >= end:
            return False

    sorted_windows = sorted(windows)

    for i in range(len(sorted_windows) - 1):

        current_end = sorted_windows[i][1]
        next_start = sorted_windows[i + 1][0]

        if next_start - current_end < 1:
            return False

    return True

def rebuild_solution(solution, all_opportunities, new_windows):

    # Gjejme mundesite qe pershtaten me intervalet e reja
    available = find_available_opportunities(
        new_windows,
        all_opportunities
    )

    # Bashkojme mundesite e vlefshme
    valid_opportunities = [
        opportunity
        for opportunities in available.values()
        for opportunity in opportunities
    ]

    # Mbajme asteroidët qe ende kane caktim te vlefshem
    valid_solution = []

    used_asteroids = set()

    for selected in solution:

        for opportunity in valid_opportunities:

            if (
                opportunity["asteroid_id"] == selected["asteroid_id"]
                and opportunity["station_id"] == selected["station_id"]
                and opportunity["opportunity_id"] == selected["opportunity_id"]
            ):
                valid_solution.append(selected)
                used_asteroids.add(selected["asteroid_id"])
                break

    # Gjejme mundesite per asteroidët qe nuk jane caktuar
    remaining_opportunities = [
        opportunity
        for opportunity in valid_opportunities
        if opportunity["asteroid_id"] not in used_asteroids
    ]

    # Provojme t'i caktojme asteroidët e mbetur
    while remaining_opportunities:

        station_totals = initialize_station_totals()

        for selected in valid_solution:
            add_asteroid_materials(station_totals, selected)


        best = choose_best_opportunity(
            remaining_opportunities,
            used_asteroids,
            station_totals
        )

        if best is None:
            break

        valid_solution.append(best)
        used_asteroids.add(best["asteroid_id"])

        remaining_opportunities = [
            opportunity
            for opportunity in remaining_opportunities
            if opportunity["asteroid_id"] != best["asteroid_id"]
        ]

    return valid_solution


def accept_solution(
    current_fitness,
    new_fitness,
    temperature,
    rng=None
):
    if rng is None:
        rng = random.Random()

    #Nese zgjidhja e re eshte me e mire
    if new_fitness >= current_fitness:
        return True

    if temperature <=0:
        return False

    #Nese eshte me e dobet, llogarisim probabilitetin
    difference = new_fitness - current_fitness

    probability = math.exp(
        difference / temperature
    )

    return rng.random() < probability


def run_simulated_annealing(
    all_opportunities,
    windows,
    initial_temperature=1.0,
    cooling_rate=0.995,
    iterations=5000,
    seed=None
):
    rng = random.Random(seed)

    # Krijojme mundesite qe pershtaten me intervalet fillestare
    available = find_available_opportunities(
        windows,
        all_opportunities
    )

    # Zgjidhja fillestare nga Greedy
    current_solution, _ = run_greedy(available)

    # Ruajme intervalet fillestare
    current_windows = windows.copy()

    current_fitness, current_totals = evaluate_solution(
        current_solution
    )

    # Ruajme zgjidhjen me te mire
    best_solution = current_solution.copy()
    best_fitness = current_fitness
    best_windows = current_windows.copy()

    temperature = initial_temperature

    # Fillojme iterimet
    for iteration in range(iterations):

        # Zgjedhim rastesisht llojin e levizjes
        if rng.random() < 0.5:

            # LEVIZJA 1: Ndryshimi i caktimit te asteroidëve
            available = find_available_opportunities(
                current_windows,
                all_opportunities
            )

            new_solution = generate_neighbor(
                current_solution,
                available,
                rng
            )

            new_windows = current_windows.copy()

        else:

            # LEVIZJA 2: Ndryshimi i intervaleve kohore
            new_windows = generate_neighbor_windows(
                current_windows,
                rng
            )

            # Kontrollojme nese intervalet e reja jane valide
            if not validate_windows(new_windows):
                temperature *= cooling_rate
                continue

            # Rindertojme caktimet sipas intervaleve te reja
            new_solution = rebuild_solution(
                current_solution,
                all_opportunities,
                new_windows
            )

        # Llogarisim fitness-in e zgjidhjes se re
        new_fitness, new_totals = evaluate_solution(
            new_solution
        )

        # Vendosim nese e pranojme zgjidhjen
        if accept_solution(
            current_fitness,
            new_fitness,
            temperature,
            rng
        ):
            current_solution = new_solution
            current_windows = new_windows.copy()
            current_fitness = new_fitness
            current_totals = new_totals

        # Ruajme zgjidhjen me te mire
        if current_fitness > best_fitness:
            best_solution = current_solution.copy()
            best_windows = current_windows.copy()
            best_fitness = current_fitness
            

        # Ftohja graduale
        temperature *= cooling_rate

    return (
        best_solution,
        best_windows,
        evaluate_solution(best_solution)[1]
    )
