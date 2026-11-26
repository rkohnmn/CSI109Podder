"""
Author: Robert Thomas Kohn
Date: November 20, 2026
Description: Loads, cleans, and analyzes rental listings near campus to uncover trends in pricing, location, and housing types.
Code of honesty: I have not copied from any source without proper citation.
"""

import pandas as pd


# ==============================================================================
# Part 1: Look Before You Analyze
# ==============================================================================

# --- Problem 1 ---
# Load apartments.csv into a DataFrame called apts and inspect shape and initial rows
apts = pd.read_csv("apartments.csv")

print("--- Problem 1 ---")
print("Shape of apts dataset:", apts.shape)
print("\nFirst 5 rows of apts:")
print(apts.head())


# --- Problem 2 ---
# Read .info() to examine column data types and non-null counts
print("\n--- Problem 2 ---")
apts.info()

# Columns with incorrect Dtypes:
# 1. Bedrooms: Currently object (string). It should be numeric (int/float) because it
#    represents a count of bedrooms. It is stored as object because studio apartments
#    are labeled with the text string "Studio".
# 2. Rent: Currently object (string). It should be numeric (float) because it represents
#    monthly rental price in dollars. It is stored as object because entries include
#    currency signs ("$"), commas (","), and text values like "Call for price".
# 3. Distance: Currently object (string). It should be numeric (float) because it represents
#    distance in miles to campus. It is stored as object because entries contain unit
#    suffixes like "mi" and "miles".
# 4. SqFt: Currently float64 (or object if non-numeric values are unparsed) with missing
#    values ("N/A"); it should be purely numeric to allow calculating rent per square foot.


# --- Problem 3 ---
# Check for missing values across all columns
print("\n--- Problem 3 ---")
print("Missing values per column:")
print(apts.isna().sum())

# Missing value summary:
# - SqFt: 15 missing values (recorded as NaN from missing/N/A values in the CSV).
# - Distance: 3 missing values (blank cells in the CSV).
# - Pets: 12 missing values (blank cells in the CSV).
# - Features: 5 missing values (blank cells in the CSV).
# Note: Rent currently reports 0 missing values in isna() because unpriced listings
# contain the text string "Call for price" rather than empty cells.


# --- Problem 4 ---
# Hunt for hidden data quality problems using value_counts()
print("\n--- Problem 4 ---")
print("Neighborhood value counts:")
print(apts["Neighborhood"].value_counts())

print("\nPets value counts:")
print(apts["Pets"].value_counts(dropna=False))

print("\nBedrooms value counts:")
print(apts["Bedrooms"].value_counts())

# Hidden problems identified:
# 1. Neighborhood has whitespace inconsistency: "Downtown " (10 listings) has trailing
#    whitespace and is counted separately from "Downtown" (19 listings), even though
#    they refer to the same physical neighborhood.
# 2. Pets has casing inconsistency: "yes" (8 listings) and "Yes" (11 listings) are counted
#    separately because of lowercase vs uppercase capitalization.
# 3. Bedrooms has mixed types: "Studio" is a text label mixed in with numbers ('1', '2',
#    '3', '4', '5'), which will break numeric conversion if not converted first.
# 4. Rent contains non-numeric characters ("$", ",", and "Call for price"), while Distance
#    mixes numbers with unit labels ("mi" and "miles").


# ==============================================================================
# Part 2: Clean It
# ==============================================================================

# --- Problem 5 ---
# Choice: Use .str.strip() on the Neighborhood column to strip leading and trailing whitespace.
# Why: Trailing spaces in entries like "Downtown " caused pandas to treat them as distinct
# from "Downtown". Stripping whitespace merges them into 5 distinct neighborhoods, bringing
# Downtown to exactly 29 listings.
apts["Neighborhood"] = apts["Neighborhood"].str.strip()

print("\n--- Problem 5 ---")
print("Cleaned Neighborhood value counts:")
print(apts["Neighborhood"].value_counts())


