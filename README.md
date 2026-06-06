# TMJ Tutoring Assessment

## Overview

This script identifies tutors who have been inactive for 21 days or more based on tutoring session records.

The tutor roster is treated as the source of truth, and all reported tutors are identifiable by their tutor ID.

## Files

* `csv/tutors.csv` – tutor roster
* `csv/sessions.csv` – tutoring session records
* `quiet_tutors.py` – main script

## Run

```bash
python quiet_tutors.py
```

## Output

The script generates:

* `quiet_tutors.csv`
* `manual_review.csv`

## Assumptions

* Reference date: 29 May 2026
* A tutor is considered quiet after 21+ days without a session
* Uncertain name matches are flagged for manual review
