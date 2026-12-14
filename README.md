# Scytale – Junior Data Engineer Home Assignment

## 1. Project Overview

This project integrates with the GitHub REST API to retrieve merged Pull Requests (PRs) from the [Home Assistant Core repository](https://github.com/home-assistant/core).

The purpose of the project is to analyze merged Pull Requests and determine whether they met the required review and status check conditions.

The project generates structured JSON files and a CSV report containing the results.

## 2. Project Requirements

The application performs the following tasks:

- Authenticates with GitHub using a Personal Access Token (PAT).
- Retrieves closed Pull Requests from the Home Assistant Core repository.
- Filters Pull Requests to include only merged PRs.
- Retrieves Pull Request reviews.
- Retrieves commit check runs.
- Determines whether at least one reviewer approved each Pull Request.
- Determines whether the required status checks passed.
- Generates processed JSON data and a CSV report.

## 3. Project Structure

```text
Scytale_GitHub_Assignment/
│
├── ai_utils/
│
├── data/
│   ├── raw/
│   │   └── merged_pull_requests.json
│   │
│   └── processed/
│       ├── processed_pull_requests.json
│       └── pull_request_report.csv
│
├── extract.py
├── transform.py
├── main.py
├── utils.py
├── test_connection.py
├── requirements.txt
├── .env
└── README.md
```

## 4. Technologies Used

- Python
- GitHub REST API
- Requests
- Python-dotenv
- JSON
- CSV

## 5. Installation and Setup

### Prerequisites

- Python 3
- Git
- A GitHub Personal Access Token

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd Scytale_GitHub_Assignment
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment:

Windows / Git Bash:

```bash
source venv/Scripts/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure GitHub authentication

Create a `.env` file in the project root directory.

Add your GitHub Personal Access Token:

```env
GITHUB_TOKEN=your_github_personal_access_token
```

The token is loaded using Python-dotenv and is used to authenticate requests to the GitHub API.

**Important:** Never commit your `.env` file or expose your personal access token.

## 6. Application Workflow

The application is divided into three main stages.

### Extraction – extract.py

Responsible for retrieving data from the GitHub REST API.

It includes functions to:

- Retrieve merged Pull Requests.
- Retrieve Pull Request reviews.
- Retrieve commit check runs.
- Retrieve commit statuses.

Raw Pull Request data is saved to:

`data/raw/merged_pull_requests.json`

### Transformation – transform.py

Responsible for processing and analyzing the extracted data.

It:
- Identifies the latest review from each reviewer.
- Determines whether at least one reviewer approved the PR.
- Retrieves the required status checks for the target branch.
- Compares required checks against successful check runs and commit statuses.
- Saves processing progress using checkpoint functionality.
- Generates processed JSON data and a CSV report.

Processed data is saved to:

`data/processed/processed_pull_requests.json`

### Main – main.py

Coordinates the complete application workflow by extracting merged PR data, executing the transformation process, and saving the generated outputs.

## 7. Output Report

The application generates a CSV report at:

`data/processed/pull_request_report.csv`

The report contains the following columns:

| Column | Description |
|---|---|
| number | Pull Request number |
| title | Pull Request title |
| author | Pull Request author |
| merge_date | Date and time the PR was merged |
| CR_Passed | Whether at least one reviewer approved the PR |
| CHECKS_PASSED | Whether all identified required checks passed |

Boolean values are represented as `True` or `False`.

## 8. Running the Application

Activate the virtual environment and execute:

```bash
python main.py
```

The application will process the extracted Pull Request data and generate the processed JSON and CSV report.

## 9. Error Handling and Authentication

The application uses GitHub API authentication through a Personal Access Token.

HTTP errors are handled using `response.raise_for_status()` to identify unsuccessful API requests.

A reusable Requests Session is used to maintain authentication headers and reuse HTTP connections across API requests.

Pagination is implemented to retrieve results across multiple pages.

The application uses retry mechanisms with exponential backoff
to handle temporary GitHub API failures.

Processing progress is saved in a checkpoint file to prevent
already processed pull requests from being processed again.

If required status checks cannot be accessed due to insufficient
permissions, the application does not incorrectly mark them
as passed.

## 10. Future Improvements

Potential improvements include:

- Improving API request efficiency for large datasets.
- Implementing API rate-limit handling and retry mechanisms.
- Caching previously retrieved reviews and check runs.
- Improving the identification of required status checks.
- Extending the application to support additional integrations such as JIRA.

---

**Project:** Scytale Junior Data Engineer Home Assignment
**Repository:** Home Assistant Core
**API:** GitHub REST API