# --- Problem 6 ---
# Choice: Replace "Studio" with 0 using .replace("Studio", 0), then convert the column
# to numeric using pd.to_numeric().
# Why: A studio apartment does not have a separate enclosed bedroom (the sleeping and living
# spaces are combined). Treating a studio as 0 bedrooms accurately represents the count of
# separate bedrooms, preserves numeric scaling, and enables mathematical comparisons and grouping.
apts["Bedrooms"] = apts["Bedrooms"].replace("Studio", 0)
apts["Bedrooms"] = pd.to_numeric(apts["Bedrooms"])

print("\n--- Problem 6 ---")
print("Cleaned Bedrooms value counts:")
print(apts["Bedrooms"].value_counts())


# --- Problem 7 ---
# Choice: Strip "$" and "," using .str.replace(), then convert with pd.to_numeric(..., errors="coerce").
# Listings without a price ("Call for price") become NaN. Create a new DataFrame 'priced'
# that keeps only listings with known rent using apts.dropna(subset=["Rent"]).
# Why: Currency symbols and commas prevent numeric casting. For the 4 listings stating
# "Call for price", we cannot invent or estimate the rent, so coercing them to NaN is appropriate.
# Preserving NaNs in apts keeps the full record intact for non-rent queries, while 'priced'
# allows accurate financial metrics without distortion.
apts["Rent"] = apts["Rent"].str.replace("$", "", regex=False).str.replace(",", "", regex=False)
apts["Rent"] = pd.to_numeric(apts["Rent"], errors="coerce")
priced = apts.dropna(subset=["Rent"])

print("\n--- Problem 7 ---")
print("priced DataFrame shape:", priced.shape)
print("Number of listings without a price (NaN in Rent):", apts["Rent"].isna().sum())
print(f"Average rent of priced listings: ${priced['Rent'].mean():.2f}")


# --- Problem 8 ---
# Choice: Remove "miles" and "mi" using .str.replace(), strip whitespace, and convert
# to float using pd.to_numeric(..., errors="coerce").
# Why: Distance entries in the raw data use two different unit formats: "mi" (e.g., "0.4 mi")
# and "miles" (e.g., "0.9 miles"). Stripping both suffixes and whitespace isolates the numbers
# so they can be parsed cleanly as floats without losing any of the 114 valid measurements.
apts["Distance"] = apts["Distance"].str.replace("miles", "", regex=False).str.replace("mi", "", regex=False).str.strip()
apts["Distance"] = pd.to_numeric(apts["Distance"], errors="coerce")

print("\n--- Problem 8 ---")
print("Missing Distance count after cleaning:", apts["Distance"].isna().sum())


# --- Problem 9 ---
# Choice: Standardize capitalization with .str.capitalize() and replace blank/NaN entries
# with "Unknown" using .fillna("Unknown").
# Why: Capitalizing strings turns "yes" into "Yes", merging the 8 lowercase entries with the 11
# uppercase entries to total 19 "Yes" listings. Replacing missing entries with "Unknown" provides
# an explicit label rather than leaving empty/unspecified values as null.
apts["Pets"] = apts["Pets"].str.capitalize().fillna("Unknown")

print("\n--- Problem 9 ---")
print("Cleaned Pets value counts:")
print(apts["Pets"].value_counts())
print("Total listings where Pets is 'Yes':", (apts["Pets"] == "Yes").sum())


# --- Problem 10 ---
# Also convert SqFt to numeric (coercing "N/A" to NaN) for upcoming calculations
apts["SqFt"] = pd.to_numeric(apts["SqFt"], errors="coerce")

print("\n--- Problem 10 ---")
print("apts.info() after cleaning:")
apts.info()

print("\nFirst five rows of selected columns (Listing, Bedrooms, Rent, Distance, Pets):")
print(apts[["Listing", "Bedrooms", "Rent", "Distance", "Pets"]].head())


