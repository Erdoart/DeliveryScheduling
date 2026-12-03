
from src.data_loader import load_candidates, get_all_opportunities

def main():
    candidates = load_candidates()

    print("Dataset u lexua me sukses!")
    print("Numri i asteroidëve:", len(candidates))

    # Shfaqim mundësitë e asteroidit të parë
    asteroid = candidates["1"]

    print("\nMundësitë për asteroidin 1:")

    for station_id, opportunities in asteroid.items():
        print(f"Stacioni {station_id}: {len(opportunities)} mundësi")

    
    total_pairs = 0
    available_pairs = 0
    total_opportunities = 0

    for asteroid_id, stations in candidates.items():
        for station_id, opportunities in stations.items():
            total_pairs += 1

            if len(opportunities) > 0:
                available_pairs += 1

            total_opportunities += len(opportunities)

    print("\nAnaliza e dataset-it:")
    print("Çifte asteroid-stacion:", total_pairs)
    print("Çifte me mundësi:", available_pairs)
    print("Mundësi transportimi gjithsej:", total_opportunities)
    
    
    print("\nShembull i nje mundesie reale:")

    opportunities = candidates["1"]["1"]

    for index, opportunity in enumerate(opportunities, start=1):
        arrival_time, material_a, material_b, material_c = opportunity

        print(f"\nMundesia {index}:")
        print("Koha e arritjes:", arrival_time)
        print("Materiali A:", material_a)
        print("Materiali B:", material_b)
        print("Materiali C:", material_c)
    
        all_opportunities = get_all_opportunities(candidates)

    print("\nNumri i mundesive:", len(all_opportunities))

    print("\nTri mundesite e para:")
    for opportunity in all_opportunities[:3]:
        print(opportunity)

    
    print("\nMundësitë sipas stacioneve:")

    for station_id in range(1, 13):
        station_opportunities = [
            item for item in all_opportunities
            if item["station_id"] == station_id
        ]

        print(
            f"Stacioni {station_id}: "
            f"{len(station_opportunities)} mundësi"
        )

    print("\nAnaliza e kohëve të arritjes sipas stacioneve:")

    for station_id in range(1, 13):
        times = [
            item["arrival_time"]
            for item in all_opportunities
            if item["station_id"] == station_id
        ]

        print(
            f"Stacioni {station_id}: "
            f"Arritja më e hershme: {min(times)}, "
            f"Arritja më e vonshme: {max(times)}"
        )
    
    if __name__ == "__main__":
    windows = create_station_windows()

    for station_id, window in enumerate(windows, start=1):
        print(
            f"Stacioni {station_id}: "
            f{window[0]:.2f} - {window[1]:.2f}"
        )


if __name__ == "__main__":
    main()
