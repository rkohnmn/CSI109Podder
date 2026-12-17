"""
Author: Robert Thomas Kohn
Date: December 7, 2026
Description: Fetches, caches, cleans, and analyzes World Bank life expectancy data
             (2000-2024) across income groups and regions.
Code of honesty: I have not copied from any source without proper citation.
"""

import os
import math
import requests
import pandas as pd
import matplotlib.pyplot as plt


# --- Constants ---

# Resolve paths relative to this file, regardless of the working directory.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COUNTRY_URL = "https://api.worldbank.org/v2/country"
INDICATOR_URL = "https://api.worldbank.org/v2/country/all/indicator/SP.DYN.LE00.IN"
# GNI per capita, Atlas method (current US$).
GNI_URL = "https://api.worldbank.org/v2/country/all/indicator/NY.GNP.PCAP.CD"
DATE_RANGE = "2000:2024"
PER_PAGE = 100
REQUEST_TIMEOUT = 45
MAX_RETRIES = 2
CACHE_FILENAME = os.path.join(BASE_DIR, "life_expectancy_raw.csv")
# Keep 2024 GNI in its own cache so the 25-year life expectancy CSV stays untouched
GNI_CACHE_FILENAME = os.path.join(BASE_DIR, "gni_per_capita_2024_raw.csv")
MIN_REGION_COUNTRIES = 10

# Use the same income-group order in tables and legends.
INCOME_ORDER = [
    "High income",
    "Upper middle income",
    "Lower middle income",
    "Low income",
]

CHART_TRENDS = os.path.join(BASE_DIR, "life_expectancy_trends.png")
CHART_HISTOGRAM = os.path.join(BASE_DIR, "life_expectancy_histogram.png")
CHART_REGIONS = os.path.join(BASE_DIR, "regional_life_expectancy_2024.png")
CHART_SCATTER = os.path.join(BASE_DIR, "life_expectancy_vs_income_2024.png")


# --- Functions ---


def fetch_json_page(url, params):
    """Fetch one JSON page from the World Bank API with timeout and status checks."""
    response = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            break
        except requests.exceptions.Timeout:
            if attempt < MAX_RETRIES:
                print(f"Timeout on {url}; retrying...")
            else:
                print(f"Error: Request timed out after {REQUEST_TIMEOUT} seconds for {url}")
                return None
        except requests.exceptions.RequestException as err:
            print(f"Error: Network request failed for {url}: {err}")
            return None

    if response.status_code != 200:
        print(f"Error: HTTP {response.status_code} returned by {url}")
        return None

    # World Bank wraps results in a two-item list: [page_info, records]
    try:
        payload = response.json()
    except ValueError as err:
        print(f"Error: Invalid JSON from {url}: {err}")
        return None

    if (
        not isinstance(payload, list)
        or len(payload) != 2
        or not isinstance(payload[0], dict)
        or not isinstance(payload[1], list)
        or not all(isinstance(record, dict) for record in payload[1])
    ):
        print(f"Error: Unexpected API response from {url}: {payload}")
        return None

    return payload


def fetch_country_metadata():
    """Return a dictionary mapping ISO3 codes to (region, income_group) tuples."""
    metadata = {}
    page = 1

    while True:
        params = {
            "format": "json",
            "per_page": PER_PAGE,
            "page": page,
        }
        payload = fetch_json_page(COUNTRY_URL, params)
        if payload is None:
            return None

        meta_info = payload[0]
        countries = payload[1]

        for entry in countries:
            iso3 = entry.get("id", "")
            region_name = entry.get("region", {}).get("value", "Unknown")
            income_name = entry.get("incomeLevel", {}).get("value", "Unknown")
            if iso3:
                metadata[iso3] = (region_name, income_name)

        total_pages = meta_info.get("pages", 1)
        if page >= total_pages:
            break
        page += 1

    return metadata