# ==============================================================================
# Part 3: Ask Questions
# ==============================================================================

# --- Problem 11 ---
# How many listings are within 1 mile of campus?
# Written answer: 50 listings are within 1.0 mile of campus (inclusive).
close_to_campus = apts[apts["Distance"] <= 1.0]

print("\n--- Problem 11 ---")
print(f"Number of listings within 1 mile of campus: {len(close_to_campus)}")


# --- Problem 12 ---
# Print the five most expensive listings: title, neighborhood, and rent
priciest_5 = apts.sort_values(by="Rent", ascending=False)[["Listing", "Neighborhood", "Rent"]].head(5)

print("\n--- Problem 12 ---")
print("Five most expensive listings:")
print(priciest_5)


# --- Problem 13 ---
# Find listings where Pets is Yes, features include Parking, and rent is under $1,300
# Written answer: There are 2 listings meeting all three criteria.
dog_friendly = apts[
    (apts["Pets"] == "Yes")
    & (apts["Features"].str.contains("Parking", na=False))
    & (apts["Rent"] < 1300)
]

print("\n--- Problem 13 ---")
print(f"Number of pet-friendly listings with parking under $1,300: {len(dog_friendly)}")
print(dog_friendly[["Listing", "Neighborhood", "Rent", "Pets", "Features"]])


# --- Problem 14 ---
# Add 'walkable' (True if Distance <= 1.0) and 'per_sqft' (Rent / SqFt)
apts["walkable"] = apts["Distance"] <= 1.0
apts["per_sqft"] = apts["Rent"] / apts["SqFt"]

print("\n--- Problem 14 ---")
print("Sample of dataset with walkable and per_sqft columns:")
print(apts[["Listing", "Distance", "walkable", "Rent", "SqFt", "per_sqft"]].head())
print("\nCount of walkable listings:")
print(apts["walkable"].value_counts())


# --- Problem 15 ---
# Group by Neighborhood and show count, mean, and max rent, sorted from most to least expensive
neighborhood_summary = apts.groupby("Neighborhood")["Rent"].agg(["count", "mean", "max"]).sort_values(by="mean", ascending=False)

print("\n--- Problem 15 ---")
print("Neighborhood rent summary (all neighborhoods):")
print(neighborhood_summary)

# Filter for neighborhoods with at least 5 listings
filtered_neighborhoods = neighborhood_summary[neighborhood_summary["count"] >= 5]

print("\nNeighborhood rent summary (at least 5 listings):")
print(filtered_neighborhoods)

# Save the filtered table to neighborhood_summary.csv
filtered_neighborhoods.to_csv("neighborhood_summary.csv")
print("\nSaved filtered table to neighborhood_summary.csv")

# ==============================================================================
# EXPLANATION FOR WHY THE TOP NEIGHBORHOOD CHANGED:
# Initially, Riverside comes out on top with the highest average rent ($2,508.33).
# However, when we filter for neighborhoods with at least 5 listings, Near Campus
# takes the top spot with an average rent of $1,565.83.
#
# The answer changed because Riverside has only 3 total listings in the dataset.
# All 3 happen to be large, expensive apartments (a 2BR for $1,850, a 3BR for $2,525,
# and a 4BR for $3,150). With such a tiny sample size (n=3), a couple of luxury
# listings heavily skew the mean upward. Requiring at least 5 listings ensures we
# compare statistically meaningful rental markets, which filters out Riverside
# and reveals Near Campus as the highest-priced neighborhood with substantial listings.
# ==============================================================================


# --- Problem 16 ---
# Group by Bedrooms and show count and mean rent
bedroom_summary = apts.groupby("Bedrooms")["Rent"].agg(["count", "mean"])

print("\n--- Problem 16 ---")
print("Rent summary grouped by number of bedrooms:")
print(bedroom_summary)

