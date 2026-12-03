
import json
from pathlib import Path


def load_candidates():
    project_dir = Path(__file__).resolve().parent.parent
    file_path = project_dir / "data" / "candidates.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        candidates = json.load(file)

    return candidates


def get_all_opportunities(candidates):
    all_opportunities = []

    for asteroid_id, stations in candidates.items():
        for station_id, opportunities in stations.items():

            for index, opportunity in enumerate(opportunities, start=1):

                arrival_time, material_a, material_b, material_c = opportunity

                item = {
                    "asteroid_id": int(asteroid_id),
                    "station_id": int(station_id),
                    "opportunity_id": index,
                    "arrival_time": arrival_time,
                    "material_a": material_a,
                    "material_b": material_b,
                    "material_c": material_c
                }

                all_opportunities.append(item)

    return all_opportunities

