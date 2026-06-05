import pandas as pd
from difflib import get_close_matches

# =====================================================
# Configuration
# =====================================================

TODAY = pd.Timestamp("2026-05-29")
QUIET_THRESHOLD_DAYS = 21
FUZZY_MATCH_THRESHOLD = 0.85

# =====================================================
# Load Data
# =====================================================

tutors = pd.read_csv("csv/tutors.csv")
sessions = pd.read_csv("csv/sessions.csv")

sessions["date"] = pd.to_datetime(sessions["date"])

# =====================================================
# Build Tutor Name Lookup
# =====================================================

tutor_names = tutors["name"].tolist()

matched_records = []
manual_review = []

# =====================================================
# Match Session Tutors to Roster Tutors
# =====================================================

for _, session in sessions.iterrows():

    session_tutor = str(session["tutor_name"]).strip()

    # Exact match
    exact_match = tutors[
        tutors["name"].str.lower() == session_tutor.lower()
    ]

    if not exact_match.empty:
        tutor_name = exact_match.iloc[0]["name"]

        matched_records.append({
            "date": session["date"],
            "matched_name": tutor_name
        })
        continue

    # Fuzzy match
    fuzzy_match = get_close_matches(
        session_tutor,
        tutor_names,
        n=1,
        cutoff=FUZZY_MATCH_THRESHOLD
    )

    if fuzzy_match:
        matched_records.append({
            "date": session["date"],
            "matched_name": fuzzy_match[0]
        })
    else:
        manual_review.append({
            "session_name": session_tutor,
            "issue": "Unable to confidently match to tutor roster"
        })

# =====================================================
# Create DataFrames
# =====================================================

matched_df = pd.DataFrame(matched_records)
review_df = pd.DataFrame(manual_review)

# =====================================================
# Find Most Recent Session Per Tutor
# =====================================================

latest_sessions = (
    matched_df.groupby("matched_name")["date"]
    .max()
    .reset_index()
)

# =====================================================
# Join Back to Tutor Roster
# =====================================================

report = tutors.merge(
    latest_sessions,
    left_on="name",
    right_on="matched_name",
    how="left"
)

# =====================================================
# Calculate Inactivity
# =====================================================

report["days_inactive"] = (
    TODAY - report["date"]
).dt.days

# =====================================================
# Find Quiet Tutors
# =====================================================

quiet_tutors = report[
    report["days_inactive"] >= QUIET_THRESHOLD_DAYS
].copy()

# =====================================================
# Format Output
# =====================================================

quiet_tutors = quiet_tutors[
    [
        "tutor_id",
        "name",
        "phone",
        "email",
        "subject",
        "date",
        "days_inactive"
    ]
]

quiet_tutors.rename(
    columns={
        "name": "tutor_name",
        "date": "last_session_date"
    },
    inplace=True
)

quiet_tutors.sort_values(
    by="days_inactive",
    ascending=False,
    inplace=True
)

# =====================================================
# Export Reports
# =====================================================

quiet_tutors.to_csv(
    "quiet_tutors.csv",
    index=False
)

review_df.to_csv(
    "manual_review.csv",
    index=False
)

# =====================================================
# Display Results
# =====================================================

print("\n" + "=" * 60)
print("QUIET TUTOR REPORT")
print("=" * 60)

print(f"Quiet tutors found: {len(quiet_tutors)}")
print(f"Manual review records: {len(review_df)}")

if not quiet_tutors.empty:
    print("\nQuiet Tutors:")
    print(
        quiet_tutors[
            [
                "tutor_id",
                "tutor_name",
                "days_inactive"
            ]
        ].to_string(index=False)
    )

print("\nFiles generated:")
print(" - quiet_tutors.csv")
print(" - manual_review.csv")
print("=" * 60)