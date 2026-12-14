import argparse

from extract import extract_merged_prs, save_raw_pull_requests
from transform import (
    save_csv_report,
    save_processed_data,
    transform_pull_requests,
)

def main(max_prs=None):
    """Run the complete application pipeline."""
    print("Starting Scytale GitHub Assignment...")

    # Step 1: Extract merged pull requests
    pull_requests = extract_merged_prs(max_prs=max_prs)
    save_raw_pull_requests(pull_requests)
    print(f"Extracted {len(pull_requests)} merged PRs.")

    # Step 2: Transform the extracted data
    transformed_data = transform_pull_requests(pull_requests)
    save_processed_data(transformed_data)
    save_csv_report(transformed_data)

    print("Scytale assignment completed successfully!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a GitHub pull request review report.")
    parser.add_argument(
        "--max-prs",
        type=int,
        default=None,
        help="Optional limit for development or testing.",
    )
    args = parser.parse_args()
    main(max_prs=args.max_prs)
