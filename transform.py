import csv
import json
import os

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
    """Check whether all available checks passed at the PR head commit."""

    from extract import get_pull_request_checks, get_pull_request_status

    # Use the PR head commit SHA
    commit_sha = (pull_request.get("head") or {}).get("sha")

    if not commit_sha:
        return False

    # Get all check runs and combined commit status
    checks = get_pull_request_checks(commit_sha)
    status = get_pull_request_status(commit_sha)

    if not isinstance(checks, list) or not isinstance(status, dict):
        return False

    # Get all commit statuses
    statuses = status.get("statuses", [])

    # There must be at least one available check or status
    if not checks and not statuses:
        return False

    # Every check run must be completed successfully
    # GitHub treats skipped checks as successful
    for check in checks:
        if check.get("status") != "completed":
            return False

        if check.get("conclusion") not in ("success", "skipped", "neutral"):
            return False

    # Check combined commit status when commit statuses exist
    if statuses and status.get("state") != "success":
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
