"""Extract merged pull requests and related GitHub API data."""

import json
import os
import fnmatch

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from utils import get_headers

OWNER = "home-assistant"
REPO = "core"
BASE_URL = f"https://api.github.com/repos/{OWNER}/{REPO}"
PULLS_URL = f"{BASE_URL}/pulls"
RAW_OUTPUT = "data/raw/merged_pull_requests.json"


session = requests.Session()
session.headers.update(get_headers())
retry_strategy = Retry(
    total=5,
    connect=5,
    read=5,
    status=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True,
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)
session.mount("http://", adapter)


def _paginate(url, params=None):
    """Yield JSON items from all GitHub API pages."""
    page = 1
    params = dict(params or {})
    while True:
        page_params = {**params, "per_page": 100, "page": page}
        response = session.get(url, params=page_params, timeout=30)
        response.raise_for_status()
        items = response.json()
        if not isinstance(items, list) or not items:
            break
        yield from items
        if len(items) < 100:
            break
        page += 1


def extract_merged_prs(max_prs=None):
    """Fetch every closed, merged pull request from oldest or newest API pages."""
    merged = []
    for pr in _paginate(PULLS_URL, {"state": "closed", "sort": "updated", "direction": "desc"}):
        if pr.get("merged_at") is not None:
            merged.append(pr)
            if max_prs is not None and len(merged) >= max_prs:
                break
    return merged


def get_pull_request_reviews(pull_number):
    """Fetch all reviews for a pull request."""
    return list(_paginate(f"{PULLS_URL}/{pull_number}/reviews"))


def get_pull_request_checks(commit_sha):
    """Fetch all check runs for a commit."""
    all_checks = []
    page = 1
    while True:
        response = session.get(
            f"{BASE_URL}/commits/{commit_sha}/check-runs",
            params={"per_page": 100, "page": page},
            timeout=30,
        )
        response.raise_for_status()
        checks = response.json().get("check_runs", [])
        if not checks:
            break
        all_checks.extend(checks)
        if len(checks) < 100:
            break
        page += 1
    return all_checks


def get_pull_request_status(commit_sha):
    """Fetch the combined commit status for a commit."""
    response = session.get(f"{BASE_URL}/commits/{commit_sha}/status", timeout=30)
    response.raise_for_status()
    return response.json()



def get_required_status_checks(branch):
    """Fetch required status checks from repository rulesets for a branch."""

    rulesets = list(_paginate(f"{BASE_URL}/rulesets"))
    required_contexts = []

    branch_ref = f"refs/heads/{branch}"

    for ruleset in rulesets:
        # Only consider active branch rulesets
        if ruleset.get("target") != "branch":
            continue

        if ruleset.get("enforcement") != "active":
            continue

        # Get the full ruleset details
        response = session.get(
            f"{BASE_URL}/rulesets/{ruleset['id']}",
            timeout=30,
        )
        response.raise_for_status()
        details = response.json()

        # Check whether this ruleset applies to the branch
        conditions = details.get("conditions", {})
        ref_conditions = conditions.get("ref_name", {})

        included_branches = ref_conditions.get("include", [])
        excluded_branches = ref_conditions.get("exclude", [])

        matches_branch = any(
            fnmatch.fnmatchcase(branch_ref, pattern)
            for pattern in included_branches
        )

        excluded = any(
            fnmatch.fnmatchcase(branch_ref, pattern)
            for pattern in excluded_branches
        )

        if not matches_branch or excluded:
            continue

        # Extract required status check names
        for rule in details.get("rules", []):
            if rule.get("type") == "required_status_checks":
                parameters = rule.get("parameters", {})

                for check in parameters.get("required_status_checks", []):
                    context = check.get("context")

                    if context:
                        required_contexts.append(context)

    # Remove duplicate check names
    return list(dict.fromkeys(required_contexts))

def save_raw_pull_requests(pull_requests, output_file=RAW_OUTPUT):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(pull_requests, file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    pull_requests = extract_merged_prs()
    save_raw_pull_requests(pull_requests)
    print(f"Total merged pull requests extracted: {len(pull_requests)}")
    print(f"Pull requests saved successfully to {RAW_OUTPUT}")