def fetch_life_expectancy_data(cache_file=CACHE_FILENAME):
    """Load cached life expectancy CSV if present, otherwise fetch from the World Bank API."""
    cache_name = os.path.basename(cache_file)

    # Reuse the cached CSV on repeat runs so charts can be tuned without re-downloading
    if os.path.exists(cache_file):
        print(f"Loading cached data from {cache_name}...")
        try:
            cached_df = pd.read_csv(cache_file)
            print(f"Loaded {len(cached_df):,} cached rows.")
            return cached_df
        except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as err:
            print(f"Error: Could not read cache file {cache_name}: {err}")
            return None

    print("No cache file found. Fetching country metadata from World Bank API...")
    country_meta = fetch_country_metadata()
    if country_meta is None:
        print("Aborting fetch because country metadata failed to load.")
        return None

    print(f"Fetching life expectancy records ({DATE_RANGE}) in pages of {PER_PAGE}...")
    rows = []
    page = 1

    # Request one page at a time because large page sizes cause API timeouts
    while True:
        params = {
            "format": "json",
            "date": DATE_RANGE,
            "per_page": PER_PAGE,
            "page": page,
        }
        payload = fetch_json_page(INDICATOR_URL, params)
        if payload is None:
            print(f"Aborting fetch on page {page}.")
            return None

        meta_info = payload[0]
        records = payload[1]

        for item in records:
            iso3 = item.get("countryiso3code", "")
            country_name = item.get("country", {}).get("value", "")
            year_value = item.get("date", "")
            life_value = item.get("value")

            if iso3 in country_meta:
                region_name, income_name = country_meta[iso3]
            else:
                region_name = "Unknown"
                income_name = "Unknown"

            rows.append({
                "country": country_name,
                "iso3": iso3,
                "year": year_value,
                "life_exp": life_value,
                "region": region_name,
                "income_group": income_name,
            })

        total_pages = meta_info.get("pages", 1)
        print(f"  Fetched page {page} of {total_pages} ({len(rows):,} rows so far)")
        if page >= total_pages:
            break
        page += 1

    # Save the raw API pull before cleaning so every run starts from the same snapshot
    raw_df = pd.DataFrame(rows)
    raw_df.to_csv(cache_file, index=False)
    print(f"Saved {len(raw_df):,} raw rows to {cache_name}.")
    return raw_df


def fetch_gni_2024_data(cache_file=GNI_CACHE_FILENAME):
    """Load cached 2024 GNI per capita CSV if present, otherwise fetch from the World Bank API."""
    # Request GNI for 2024 only.
    cache_name = os.path.basename(cache_file)

    if os.path.exists(cache_file):
        print(f"Loading cached 2024 income data from {cache_name}...")
        try:
            cached_df = pd.read_csv(cache_file)
            print(f"Loaded {len(cached_df):,} cached 2024 income rows.")
            return cached_df
        except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as err:
            print(f"Error: Could not read cache file {cache_name}: {err}")
            return None

    print("No 2024 income cache found. Fetching GNI per capita from World Bank API...")
    rows = []
    page = 1

    while True:
        params = {
            "format": "json",
            "date": "2024",
            "per_page": PER_PAGE,
            "page": page,
        }
        payload = fetch_json_page(GNI_URL, params)
        if payload is None:
            print(f"Aborting 2024 GNI fetch on page {page}.")
            return None

        meta_info = payload[0]
        records = payload[1]

        for item in records:
            rows.append({
                "iso3": item.get("countryiso3code", ""),
                "gni_per_capita": item.get("value"),
            })

        total_pages = meta_info.get("pages", 1)
        if page >= total_pages:
            break
        page += 1

    gni_df = pd.DataFrame(rows)
    gni_df.to_csv(cache_file, index=False)
    print(f"Saved {len(gni_df):,} raw 2024 income rows to {cache_name}.")
    return gni_df