# ==============================================================================
# WHAT LOOKS WRONG IN THE BEDROOMS SUMMARY TABLE:
# As the bedroom count goes from 0 (Studio) to 3, the mean rent increases steadily
# and logically:
# - Studio (0): $950.00
# - 1 Bedroom:  $1,083.65
# - 2 Bedrooms: $1,435.61
# - 3 Bedrooms: $1,935.53
#
# But then for 4 bedrooms, the mean rent unexpectedly DROPS to $1,770.83!
# Even worse, for 5 bedrooms, the mean rent plummets to $725.00—which is lower
# than the average rent of a studio! In a normal rental market, larger apartments
# with 4 or 5 bedrooms should command higher total rents than smaller units.
# ==============================================================================


# ==============================================================================
# Part 4: Look at Your Rows
# ==============================================================================

# --- Problem 17 ---
# Print the title, bedrooms, and rent of the ten cheapest listings
cheapest_10 = apts.sort_values(by="Rent")[["Listing", "Bedrooms", "Rent"]].head(10)

print("\n--- Problem 17 ---")
print("Ten cheapest rental listings:")
print(cheapest_10)

# ==============================================================================
# EXPLANATION OF THE TEN CHEAPEST LISTINGS AND THE BEDROOMS MISCONCEPTION:
# What they have in common:
# All ten cheapest listings have titles starting with "Room in", "Room for rent",
# or "Roommate" (e.g., "Roommate wanted for 4BR apartment", "Room for rent in 4BR house",
# "Room in shared 4BR, furnished", "Room in shared 5BR, furnished").
#
# Why this explains Problem 16 and why the Bedrooms column is misleading:
# These listings are not offering an entire 4-bedroom or 5-bedroom home for rent.
# Instead, they are advertising an individual room or roommate share within a larger
# house. The rent listed ($550 to $775) is only for one single bedroom, but the
# "Bedrooms" column was populated with the total number of bedrooms in the entire
# dwelling (4 or 5). When calculating the mean rent by bedroom count in Problem 16,
# these single-room prices got averaged in with full-unit prices, drastically and
# artificially dragging down the average rent for 4BR and 5BR categories.
# ==============================================================================


# --- Problem 18 ---
# Find individual room/roommate listings using .str.contains("Room", na=False).
# Note: "Room" matches "Room in...", "Room for rent...", and "Roommate...", but does NOT
# match "4BR with two living rooms" because "rooms" is lowercase.
room_mask = apts["Listing"].str.contains("Room", na=False)

# Keep only whole-unit listings using the inversion operator ~
whole_units = apts[~room_mask]

# Redo the summary table grouped by bedrooms
bedroom_summary_fixed = whole_units.groupby("Bedrooms")["Rent"].agg(["count", "mean"])

print("\n--- Problem 18 ---")
print("Corrected rent summary by bedrooms (excluding single-room listings):")
print(bedroom_summary_fixed)

rent_before_4br = bedroom_summary.loc[4, "mean"]
rent_after_4br = bedroom_summary_fixed.loc[4, "mean"]
rent_diff_4br = rent_after_4br - rent_before_4br

print(f"\nAverage 4-bedroom rent before removing room shares: ${rent_before_4br:.2f}")
print(f"Average 4-bedroom rent after removing room shares:  ${rent_after_4br:.2f}")
print(f"Change in average 4-bedroom rent:                  +${rent_diff_4br:.2f}")

# ==============================================================================
# HOW MUCH THE AVERAGE 4-BEDROOM RENT CHANGED:
# After removing the shared room listings, the average rent for a 4-bedroom
# property increased by $568.75 (from $1,770.83 up to $2,339.58).
#
# With individual room shares removed, the rents now scale logically and monotonically
# with the size of the whole apartment:
# - Studio (0): $950.00
# - 1 Bedroom:  $1,083.65
# - 2 Bedrooms: $1,435.61
# - 3 Bedrooms: $2,008.33
# - 4 Bedrooms: $2,339.58
# (All four 5-bedroom listings were individual rooms, so 5BR no longer appears).
# ==============================================================================
