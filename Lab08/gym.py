"""
Author: Robert Thomas Kohn
Date: November 30, 2026
Description: Loads and cleans gym check-in data and makes charts to see when the gym is busy and when it is not.
Code of honesty: I have not copied from any source without proper citation.
"""

import pandas as pd
import matplotlib.pyplot as plt


# ==============================================================================
# Part 1: Load and Clean
# ==============================================================================

# --- Problem 1 ---
# Load gym_checkins.csv and inspect shape, first rows, and column info
gym = pd.read_csv("gym_checkins.csv")

print("--- Problem 1 ---")
print("Shape:", gym.shape)
print("\nFirst 5 rows:")
print(gym.head())
print("\nColumn info:")
gym.info()

# Columns that should be numbers but are not:
# 1. Checkins: Currently object (string). It should be numeric (int/float) because it
#    represents a count of students. It is stored as object because some rows contain
#    the text "scanner down" instead of a number.
# 2. HighTemp: Currently object (string). It should be numeric (int/float) because it
#    represents a temperature reading. It is stored as object because every value has
#    an "F" suffix (e.g., "83F").


# --- Problem 2 ---
# Clean Checkins and HighTemp so they are numeric columns

# Choice: Use pd.to_numeric(..., errors="coerce") on Checkins.
# Why: The 4 rows with "scanner down" cannot be turned into numbers, so
# turning them into NaN makes sense since no count was recorded.
gym["Checkins"] = pd.to_numeric(gym["Checkins"], errors="coerce")

# Choice: Strip the "F" suffix with .str.replace() then convert with pd.to_numeric().
# Why: Every temperature value ends with "F" (e.g., "83F"). Removing that suffix
# leaves just the number so pandas can parse it as an integer.
gym["HighTemp"] = gym["HighTemp"].str.replace("F", "", regex=False)
gym["HighTemp"] = pd.to_numeric(gym["HighTemp"])

print("\n--- Problem 2 ---")
print(f"Days with no check-in count (NaN): {gym['Checkins'].isna().sum()}")
print(f"Average daily check-ins: {gym['Checkins'].mean():.1f}")
print(f"Average high temperature: {gym['HighTemp'].mean():.1f}")

# Check yourself: 4 days have no check-in count, the average is about 448.1 check-ins
# a day, and the average high temperature is about 63.4.


# ==============================================================================
# Part 2: Line Charts
# ==============================================================================

# --- Problem 3 ---
# Line chart: Day vs Checkins for the whole semester
plt.figure(figsize=(10, 4))
plt.plot(gym["Day"], gym["Checkins"])
plt.title("Gym Check-Ins by Day of the Semester")
plt.xlabel("Day of Semester")
plt.ylabel("Check-Ins")
plt.tight_layout()
plt.savefig("checkins_by_day.png")
plt.show()

# What pattern repeats every week?
# Check-ins go up during the weekdays (Mon and Tue tend to be highest) and
# then fall off on Saturday and Sunday every single week.

# Find the deepest drops and explain each one using the Event column:
# - Day 15 (Mon, Week 3): 0 check-ins. Event says "Closed: Labor Day".
#   The gym was closed so nobody checked in.
# - Days 50–51 (Mon–Tue, Week 8): Down to 244 and 224. Event says
#   "Fall break". Most students left campus.
# - Days 95–96 (Thu–Fri, Week 14): 0 check-ins. Event says
#   "Closed: Thanksgiving". Days around it (Wed 202, Sat 118, Sun 143)
#   are also low because of "Thanksgiving break".
# - Days 106–112 (Week 16): Everything stays low. Event says "Finals"
#   for every day that week. Students are studying instead.

# The line has a few small gaps. Why?
# Those are the 4 days where Checkins is NaN (scanner was down). Matplotlib
# skips NaN values so the line breaks at those spots.


# --- Problem 4 ---
# Weekly average check-ins
by_week = gym.groupby("Week")["Checkins"].agg(["count", "mean"])

