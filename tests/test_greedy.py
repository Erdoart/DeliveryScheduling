
from src.greedy import (
    create_station_windows,
    initialize_station_totals,
    add_asteroid_materials,
    choose_best_opportunity,
    create_chromosome
)


def test_create_station_windows():
    windows = create_station_windows()

    assert len(windows) == 12
    assert windows[0][0] == 0
    assert windows[-1][1] == 80

    for i in range(len(windows) - 1):
        assert windows[i + 1][0] - windows[i][1] >= 1


def test_initialize_station_totals():
    totals = initialize_station_totals()

    assert len(totals) == 12

    for materials in totals.values():
        assert materials == {"A": 0.0, "B": 0.0, "C": 0.0}


def test_add_asteroid_materials():
    totals = initialize_station_totals()

    opportunity = {
        "station_id": 1,
        "material_a": 2.0,
        "material_b": 3.0,
        "material_c": 4.0
    }

    add_asteroid_materials(totals, opportunity)

    assert totals[1] == {"A": 2.0, "B": 3.0, "C": 4.0}


def test_choose_best_opportunity():
    opportunities = [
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

    used_asteroids = set()
    totals = initialize_station_totals()

    best = choose_best_opportunity(
        opportunities,
        used_asteroids,
        totals
    )

    assert best["asteroid_id"] == 2


def test_create_chromosome():
    windows = create_station_windows()

    selected = [{
        "asteroid_id": 1,
        "station_id": 2,
        "opportunity_id": 1
    }]

    chromosome = create_chromosome(selected, windows)

    assert len(chromosome) == 1044
    assert chromosome[24:27] == [1, 2, 1]
    assert chromosome[27:30] == [2, 0, 0]
