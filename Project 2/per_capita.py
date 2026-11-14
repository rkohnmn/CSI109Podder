"""
Author: Robert Thomas Kohn
Date: November 13, 2026
Description: Compare raw UFO report counts with reports per million residents.
Code of honesty: I have not copied from any source without proper citation.
"""

import os

from analysis import count_by, load_records, top_n


# --- Constants ---

UFO_FILENAME = "ufo-sightings.csv"
POPULATION_FILENAME = "state_populations.csv"


# --- Functions ---


def load_populations(filename):
    """Return a dictionary of state populations and report unusable rows."""
    populations = {}
    rows_skipped = 0

    # 1. Check that the population file exists
    if not os.path.exists(filename):
        print(f"File not found: {filename}. Place it in the project folder.")
        return populations

    # 2. Read the state and population columns
    with open(filename, "r", encoding="utf-8") as file:
        lines = file.readlines()

    if not lines:
        print(f"The file is empty: {filename}")
        return populations

    for line in lines[1:]:
        fields = line.strip().split(",")
        if len(fields) != 2:
            rows_skipped += 1
            continue

        state = fields[0].upper()
        try:
            population = int(fields[1])
        except ValueError:
            rows_skipped += 1
            continue

        if state == "" or population <= 0:
            rows_skipped += 1
            continue

        populations[state] = population

    print(f"Population records loaded: {len(populations)}")
    print(f"Population rows skipped: {rows_skipped}")
    return populations


def main():
    """Print the top ten states by raw reports and by reports per million."""
    # 1. Load UFO reports and state populations
    records = load_records(UFO_FILENAME)
    populations = load_populations(POPULATION_FILENAME)
    if not records or not populations:
        return

    state_counts = count_by(records, "state")
    reports_per_million = {}
    states_without_population = 0

    # 2. Calculate the decade's report count per million residents
    for state in state_counts:
        if state not in populations:
            states_without_population += 1
            continue

        reports_per_million[state] = (
            state_counts[state] / populations[state] * 1000000)

    print("\nPART 4: RAW COUNTS VERSUS PER-CAPITA COUNTS")
    print(f"States without a usable population: {states_without_population}")
    print("Rates use the supplied population figures and all reports from 2013-2022.")

    # 3. Rank states independently by total reports and by per-capita rate
    top_raw = top_n(state_counts, 10)
    top_per_capita = top_n(reports_per_million, 10)

    print("\nTop ten states by reports per million residents:")
    for rank, pair in enumerate(top_per_capita, start=1):
        print(f"  {rank:>2}. {pair[0]}: {pair[1]:.2f} reports per million")

    # 4. Display the two different rankings side by side
    print("\nSide-by-side rankings:")
    print(f"{'Rank':>4}  {'Raw state':<9} {'Reports':>8}    "
          f"{'Per-capita state':<16} {'Per million':>11}")
    print("-" * 61)

    for index in range(10):
        raw_state = top_raw[index][0]
        raw_count = top_raw[index][1]
        rate_state = top_per_capita[index][0]
        rate = top_per_capita[index][1]
        print(f"{index + 1:>4}  {raw_state:<9} {raw_count:>8,}    "
              f"{rate_state:<16} {rate:>11.2f}")

    print("Thank you for using the UFO population comparison program!")


if __name__ == "__main__":
    main()
