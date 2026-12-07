
from src.evaluator import trappist_schedule
from src.greedy import (
     create_station_windows,
     find_available_opportunities,
     run_greedy,
     create_chromosome
    )
from src.data_loader import load_candidates, get_all_opportunities


def test_evaluator_accepts_greedy_solution():
    evaluator = trappist_schedule(path="data/candidates.txt")
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    windows = create_station_windows()
    available = find_available_opportunities(windows, opportunities)

    selected, _ = run_greedy(available)

    asteroid_ids = [int(asteroid_id) for asteroid_id in candidates.keys()]
    chromosome = create_chromosome(selected, windows, asteroid_ids)

    result = evaluator.fitness(chromosome)
    assert result[1] == 0
    assert result[2] == 0
    assert result[3] <= 0
    assert result[4] <= 0
 