plt.figure(figsize=(10, 4))
plt.plot(by_week.index, by_week["mean"], marker="o")
plt.title("Average Weekly Gym Check-Ins")
plt.xlabel("Week of Semester")
plt.ylabel("Average Check-Ins")
plt.tight_layout()
plt.savefig("weekly.png")
plt.show()

# What happens to gym use over the semester?
# It starts high in weeks 1 and 2 (above 550 average) and goes down from
# there. Week 7 (Midterms) and week 8 (Fall break) both dip. It comes
# back a bit in weeks 9–10 but stays below the early weeks. Week 14
# (Thanksgiving) drops hard, and weeks 15–16 (last classes and Finals)
# stay low.


# ==============================================================================
# Part 3: Bar Charts
# ==============================================================================

# --- Problem 5 ---
# Bar chart of average check-ins by weekday, sorted busiest to quietest
weekday_avg = gym.groupby("Weekday")["Checkins"].mean().sort_values(ascending=False)

plt.figure()
plt.bar(weekday_avg.index, weekday_avg.values)
plt.title("Average Gym Check-Ins by Day of the Week")
plt.xlabel("Day of the Week")
plt.ylabel("Average Check-Ins")
plt.tight_layout()
plt.savefig("weekday.png")
plt.show()

# Which day is the busiest, and which is the quietest?
# Busiest: Wednesday (barely ahead of Tuesday). Quietest: Saturday.
# Monday looks lower than it should because the Labor Day closure (0 check-ins)
# is included in its average. Same idea for Thursday and Friday, which each
# have a Thanksgiving closure dragging them down.

print("\n--- Problem 5 ---")
print("Average check-ins by weekday (busiest to quietest):")
print(weekday_avg)


# --- Problem 6 ---
# Bar chart of average check-ins by Weather type, with n= labels and y-axis from 0
weather_avg = gym.groupby("Weather")["Checkins"].mean()
weather_counts = gym.groupby("Weather")["Checkins"].count()

# Build x-axis labels with n= under each weather type
weather_labels = []
for weather_type in weather_avg.index:
    weather_labels.append(f"{weather_type}\nn={weather_counts[weather_type]}")

plt.figure()
plt.bar(weather_labels, weather_avg.values)
plt.ylim(bottom=0)
plt.title("Average Gym Check-Ins by Weather")
plt.xlabel("Weather")
plt.ylabel("Average Check-Ins")
plt.tight_layout()
plt.savefig("weather.png")
plt.show()

# Which weather looks emptiest?
# Snow looks emptiest with the lowest average check-ins.

# Print the rows for that weather to investigate:
print("\n--- Problem 6 ---")
print("Snow days:")
print(gym[gym["Weather"] == "Snow"])

# Why is the Snow bar misleading?
# There are only 2 Snow days in the whole dataset, and both of them are
# during Finals week (Days 111 and 112, Saturday and Sunday). The low
# check-ins are probably because it is the last weekend of the semester
# and everyone is studying for finals, not because of snow. With only
# n=2 you really can't draw a conclusion from that bar.


# ==============================================================================
# Part 4: Histogram
# ==============================================================================

# --- Problem 7 ---
# Histogram of Checkins
# Tried bins=10 (too coarse, hides the shape) and bins=30 (too noisy).
# bins=20 shows the shape best: a main cluster and a clear bar near 0.
plt.figure()
plt.hist(gym["Checkins"].dropna(), bins=20, edgecolor="black")
plt.title("Distribution of Daily Gym Check-Ins")
plt.xlabel("Check-Ins")
plt.ylabel("Number of Days")
plt.tight_layout()
plt.savefig("histogram.png")
plt.show()

# What is the bar at 0?
# That bar is the 3 days where the gym had 0 check-ins: Labor Day,
# Thanksgiving Thursday, and Thanksgiving Friday. The gym was closed
# on those days so nobody could check in. They are not actually slow
# days.


# ==============================================================================
# Part 5: Scatter Plot
# ==============================================================================

