"""
Author: Robert Thomas Kohn
Date: November 13, 2026
Description: Load, clean, count, and summarize UFO sighting reports in a CSV file.
Code of honesty: I have not copied from any source without proper citation.
"""

import os


# --- Constants ---

UFO_FILENAME = "ufo-sightings.csv"
SUMMARY_FILENAME = "summary.csv"


# --- Functions ---


def load_records(filename):
    """Return UFO records with uppercase states and report any fixes or skipped rows."""
    records = []
    state_codes_fixed = 0
    rows_skipped = 0

    # 1. Check whether the file exists before trying to open it
    if not os.path.exists(filename):
        print(f"File not found: {filename}. Place it in the project folder.")
        return records

    # 2. Read every line and separate the column names
    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except OSError as e:
        print(f"Could not read {filename}: {e}")
        return records

    if not lines:
        print(f"The file is empty: {filename}")
        return records

    header = lines[0].strip().split(",")

    # 3. Turn each data row into a dictionary
    for line in lines[1:]:
        fields = line.strip().split(",")

        if len(fields) != len(header):
            rows_skipped += 1
            continue

        record = {}
        for index in range(len(header)):
            record[header[index]] = fields[index]

        # 4. Correct mixed-case state abbreviations
        original_state = record["state"]
        record["state"] = original_state.upper()
        if record["state"] != original_state:
            state_codes_fixed += 1

        records.append(record)

    print(f"State codes fixed: {state_codes_fixed}")
    print(f"Malformed rows skipped: {rows_skipped}")
    return records


def count_state_corrections(filename):
    """Return the number of state values that need uppercase correction."""
    with open(filename, "r", encoding="utf-8") as file:
        lines = file.readlines()

    if not lines:
        return 0

    header = lines[0].strip().split(",")
    state_index = header.index("state")
    corrections = 0

    for line in lines[1:]:
        fields = line.strip().split(",")
        if len(fields) == len(header):
            state = fields[state_index]
            if state != state.upper():
                corrections += 1

    return corrections


def parse_duration(text):
    """Return seconds as a float if the duration is between 1 and 86400."""
    if text is None or text.strip() == "":
        return None

    try:
        seconds = float(text)
    except (ValueError, TypeError):
        return None

    if not 1 <= seconds <= 86400:
        return None

    return seconds


def count_by(records, field):
    """Return counts for nonblank values of a specified record field."""
    counts = {}

    for record in records:
        value = record.get(field, "")
        if value == "":
            continue

        if value not in counts:
            counts[value] = 1
        else:
            counts[value] += 1

    return counts


def top_n(counts, n):
    """Return up to n largest [key, count] pairs using the best-so-far method."""
    picked = []
    results = []

    # 1. Search again for the largest remaining entry at each rank
    for rank in range(n):
        best_key = None
        best_count = None

        for key in counts:
            if key not in picked:
                if best_key is None or counts[key] > best_count:
                    best_key = key
                    best_count = counts[key]

        if best_key is None:
            break

        picked.append(best_key)
        results.append([best_key, best_count])

    return results


def summarize_durations(records):
    """Return used, skipped, mean, minimum, and maximum duration in seconds."""
    count_used = 0
    count_skipped = 0
    duration_total = 0.0
    shortest_duration = None
    longest_duration = None

    # 1. Parse each duration and keep only plausible values
    for record in records:
        seconds = parse_duration(record["duration_seconds"])

        if seconds is None:
            count_skipped += 1
            continue

        count_used += 1
        duration_total += seconds

        if shortest_duration is None or seconds < shortest_duration:
            shortest_duration = seconds
        if longest_duration is None or seconds > longest_duration:
            longest_duration = seconds

    # 2. Avoid dividing by zero when there are no valid durations
    if count_used == 0:
        return (0, count_skipped, None, None, None)

    mean_duration = duration_total / count_used
    return (count_used, count_skipped, mean_duration,
            shortest_duration, longest_duration)


