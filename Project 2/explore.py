"""
Author: Robert Thomas Kohn
Date: November 13, 2026
Description: Load UFO reports and describe dates, missing fields, and categories.
Code of honesty: I have not copied from any source without proper citation.
"""

import os


# --- Constants ---

UFO_FILENAME = "ufo-sightings.csv"


# --- Functions ---


def main():
    """Read the UFO CSV and print a description of the records."""
    # 1. Confirm that the data file exists
    if not os.path.exists(UFO_FILENAME):
        print(f"File not found: {UFO_FILENAME}. Place it in the project folder.")
        return

    # 2. Read the file and split the header into field names
    with open(UFO_FILENAME, "r", encoding="utf-8") as file:
        lines = file.readlines()

    if not lines:
        print(f"The file is empty: {UFO_FILENAME}")
        return

    header = lines[0].strip().split(",")
    records = []
    state_codes_fixed = 0
    malformed_rows_skipped = 0

    # 3. Make one dictionary for each row and standardize its state
    for line in lines[1:]:
        fields = line.strip().split(",")
        if len(fields) != len(header):
            malformed_rows_skipped += 1
            continue

        record = {}
        for index in range(len(header)):
            record[header[index]] = fields[index]

        original_state = record["state"]
        record["state"] = original_state.upper()
        if original_state != record["state"]:
            state_codes_fixed += 1

        records.append(record)

    if not records:
        print("There were no usable UFO records in the file.")
        return

    # 4. Report record counts and the first and last dates
    total_records = len(records)
    dates = []
    for record in records:
        dates.append(record["date"])

    print("PART 1: LOAD AND DESCRIBE")
    print(f"Records loaded: {total_records:,}")
    print(f"State codes fixed: {state_codes_fixed}")
    print(f"Malformed rows skipped: {malformed_rows_skipped}")
    print(f"Earliest sighting: {min(dates)}")
    print(f"Latest sighting: {max(dates)}")

    # 5. Count each requested missing field and calculate its percentage
    print("\nMissing field values:")
    for field in ["city", "shape", "duration_seconds", "day_part"]:
        missing_count = 0
        for record in records:
            if record[field] == "":
                missing_count += 1

        missing_percent = missing_count / total_records * 100
        print(f"  {field:<18} {missing_count:>6,} ({missing_percent:.2f}%)")

    # 6. Find the distinct state and shape values, including blank shapes
    distinct_states = []
    distinct_shapes = []
    unknown_shapes = 0
    other_shapes = 0

    for record in records:
        state = record["state"]
        shape = record["shape"]

        if state not in distinct_states:
            distinct_states.append(state)
        if shape not in distinct_shapes:
            distinct_shapes.append(shape)

        if shape == "unknown":
            unknown_shapes += 1
        elif shape == "other":
            other_shapes += 1

    print(f"\nDistinct state codes: {len(distinct_states)}")
    print(f"Distinct shape values (including blank): {len(distinct_shapes)}")
    print(f"Distinct nonblank shape values: {len(distinct_shapes) - 1}")
    print(f"Shape recorded as unknown: {unknown_shapes:,}")
    print(f"Shape recorded as other: {other_shapes:,}")
    print("Thank you for using the UFO exploration program!")


if __name__ == "__main__":
    main()
