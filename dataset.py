import random
from collections import Counter

SEED = 42

CATEGORIES = [
    "Software Engineer",
    "Data Analyst",
    "Product Manager",
    "HR Executive",
    "Sales Associate",
]
CATEGORY_WEIGHTS = [0.30, 0.22, 0.18, 0.15, 0.15]

STATUSES = [
    "Applied",
    "Screening",
    "Interview Scheduled",
    "Offered",
    "Rejected",
]
STATUS_WEIGHTS = [0.28, 0.24, 0.22, 0.12, 0.14]

# Realistic annual CTC in INR across Indian tech/corporate hiring tiers
SALARY_RANGES_INR = {
    "Software Engineer": (800000, 2800000),
    "Data Analyst": (600000, 1800000),
    "Product Manager": (1400000, 3200000),
    "HR Executive": (450000, 1100000),
    "Sales Associate": (400000, 1200000),
}

PRIORITY_PROBABILITY = 0.20


def generate_job_applications(num_records: int = 50, seed: int = SEED) -> list[dict]:
    rng = random.Random(seed)
    records = []
    for idx in range(1, num_records + 1):
        category = rng.choices(CATEGORIES, weights=CATEGORY_WEIGHTS, k=1)[0]
        status = rng.choices(STATUSES, weights=STATUS_WEIGHTS, k=1)[0]
        low, high = SALARY_RANGES_INR[category]
        expected_salary_inr = round(rng.randint(low, high) / 10000) * 10000
        days_since_created = rng.randint(0, 30)
        flagged_priority_review = rng.random() < PRIORITY_PROBABILITY

        records.append(
            {
                "record_id": f"NKR-{1000 + idx}",
                "category": category,
                "status": status,
                "expected_salary_inr": expected_salary_inr,
                "days_since_created": days_since_created,
                "flagged_priority_review": flagged_priority_review,
            }
        )
    return records


JOB_APPLICATIONS: list[dict] = generate_job_applications(num_records=50, seed=SEED)


def validate_and_report(records: list[dict] = JOB_APPLICATIONS) -> dict:
    total = len(records)
    assert total >= 40, f"Expected >= 40 records, got {total}"

    cat_counts = Counter(r["category"] for r in records)
    status_counts = Counter(r["status"] for r in records)
    flagged_count = sum(1 for r in records if r["flagged_priority_review"])
    flagged_pct = (flagged_count / total) * 100.0

    for c in CATEGORIES:
        assert cat_counts[c] >= 3, f"Category {c} has < 3 records"
    for s in STATUSES:
        assert status_counts[s] >= 1, f"Status {s} has < 1 record"
    assert 10.0 <= flagged_pct <= 30.0, f"Flagged % {flagged_pct:.2f} out of [10, 30]"

    sorted_days = sorted(r["days_since_created"] for r in records)
    p80_days = sorted_days[int(0.80 * (total - 1))]

    print(f"Total records: {total} (seed={SEED})")
    print("Category distribution:", dict(cat_counts))
    print("Status distribution:", dict(status_counts))
    print(f"Flagged priority review: {flagged_count}/{total} ({flagged_pct:.2f}%)")
    print(f"80th percentile days_since_created: {p80_days}")
    return {
        "total": total,
        "categories": dict(cat_counts),
        "statuses": dict(status_counts),
        "flagged_pct": round(flagged_pct, 2),
        "p80_days": p80_days,
    }


if __name__ == "__main__":
    validate_and_report()