import csv
import json
import os
from datetime import datetime

import requests

INPUT_FILE = "data/raw/merged_pull_requests.json"
OUTPUT_FILE = "data/processed/processed_pull_requests.json"
CSV_OUTPUT = "data/processed/pull_request_report.csv"
CHECKPOINT_FILE = "data/processed/checkpoint.json"


def load_pull_requests(input_file=INPUT_FILE):
    """Load raw pull request data from JSON."""
    with open(input_file, "r", encoding="utf-8") as file:
        return json.load(file)


def load_checkpoint():
    """Load previously processed pull requests."""
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


def save_checkpoint(data):
    """Save processed pull requests as a checkpoint."""
    os.makedirs(os.path.dirname(CHECKPOINT_FILE), exist_ok=True)
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def check_review_passed(pull_number, reviews=None):
    """Check whether the latest review from any reviewer approves."""
    if reviews is None:
        from extract import get_pull_request_reviews
        reviews = get_pull_request_reviews(pull_number)

    latest_by_reviewer = {}
    for review in reviews:
        user = review.get("user") or {}
        login = user.get("login")
        if not login:
            continue
        submitted_at = review.get("submitted_at") or ""
        previous = latest_by_reviewer.get(login)
        if previous is None or submitted_at >= (previous.get("submitted_at") or ""):
            latest_by_reviewer[login] = review

    return any(review.get("state") == "APPROVED" for review in latest_by_reviewer.values())

def check_checks_passed(pull_request):
    """Check whether all required checks passed before the PR was merged."""
    from extract import (
        get_pull_request_checks,
        get_pull_request_status,
        get_required_status_checks,
    )

    commit_sha = (pull_request.get("head") or {}).get("sha")
    base = (pull_request.get("base") or {}).get("ref")
    merge_date = pull_request.get("merged_at")

    if not commit_sha or not base or not merge_date:
        return "UNKNOWN"

    try:
        merge_time = datetime.fromisoformat(merge_date.replace("Z", "+00:00"))

        required_names = get_required_status_checks(base)

        checks = get_pull_request_checks(commit_sha)
        status = get_pull_request_status(commit_sha)

    except (requests.RequestException, ValueError) as exc:
        print(f"WARNING: Could not verify required checks: {exc}")
        return "UNKNOWN"

    if required_names is None:
        return "UNKNOWN"

    # No required status checks are configured for this branch.
    if not required_names:
        return True

    if not isinstance(checks, list) or not isinstance(status, dict):
        return "UNKNOWN"

    # Store the latest result for each required check.
    latest_results = {}

    # Process GitHub Actions check runs.
    for check in checks:
        name = check.get("name")
        completed_at = check.get("completed_at")

        if name not in required_names or not completed_at:
            continue

        if check.get("status") != "completed":
            continue

        try:
            completed_time = datetime.fromisoformat(
                completed_at.replace("Z", "+00:00")
            )
        except ValueError:
            continue

        # Ignore checks completed after the merge.
        if completed_time > merge_time:
            continue

        latest_results[name] = (
            completed_time,
            check.get("conclusion") in ("success", "skipped", "neutral"),
        ) if (
            name not in latest_results
            or completed_time > latest_results[name][0]
        ) else latest_results[name]

    # Process traditional GitHub commit statuses.
    for item in status.get("statuses", []):
        context = item.get("context")
        updated_at = item.get("updated_at") or item.get("created_at")

        if context not in required_names or not updated_at:
            continue

        try:
            status_time = datetime.fromisoformat(
                updated_at.replace("Z", "+00:00")
            )
        except ValueError:
            continue

        # Ignore statuses updated after the merge.
        if status_time > merge_time:
            continue

        passed = item.get("state") == "success"

        if (
            context not in latest_results
            or status_time > latest_results[context][0]
        ):
            latest_results[context] = (status_time, passed)

    # Every required check must have passed before the merge.
    for name in required_names:
        if name not in latest_results:
            return False

        if not latest_results[name][1]:
            return False

    return True

def transform_pull_requests(pull_requests):
    """Transform merged pull requests into the report shape."""
    transformed_data = load_checkpoint()
    processed_numbers = {pr["number"] for pr in transformed_data}

    for pr in pull_requests:
        if pr["number"] in processed_numbers:
            continue

        print(f"Processing PR {pr['number']}...")
        transformed_data.append({
            "number": pr["number"],
            "title": pr["title"],
            "author": (pr.get("user") or {}).get("login"),
            "merge_date": pr.get("merged_at"),
            "CR_Passed": check_review_passed(pr["number"]),
            "CHECKS_PASSED": check_checks_passed(pr),
        })
        processed_numbers.add(pr["number"])

        if len(transformed_data) % 100 == 0:
            save_checkpoint(transformed_data)

    save_checkpoint(transformed_data)
    return transformed_data


def save_processed_data(data, output_file=OUTPUT_FILE):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    print(f"Processed data saved successfully to {output_file}")


def save_csv_report(data, output_file=CSV_OUTPUT):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    fieldnames = ["number", "title", "author", "merge_date", "CR_Passed", "CHECKS_PASSED"]
    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"CSV report saved successfully to {output_file}")


if __name__ == "__main__":
    pull_requests = load_pull_requests()
    transformed_data = transform_pull_requests(pull_requests)
    save_processed_data(transformed_data)
    save_csv_report(transformed_data)