def inspect_raw_data(df):
    """Print initial shape, head, info, and missing-value counts for Step 1 inspection."""
    print("\n" + "=" * 70)
    print("STEP 1: INITIAL DATA INSPECTION")
    print("=" * 70)
    print(f"Raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print("\nFirst 5 rows:")
    print(df.head())
    print("\nColumn info:")
    df.info()
    print("\nMissing values per column:")
    print(df.isna().sum())


def clean_life_expectancy_data(df):
    """Clean types, remove World Bank aggregate rows, drop missing values, and print counts."""
    print("\n" + "=" * 70)
    print("STEP 2: DOCUMENTED DATA CLEANING")
    print("=" * 70)

    cleaned = df.copy()
    start_count = len(cleaned)
    print(f"Started with {start_count:,} raw rows.")

    # Strip leading and trailing whitespace so identical labels do not split into separate groups
    for col in ["country", "iso3", "region", "income_group"]:
        cleaned[col] = cleaned[col].fillna("").astype(str).str.strip()

    cleaned["year"] = pd.to_numeric(cleaned["year"], errors="coerce")
    cleaned["life_exp"] = pd.to_numeric(cleaned["life_exp"], errors="coerce")
    print(f"Missing life_exp after numeric conversion: {cleaned['life_exp'].isna().sum()}")

    # Remove summary categories whose indicator records have blank ISO3 codes.
    blank_iso_count = int((cleaned["iso3"] == "").sum())
    cleaned = cleaned[cleaned["iso3"] != ""]
    print(
        f"Dropped {blank_iso_count:,} rows with blank ISO3 codes "
        f"(World Bank aggregate tier entries). Remaining: {len(cleaned):,}"
    )

    # Drop "Aggregates" rows like "Africa Eastern and Southern" because they are regional totals
    agg_count = int((cleaned["region"] == "Aggregates").sum())
    cleaned = cleaned[cleaned["region"] != "Aggregates"]
    print(
        f"Dropped {agg_count:,} rows where region == 'Aggregates' "
        f"(regional/world totals). Remaining: {len(cleaned):,}"
    )

    # Drop remaining missing life expectancy values before validation.
    missing_life_count = int(cleaned["life_exp"].isna().sum())
    cleaned = cleaned.dropna(subset=["life_exp"]).copy()
    print(
        f"Dropped {missing_life_count:,} rows with missing life_exp. "
        f"Remaining: {len(cleaned):,}"
    )

    if not cleaned["life_exp"].map(math.isfinite).all():
        raise ValueError("Non-finite life expectancy in cleaned data.")
    if cleaned["life_exp"].lt(0).any():
        raise ValueError("Negative life expectancy in cleaned data.")
    if not cleaned["income_group"].isin(INCOME_ORDER).all():
        raise ValueError("Missing or unexpected income group in cleaned data.")
    if cleaned["region"].isin(["", "Unknown"]).any():
        raise ValueError("Missing region in cleaned data.")

    # Reject invalid years rather than silently truncating or losing records.
    years = cleaned["year"]
    if years.isna().any() or not years.between(2000, 2024).all() or (years % 1 != 0).any():
        raise ValueError("Invalid year in cleaned life expectancy data.")
    cleaned["year"] = years.astype(int)
    if cleaned.duplicated(["iso3", "year"]).any():
        raise ValueError("Duplicate country-year records in life expectancy data.")
    country_count = cleaned["iso3"].nunique()
    print(
        f"Final clean dataset: {len(cleaned):,} country-year rows across "
        f"{country_count} countries ({cleaned['year'].min()}-{cleaned['year'].max()})."
    )
    return cleaned


def analyze_convergence(df):
    """Compute grouped life expectancy summaries with counts and filter small regional groups."""
    print("\n" + "=" * 70)
    print("STEP 3: GROUPBY ANALYSIS AND CONVERGENCE CHECK")
    print("=" * 70)

    by_year_income = (
        df.groupby(["year", "income_group"])["life_exp"]
        .agg(["count", "mean"])
        .reset_index()
    )

    print("\nMean life expectancy by income group at key benchmark years (with n= countries):")
    print(f"{'Income Group':<22} {'Year':>6} {'n':>5} {'Mean (yrs)':>12}")
    print("-" * 48)
    for year in [2000, 2010, 2019, 2021, 2024]:
        subset = by_year_income[by_year_income["year"] == year]
        for group in INCOME_ORDER:
            match = subset[subset["income_group"] == group]
            if not match.empty:
                n_val = int(match["count"].iloc[0])
                mean_val = float(match["mean"].iloc[0])
                print(f"{group:<22} {year:>6} {n_val:>5} {mean_val:>12.2f}")

    print("\nHigh-income vs. Low-income life expectancy gap:")
    gaps = {}
    for year in [2000, 2019, 2021, 2024]:
        high_row = by_year_income[
            (by_year_income["year"] == year)
            & (by_year_income["income_group"] == "High income")
        ]
        low_row = by_year_income[
            (by_year_income["year"] == year)
            & (by_year_income["income_group"] == "Low income")
        ]
        if high_row.empty or low_row.empty:
            raise ValueError(f"Missing high- or low-income data for {year}.")
        high_mean = float(high_row["mean"].iloc[0])
        low_mean = float(low_row["mean"].iloc[0])
        gap = high_mean - low_mean
        gaps[year] = gap
        print(
            f"  {year}: High = {high_mean:.2f} (n={int(high_row['count'].iloc[0])}), "
            f"Low = {low_mean:.2f} (n={int(low_row['count'].iloc[0])}), "
            f"Gap = {gap:.2f} years"
        )

    gap_change = gaps[2000] - gaps[2024]
    if gap_change >= 0:
        print(f"  Gap narrowed by {gap_change:.2f} years from 2000 to 2024.")
    else:
        print(f"  Gap widened by {-gap_change:.2f} years from 2000 to 2024.")

    df_2000 = df[df["year"] == 2000].copy()
    df_2024 = df[df["year"] == 2024].copy()
    if df_2000.empty or df_2024.empty:
        raise ValueError("Missing data for 2000 or 2024.")
    min_2000 = df_2000.loc[df_2000["life_exp"].idxmin()]
    max_2000 = df_2000.loc[df_2000["life_exp"].idxmax()]
    min_2024 = df_2024.loc[df_2024["life_exp"].idxmin()]
    max_2024 = df_2024.loc[df_2024["life_exp"].idxmax()]

    print(
        f"\n2000 spread (n={len(df_2000)}): mean={df_2000['life_exp'].mean():.2f}, "
        f"std={df_2000['life_exp'].std():.2f}, "
        f"min={min_2000['life_exp']:.2f} ({min_2000['country']}), "
        f"max={max_2000['life_exp']:.2f} ({max_2000['country']})"
    )
    print(
        f"2024 spread (n={len(df_2024)}): mean={df_2024['life_exp'].mean():.2f}, "
        f"std={df_2024['life_exp'].std():.2f}, "
        f"min={min_2024['life_exp']:.2f} ({min_2024['country']}), "
        f"max={max_2024['life_exp']:.2f} ({max_2024['country']})"
    )

    # Print the country examples and distribution counts used in the report.
    for year, subset in [(2000, df_2000), (2024, df_2024)]:
        print(f"  {year}: below 55 years = {(subset['life_exp'] < 55).sum()}, "
              f"below 60 years = {(subset['life_exp'] < 60).sum()}")
    endpoints = df.pivot(index="iso3", columns="year", values="life_exp")
    names = df.drop_duplicates("iso3").set_index("iso3")["country"]
    for first, last, codes in [
        (2000, 2024, ["MWI", "RWA", "UGA"]),
        (2019, 2021, ["BOL", "PRY"]),
    ]:
        if first not in endpoints or last not in endpoints:
            continue
        for code in codes:
            if code in endpoints.index:
                a, b = endpoints.loc[code, [first, last]]
                if pd.notna(a) and pd.notna(b):
                    print(f"  {names[code]} ({first}-{last}): "
                          f"{a:.2f} to {b:.2f}; change {b-a:+.2f} years")
    print("\n2020 income group means:")
    print(by_year_income[by_year_income["year"] == 2020].to_string(index=False))

    # Group 2024 data by region, then filter out small regions (n < MIN_REGION_COUNTRIES)
    region_all = (
        df_2024.groupby("region")["life_exp"]
        .agg(["count", "mean"])
        .sort_values(by="mean", ascending=False)
    )
    print("\n2024 life expectancy by region (ALL regions before small-group filter):")
    print(region_all)

    excluded_regions = region_all[region_all["count"] < MIN_REGION_COUNTRIES]
    region_filtered = region_all[region_all["count"] >= MIN_REGION_COUNTRIES].copy()

    print(
        f"\nFiltered out {len(excluded_regions)} small region(s) with fewer than "
        f"{MIN_REGION_COUNTRIES} countries:"
    )
    for reg_name, row in excluded_regions.iterrows():
        print(f"  Excluded: {reg_name} (n={int(row['count'])}, mean={row['mean']:.2f})")

    print("\n2024 life expectancy by region (AFTER small-group filter):")
    print(region_filtered)

    return by_year_income, region_filtered, df_2000, df_2024


def prepare_income_scatter_data(df_2024, gni_df):
    """Merge 2024 life expectancy with numeric GNI per capita and print match counts."""
    gni_clean = gni_df.copy()
    gni_clean["iso3"] = gni_clean["iso3"].fillna("").astype(str).str.strip()
    gni_clean["gni_per_capita"] = pd.to_numeric(
        gni_clean["gni_per_capita"], errors="coerce"
    )
    gni_clean = gni_clean[gni_clean["iso3"] != ""]

    # Join by ISO3; duplicate codes would inflate the scatter plot's country count.
    merged = pd.merge(df_2024, gni_clean, on="iso3", how="left", validate="one_to_one")
    missing_gni = int(merged["gni_per_capita"].isna().sum())
    scatter_df = merged.dropna(subset=["gni_per_capita"]).copy()
    if not scatter_df["gni_per_capita"].map(math.isfinite).all():
        raise ValueError("Non-finite GNI per capita in scatter data.")
    if scatter_df["gni_per_capita"].lt(0).any():
        raise ValueError("Negative GNI per capita in scatter data.")
    if not scatter_df["income_group"].isin(INCOME_ORDER).all():
        raise ValueError("Unexpected income group in scatter data.")

    print(
        f"\n2024 income scatter data: started with {len(merged)} countries, "
        f"dropped {missing_gni} missing 2024 GNI per capita. "
        f"Remaining: {len(scatter_df)}"
    )

    if scatter_df.empty:
        raise ValueError("No countries have both 2024 life expectancy and GNI data.")
    print("\nCountries without 2024 GNI per capita:")
    print(merged.loc[merged["gni_per_capita"].isna(), "country"].to_string(index=False))
    print("\nMatched entries by income group:")
    print(scatter_df["income_group"].value_counts().reindex(INCOME_ORDER, fill_value=0))
    corr = scatter_df["gni_per_capita"].corr(scatter_df["life_exp"])
    min_gni = scatter_df.loc[scatter_df["gni_per_capita"].idxmin()]
    max_gni = scatter_df.loc[scatter_df["gni_per_capita"].idxmax()]
    print(f"  Correlation (GNI per capita vs. life_exp): r = {corr:.2f}")
    print(
        f"  Lowest GNI: {min_gni['country']} (${min_gni['gni_per_capita']:,.0f}, "
        f"{min_gni['life_exp']:.2f} yrs)"
    )
    print(
        f"  Highest GNI: {max_gni['country']} (${max_gni['gni_per_capita']:,.0f}, "
        f"{max_gni['life_exp']:.2f} yrs)"
    )

    return scatter_df


def plot_income_trends(by_year_income):
    """Save Chart 1: Line chart of mean life expectancy over time by income group."""
    plt.figure(figsize=(10, 5))

    for group in INCOME_ORDER:
        sub = by_year_income[by_year_income["income_group"] == group].sort_values("year")
        if sub.empty:
            continue
        min_n = int(sub["count"].min())
        max_n = int(sub["count"].max())
        n_countries = str(min_n) if min_n == max_n else f"{min_n}-{max_n}"
        plt.plot(
            sub["year"],
            sub["mean"],
            marker="o",
            label=f"{group} (n={n_countries})",
        )

    plt.title("Mean Life Expectancy by World Bank Income Group (2000-2024)")
    plt.xlabel("Year")
    plt.ylabel("Mean Life Expectancy at Birth (Years)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_TRENDS, dpi=150)
    plt.close()
    print(f"Saved Chart 1: {os.path.basename(CHART_TRENDS)}")


def plot_distribution_histogram(df_2000, df_2024):
    """Save Chart 2: Histogram comparing country life expectancy distributions in 2000 and 2024."""
    plt.figure(figsize=(10, 5))

    # Share identical 2-year bins across both years so distribution shifts compare fairly
    # Include every observed value, even if a later data release changes the range.
    lo = min(40, 2 * math.floor(min(df_2000["life_exp"].min(),
                                  df_2024["life_exp"].min()) / 2))
    hi = max(90, 2 * math.ceil(max(df_2000["life_exp"].max(),
                                 df_2024["life_exp"].max()) / 2))
    bins = range(lo, hi + 2, 2)
    plt.hist(
        df_2000["life_exp"],
        bins=bins,
        alpha=0.55,
        edgecolor="black",
        label=f"2000 (n={len(df_2000)}, mean={df_2000['life_exp'].mean():.1f} yrs)",
    )
    plt.hist(
        df_2024["life_exp"],
        bins=bins,
        alpha=0.55,
        edgecolor="black",
        label=f"2024 (n={len(df_2024)}, mean={df_2024['life_exp'].mean():.1f} yrs)",
    )

    plt.title("Distribution of Country Life Expectancy: 2000 vs. 2024")
    plt.xlabel("Life Expectancy at Birth (Years)")
    plt.ylabel("Number of Countries")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_HISTOGRAM, dpi=150)
    plt.close()
    print(f"Saved Chart 2: {os.path.basename(CHART_HISTOGRAM)}")


def plot_regional_bar_chart(region_filtered):
    """Save Chart 3: Bar chart of 2024 regional mean life expectancy after small-group filtering."""
    # Wrap long World Bank region names across lines so x-axis tick labels do not overlap
    short_names = {
        "Europe & Central Asia": "Europe &\nCentral Asia",
        "Latin America & Caribbean": "Latin America &\nCaribbean",
        "East Asia & Pacific": "East Asia &\nPacific",
        "Middle East, North Africa, Afghanistan & Pakistan": (
            "Middle East, North\nAfrica, Afg. & Pak."
        ),
        "Sub-Saharan Africa": "Sub-Saharan\nAfrica",
    }

    labels = []
    values = []
    for reg_name, row in region_filtered.iterrows():
        display = short_names.get(reg_name, reg_name)
        labels.append(f"{display}\n(n={int(row['count'])})")
        values.append(float(row["mean"]))

    plt.figure(figsize=(10, 5))
    plt.bar(labels, values, edgecolor="black")

    # Use a zero baseline so bar lengths represent the means.
    plt.ylim(bottom=0)

    plt.title(
        f"2024 Mean Life Expectancy by Region (Groups with n >= {MIN_REGION_COUNTRIES})"
    )
    plt.xlabel("World Bank Region")
    plt.ylabel("Mean Life Expectancy at Birth (Years)")
    plt.tight_layout()
    plt.savefig(CHART_REGIONS, dpi=150)
    plt.close()
    print(f"Saved Chart 3: {os.path.basename(CHART_REGIONS)}")


def plot_income_scatter(scatter_df):
    """Save Chart 4: Scatter plot comparing 2024 GNI per capita and life expectancy."""
    plt.figure(figsize=(10, 5))

    for group in INCOME_ORDER:
        sub = scatter_df[scatter_df["income_group"] == group]
        plt.scatter(
            sub["life_exp"],
            sub["gni_per_capita"],
            alpha=0.75,
            edgecolor="black",
            label=f"{group} (n={len(sub)})",
        )

    plt.title(f"2024 GNI per Capita vs. Life Expectancy (n={len(scatter_df)} Countries)")
    plt.xlabel("Life Expectancy at Birth (Years)")
    plt.ylabel("GNI per Capita, Atlas Method (Current US$)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_SCATTER, dpi=150)
    plt.close()
    print(f"Saved Chart 4: {os.path.basename(CHART_SCATTER)}")


def main():
    """Run the full data acquisition, cleaning, analysis, and charting pipeline."""
    raw_df = fetch_life_expectancy_data(CACHE_FILENAME)
    if raw_df is None:
        print("Program stopped because data could not be loaded.")
        return

    gni_df = fetch_gni_2024_data(GNI_CACHE_FILENAME)
    if gni_df is None:
        print("Program stopped because 2024 income data could not be loaded.")
        return

    inspect_raw_data(raw_df)

    clean_df = clean_life_expectancy_data(raw_df)

    by_year_income, region_filtered, df_2000, df_2024 = analyze_convergence(clean_df)
    scatter_df = prepare_income_scatter_data(df_2024, gni_df)

    print("\n" + "=" * 70)
    print("STEP 4: GENERATING CHARTS")
    print("=" * 70)
    plot_income_trends(by_year_income)
    plot_distribution_histogram(df_2000, df_2024)
    plot_regional_bar_chart(region_filtered)
    plot_income_scatter(scatter_df)

    print("\nAnalysis complete. All outputs generated successfully.")


if __name__ == "__main__":
    main()
