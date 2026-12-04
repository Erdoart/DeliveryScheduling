
from src.evaluator import trappist_schedule
from src.greedy import (
    create_station_windows,
    find_available_opportunities,
    run_greedy,
    create_chromosome
)
from src.data_loader import load_candidates, get_all_opportunities


def test_evaluator_accepts_greedy_solution():
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    windows = create_station_windows()
    available = find_available_opportunities(windows, opportunities)

    selected, _ = run_greedy(available)
    chromosome = create_chromosome(selected, windows)

    evaluator = trappist_schedule(path="data/candidates.txt")
    result = evaluator.fitness(chromosome)

    assert len(chromosome) == 1044
    assert result[1] == 0
    assert result[2] == 0
    assert result[3] <= 0
    assert result[4] == 0
