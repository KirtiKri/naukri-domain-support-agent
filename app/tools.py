from dataset import JOB_APPLICATIONS

_APP_INDEX = {row["record_id"].upper(): row for row in JOB_APPLICATIONS}
ESCALATION_THRESHOLD = 0.65


def compute_escalation_score(days_since_created: int, flagged_priority_review: bool) -> float:
    recency_component = 0.55 * (max(0, min(30, days_since_created)) / 30.0)
    priority_component = 0.45 if flagged_priority_review else 0.0
    return round(min(1.0, recency_component + priority_component), 4)


def check_job_application_status(record_id: str) -> dict:
    """Look up a Naukri.com job application by record_id and return status, expected salary, and escalation score."""
    cleaned_id = record_id.strip().upper()
    record = _APP_INDEX.get(cleaned_id)
    if not record:
        return {
            "found": False,
            "record_id": cleaned_id,
            "status": "NOT_FOUND",
            "expected_salary_inr": 0,
            "escalation_score": 0.0,
            "recommend_escalation": False,
        }

    score = compute_escalation_score(
        days_since_created=record["days_since_created"],
        flagged_priority_review=record["flagged_priority_review"],
    )
    return {
        "found": True,
        "record_id": record["record_id"],
        "category": record["category"],
        "status": record["status"],
        "expected_salary_inr": record["expected_salary_inr"],
        "days_since_created": record["days_since_created"],
        "flagged_priority_review": record["flagged_priority_review"],
        "escalation_score": score,
        "recommend_escalation": score >= ESCALATION_THRESHOLD,
    }