
from src.data_loader import load_candidates, get_all_opportunities


def test_load_candidates():
    candidates = load_candidates()

    assert len(candidates) == 340


def test_get_all_opportunities():
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    assert len(opportunities) == 13920


def test_opportunity_structure():
    candidates = load_candidates()
    opportunities = get_all_opportunities(candidates)

    first = opportunities[0]

    assert "asteroid_id" in first
    assert "station_id" in first
    assert "opportunity_id" in first
    assert "arrival_time" in first
    assert "material_a" in first
    assert "material_b" in first
    assert "material_c" in first
