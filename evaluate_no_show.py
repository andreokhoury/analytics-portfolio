"""Evaluate an interpretable historical-rate model on a future holdout.

The prediction is made after reminder status is known, before the visit.
Only completed and no-show bookings enter the evaluation.
"""
from collections import defaultdict
import csv
from pathlib import Path
import sqlite3


ROOT = Path(__file__).resolve().parent / "output" / "03_clinic_appointment_access"
HOLDOUT_START = "2025-10-01"
SMOOTHING = 60


def segment(row):
    return row["lead_time_band"], row["time_block"], row["reminder_sent"]


def auc(labels, scores):
    # Mann–Whitney rank statistic with average ranks for ties.
    ordered = sorted(zip(scores, labels))
    positives = sum(labels)
    negatives = len(labels) - positives
    rank_sum = 0
    first = 0
    while first < len(ordered):
        last = first + 1
        while last < len(ordered) and ordered[last][0] == ordered[first][0]:
            last += 1
        rank_sum += ((first + 1 + last) / 2) * sum(label for _, label in ordered[first:last])
        first = last
    return (rank_sum - positives * (positives + 1) / 2) / (positives * negatives)


def main():
    with sqlite3.connect(ROOT.parent / "career_portfolio.sqlite") as db:
        db.row_factory = sqlite3.Row
        bookings = db.execute(
            """SELECT booking_id, appointment_date, clinic, lead_time_band, time_block,
                      reminder_sent, no_show
               FROM clinic_booking_metrics WHERE evaluated_for_no_show = 1
               ORDER BY appointment_date, booking_id"""
        ).fetchall()
    train = [row for row in bookings if row["appointment_date"] < HOLDOUT_START]
    test = [row for row in bookings if row["appointment_date"] >= HOLDOUT_START]
    base_rate = sum(row["no_show"] for row in train) / len(train)
    counts = defaultdict(int)
    no_shows = defaultdict(int)
    for row in train:
        k = segment(row)
        counts[k] += 1
        no_shows[k] += row["no_show"]
    labels = [row["no_show"] for row in test]
    scores = [
        (no_shows[segment(row)] + SMOOTHING * base_rate) / (counts[segment(row)] + SMOOTHING)
        for row in test
    ]
    model_brier = sum((actual - score) ** 2 for actual, score in zip(labels, scores)) / len(test)
    baseline_brier = sum((actual - base_rate) ** 2 for actual in labels) / len(test)
    assert len(test) > 0 and all(0 < score < 1 for score in scores)
    with (ROOT / "no_show_holdout.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([*test[0].keys(), "predicted_no_show_probability", "baseline_probability"])
        for row, score in zip(test, scores):
            writer.writerow([*row, score, base_rate])
    print(f"Training bookings {len(train):,} | Holdout bookings {len(test):,} | Holdout no-shows {sum(labels):,}")
    print(f"Training base rate {base_rate:.2%} | Holdout AUROC {auc(labels, scores):.3f}")
    print(f"Holdout Brier score | Global baseline {baseline_brier:.4f} | Historical-rate model {model_brier:.4f}")


if __name__ == "__main__":
    main()