def main():
    """Summarize the UFO data and write the findings to summary.csv."""
    # 1. Load records from the UFO sightings file
    records = load_records(UFO_FILENAME)
    if not records:
        return

    total_records = len(records)
    summary_rows = []
    summary_rows.append(["records_loaded", total_records])
    summary_rows.append(["state_codes_fixed", count_state_corrections(UFO_FILENAME)])

    dates = []
    for record in records:
        dates.append(record["date"])

    summary_rows.append(["date_earliest", min(dates)])
    summary_rows.append(["date_latest", max(dates)])

    # 2. Count missing values in the four requested fields
    for field in ["city", "shape", "duration_seconds", "day_part"]:
        missing_count = 0
        for record in records:
            if record[field] == "":
                missing_count += 1

        missing_percent = missing_count / total_records * 100
        summary_rows.append([f"{field}_missing", missing_count])
        summary_rows.append([f"{field}_missing_percent", f"{missing_percent:.2f}"])

    # 3. Record the shape and state categories
    state_counts = count_by(records, "state")
    shape_counts = count_by(records, "shape")
    summary_rows.append(["distinct_states", len(state_counts)])
    summary_rows.append(["distinct_shapes_nonblank", len(shape_counts)])
    missing_shapes = total_records - sum(shape_counts.values())
    shape_includes_blank = 0
    if missing_shapes > 0:
        shape_includes_blank = 1
    summary_rows.append(["distinct_shapes_including_blank",
                         len(shape_counts) + shape_includes_blank])
    summary_rows.append(["shape_unknown", shape_counts.get("unknown", 0)])
    summary_rows.append(["shape_other", shape_counts.get("other", 0)])
    summary_rows.append(["shape_light", shape_counts.get("light", 0)])

    # 4. Count reports by year and state
    year_counts = {}
    for record in records:
        year = record["date"][:4]
        if year not in year_counts:
            year_counts[year] = 1
        else:
            year_counts[year] += 1

    for year in sorted(year_counts):
        summary_rows.append([f"year_{year}", year_counts[year]])

    for rank, pair in enumerate(top_n(state_counts, 10), start=1):
        summary_rows.append([f"top_state_{rank}_code", pair[0]])
        summary_rows.append([f"top_state_{rank}_count", pair[1]])

    # 5. Summarize reports at night and reports describing a light
    night_count = count_by(records, "day_part").get("night", 0)
    light_count = shape_counts.get("light", 0)
    summary_rows.append(["night_count", night_count])
    summary_rows.append(["night_fraction", f"{night_count / total_records:.6f}"])
    summary_rows.append(["light_fraction", f"{light_count / total_records:.6f}"])

    # 6. Summarize usable durations and their exclusions
    count_used, count_skipped, mean_seconds, min_seconds, max_seconds = (
        summarize_durations(records))
    summary_rows.append(["duration_count_used", count_used])
    summary_rows.append(["duration_count_skipped", count_skipped])
    summary_rows.append(["duration_mean_seconds", f"{mean_seconds:.4f}"])
    summary_rows.append(["duration_mean_minutes", f"{mean_seconds / 60:.4f}"])
    summary_rows.append(["duration_min_seconds", f"{min_seconds:.1f}"])
    summary_rows.append(["duration_max_seconds", f"{max_seconds:.1f}"])

    # 7. Write the two-column CSV without using pandas
    with open(SUMMARY_FILENAME, "w", encoding="utf-8") as file:
        file.write("metric,value\n")
        for metric, value in summary_rows:
            file.write(f"{metric},{value}\n")

    print(f"Records included: {total_records:,}")
    print(f"Shape reports missing: {missing_shapes:,}")
    print(f"Shape reports marked unknown: {shape_counts.get('unknown', 0):,}")
    print(f"Shape reports marked other: {shape_counts.get('other', 0):,}")
    print(f"Duration records used: {count_used:,}")
    print(f"Duration records skipped: {count_skipped:,}")
    print(f"Mean valid duration: {mean_seconds / 60:.2f} minutes")
    print(f"Summary written to {SUMMARY_FILENAME}")
    print("Thank you for using the UFO data summary program!")


if __name__ == "__main__":
    main()
