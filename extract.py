"""Extract merged pull requests and related GitHub API data."""

import json
import os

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
    """Fetch required status checks for a branch."""
    response = session.get(
        f"{BASE_URL}/branches/{branch}/protection/required_status_checks",
        timeout=30,
    )
    # No branch protection / no required status checks found
    if response.status_code == 404:
        return []
    # Token does not have sufficient access
    if response.status_code == 403:
        print(
            f"WARNING: Cannot access required checks for branch {branch}. "
            "Check Administration: Read permissions."
        )
        return None
    response.raise_for_status()
    data = response.json()
    contexts = data.get("contexts", [])
    contexts.extend(check.get("context") for check in data.get("checks", []) if check.get("context"))
    return list(dict.fromkeys(context for context in contexts if context))


def save_raw_pull_requests(pull_requests, output_file=RAW_OUTPUT):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(pull_requests, file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    pull_requests = extract_merged_prs()
    save_raw_pull_requests(pull_requests)
    print(f"Total merged pull requests extracted: {len(pull_requests)}")
    print(f"Pull requests saved successfully to {RAW_OUTPUT}")