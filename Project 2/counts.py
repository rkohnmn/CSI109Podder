"""
Author: Robert Thomas Kohn
Date: November 13, 2026
Description: Count UFO reports by year and state and summarize time and duration.
Code of honesty: I have not copied from any source without proper citation.
"""

from analysis import count_by, load_records, summarize_durations, top_n


# --- Constants ---

UFO_FILENAME = "ufo-sightings.csv"


# --- Functions ---


def main():
    """Print the five counting results and the missing-shape context."""
    # 1. Load the records with the corrected state codes
    records = load_records(UFO_FILENAME)
    if not records:
        return

    total_records = len(records)
    print("\nPART 2: COUNTING")

    # 2. Count reports in each year and print them in chronological order
    year_counts = {}
    for record in records:
        year = record["date"][:4]
        if year not in year_counts:
            year_counts[year] = 1
        else:
            year_counts[year] += 1

    print("\n1. Reports by year:")
    for year in sorted(year_counts):
        print(f"   {year}: {year_counts[year]:,}")

    # 3. Find the ten states with the highest raw counts
    state_counts = count_by(records, "state")
    top_states = top_n(state_counts, 10)
    print("\n2. Top ten states by total reports:")
    for rank, pair in enumerate(top_states, start=1):
        print(f"   {rank:>2}. {pair[0]}: {pair[1]:,}")

    # 4. Find the nighttime fraction using all reports as the denominator
    day_part_counts = count_by(records, "day_part")
    night_count = day_part_counts.get("night", 0)
    night_fraction = night_count / total_records
    missing_day_part = total_records - sum(day_part_counts.values())

    print("\n3. Sightings reported at night:")
    print(f"   {night_count:,} / {total_records:,} = {night_fraction:.4f}")
    print(f"   Percentage: {night_fraction * 100:.2f}%")
    print(f"   Missing day_part values: {missing_day_part:,}")

    # 5. Count light reports and the missing, unknown, and other shapes
    shape_counts = count_by(records, "shape")
    light_count = shape_counts.get("light", 0)
    light_fraction = light_count / total_records
    missing_shapes = total_records - sum(shape_counts.values())
    unknown_shapes = shape_counts.get("unknown", 0)
    other_shapes = shape_counts.get("other", 0)

    print("\n4. Sightings described as a light:")
    print(f"   {light_count:,} / {total_records:,} = {light_fraction:.4f}")
    print(f"   Percentage: {light_fraction * 100:.2f}%")
    print(f"   Shape context: {missing_shapes:,} blank, "
          f"{unknown_shapes:,} unknown, {other_shapes:,} other")

    # 6. Calculate the mean duration after excluding unusable values
    used, skipped, mean_seconds, min_seconds, max_seconds = (
        summarize_durations(records))

    print("\n5. Mean duration for plausible reports:")
    if used == 0:
        print("   No usable durations were found.")
    else:
        print(f"   Mean: {mean_seconds / 60:.2f} minutes")
        print(f"   Records included: {used:,}")
        print(f"   Records excluded: {skipped:,}")
        print(f"   Valid range: {min_seconds:.1f} to {max_seconds:.1f} seconds")

    print("Thank you for using the UFO counting program!")


if __name__ == "__main__":
    main()