# --- Problem 8 ---
# Scatter plot: HighTemp vs Checkins
plt.figure()
plt.scatter(gym["HighTemp"], gym["Checkins"])
plt.title("High Temperature vs. Gym Check-Ins")
plt.xlabel("High Temperature (°F)")
plt.ylabel("Check-Ins")
plt.tight_layout()
plt.savefig("scatter.png")
plt.show()

# Does it look like warm weather brings more people to the gym?
# It looks that way at first. Warmer days tend to have more check-ins and
# colder days tend to have fewer.

# Look again at the weekly chart from Problem 4. What else changes between
# August and December?
# The semester is moving forward. Early weeks have high attendance and it
# goes down over time because of midterms, breaks, and finals. August
# happens to be warm and early in the semester, while December is cold and
# late in the semester. Temperature and attendance drop together, but for
# different reasons.

# Does this scatter plot prove that warm weather causes gym visits?
# No. Temperature and check-ins both go down over the semester, but
# attendance is probably dropping because of the academic calendar
# (breaks, exams, people losing motivation) rather than the weather
# getting colder. The scatter plot shows they move together but that
# does not mean one causes the other.


# ==============================================================================
# Part 6: Look at Your Rows
# ==============================================================================

# --- Problem 9 ---
# Print days with fewer than 150 check-ins
slow_days = gym[gym["Checkins"] < 150][["Date", "Weekday", "Checkins", "Event"]]

print("\n--- Problem 9 ---")
print("Days with fewer than 150 check-ins:")
print(slow_days)

# How many of them are real slow days?
# There are 5 days under 150 check-ins, and none of them are normal slow days:
# - Day 15 (Mon): 0 check-ins, "Closed: Labor Day" (gym was closed)
# - Day 95 (Thu): 0 check-ins, "Closed: Thanksgiving" (gym was closed)
# - Day 96 (Fri): 0 check-ins, "Closed: Thanksgiving" (gym was closed)
# - Day 97 (Sat): 118 check-ins, "Thanksgiving break" (most students away)
# - Day 98 (Sun): 143 check-ins, "Thanksgiving break" (most students away)
#
# Three were full closures and the other two were during Thanksgiving weekend,
# so 0 of the 5 are normal slow days.


# --- Problem 10 ---
# Remove days the gym was closed, then redo the weekday bar chart
# The gym was closed on days with 0 check-ins (Labor Day and Thanksgiving closures)
gym_open = gym[gym["Checkins"] > 0]

weekday_open_avg = gym_open.groupby("Weekday")["Checkins"].mean().sort_values(ascending=False)

plt.figure()
plt.bar(weekday_open_avg.index, weekday_open_avg.values)
plt.title("Average Gym Check-Ins by Day of the Week (Open Days Only)")
plt.xlabel("Day of the Week")
plt.ylabel("Average Check-Ins")
plt.tight_layout()
plt.savefig("weekday_open.png")
plt.show()

print("\n--- Problem 10 ---")
print("Average check-ins by weekday (open days only, busiest to quietest):")
print(weekday_open_avg)

# Which day is the busiest now?
# Monday is now the busiest day (573.7 average), and Saturday is still the
# quietest (288.0 average).

# Why did the answer change?
# In Problem 5, Monday's average was pulled down by the Labor Day closure
# (0 check-ins), and Thursday and Friday were pulled down by the two
# Thanksgiving closures (0 check-ins each). Since there are only 16 Mondays in
# the semester, one zero drops Monday's average by quite a bit (537.8 vs 573.7
# when open). Once those closed days are removed, Monday moves to the top.


# --- Problem 11 ---
# ==============================================================================
# ADVICE: WHEN TO GO TO AVOID CROWDS
#
# If you hate crowds, go on Saturday. In the open-days bar chart
# (weekday_open.png, Problem 10), Saturday has the lowest average check-ins of
# any day at 288.0, and Sunday is second lowest at 337.0.
#
# If you have to go on a weekday, Friday is the quietest weekday at 419.5
# check-ins on average. The weekly line chart (weekly.png, Problem 4) also shows
# that gym use drops as the semester goes on, so going later in the semester
# (especially after midterms or near finals) means smaller crowds than the
# first few weeks.
# ==============================================================================
