
from src.simulated_annealing import (
    run_simulated_annealing,
    validate_windows,
)
from src.greedy import (
    create_station_windows,
    create_chromosome,
)
from src.data_loader import (
    load_candidates,
    get_all_opportunities,
)
from src.evaluator import trappist_schedule


def test_validate_windows_accepts_valid_windows():
    windows = create_station_windows()

    assert validate_windows(windows) is True


def test_validate_windows_rejects_invalid_windows():
    overlapping_windows = [
        (0, 10),
        (9, 20),
    ]

    outside_windows = [
        (-1, 10),
        (11, 80),
    ]

    assert validate_windows(overlapping_windows) is False
    assert validate_windows(outside_windows) is False


def test_simulated_annealing_solution_passes_esa_evaluator():
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    windows = create_station_windows()

    solution, best_windows, station_totals = (
        run_simulated_annealing(
            all_opportunities=opportunities,
            windows=windows,
            initial_temperature=1.0,
            cooling_rate=0.995,
            iterations=100,
            seed=6,
        )
    )

    # 1. Kontrollojme numrin e stacioneve
    assert len(best_windows) == 12

    # 2. Kontrollojme validitetin e intervaleve kohore
    assert validate_windows(best_windows) is True

    # 3. Kontrollojme qe asnje asteroid nuk perseritet
    asteroid_ids_selected = [
        item["asteroid_id"] for item in solution
    ]

    assert len(asteroid_ids_selected) == len(
        set(asteroid_ids_selected)
    )

    # 4. Kontrollojme caktimet dhe kohen e arritjes
    for item in solution:
        station_id = item["station_id"]
        arrival_time = item["arrival_time"]

        assert 1 <= station_id <= 12

        start, end = best_windows[station_id - 1]

        assert start <= arrival_time <= end

    # 5. Kontrollojme totalet e materialeve
    assert len(station_totals) == 12

    for materials in station_totals.values():
        assert set(materials.keys()) == {"A", "B", "C"}

    # 6. Ndertojme chromosome per ESA Evaluator
    asteroid_ids = [
        int(asteroid_id) for asteroid_id in candidates.keys()
    ]

    chromosome = create_chromosome(
        solution,
        best_windows,
        asteroid_ids,
    )

    # 7. Validimi me ESA Evaluator
    evaluator = trappist_schedule(
        path="data/candidates.txt"
    )

    result = evaluator.fitness(chromosome)

    assert result[1] == 0
    assert result[2] == 0
    assert result[3] <= 0
    assert result[4] <= 0
