# Scytale GitHub Pull Request Analysis

## 1. Project Overview

This project was developed as part of the Scytale Junior Data Engineer Home Assignment.

The purpose of the project is to extract merged pull requests from the `home-assistant/core` GitHub repository, process the information, and generate a report containing details about each pull request.

The report focuses on two key indicators:

- **CR_Passed:** Indicates whether at least one reviewer approved the pull request.
- **CHECKS_PASSED:** Indicates whether all required status checks passed before the pull request was merged.

The project uses the GitHub REST API to retrieve pull request information, reviews, check runs, commit statuses, and repository rulesets.

## 2. Technologies Used

- Python
- GitHub REST API
- GitHub Personal Access Token (PAT)
- Requests
- python-dotenv
- CSV and JSON

## 3. Project Structure

```text
Scytale_GitHub_Assignment/
│
├── ai_utils/
│   └── github_prompt.md
│
├── data/
│   ├── raw/
│   │   └── merged_pull_requests.json
│   │
│   └── processed/
│       ├── processed_pull_requests.json
│       ├── pull_request_report.csv
│       └── checkpoint.json
│
├── .env.example
├── .gitignore
├── extract.py
├── transform.py
├── utils.py
├── main.py
├── requirements.txt
└── README.md
```

**Note:** The `.env` file contains the GitHub access token and is intentionally excluded from version control. The checkpoint file is used to keep track of previously processed pull requests.

## 4. Installation and Setup

### 4.1 Clone the repository

```bash
git clone https://github.com/Marianne-g19/Scytale_GitHub_Assignment.git
```

Navigate into the project folder:

```bash
cd Scytale_GitHub_Assignment
```

### 4.2 Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment in Git Bash:

```bash
source venv/Scripts/activate
```

### 4.3 Install dependencies

```bash
pip install -r requirements.txt
```

### 4.4 Configure the GitHub token

Create a `.env` file in the root directory of the project.

Copy the contents of `.env.example` into the new `.env` file and add your GitHub Personal Access Token:

```env
GITHUB_TOKEN=your_github_token_here
```

The token is used to authenticate requests to the GitHub REST API.

**Important:** Never commit or share your actual `.env` file or GitHub token.

## 5. How the Project Works

The application is divided into three main stages.

### 5.1 Extraction

The `extract.py` file communicates with the GitHub REST API.

It retrieves:

- Merged pull requests from the `home-assistant/core` repository.
- Pull request reviews.
- Check runs associated with the pull request's head commit.
- Combined commit statuses.
- Required status checks configured through GitHub Repository Rulesets.

The extraction process uses pagination to retrieve results across multiple API pages. Retry handling is also implemented to handle temporary API and connection errors.

The raw pull request data is saved in:

`data/raw/merged_pull_requests.json`

### 5.2 Transformation

The `transform.py` file processes the extracted information.

It determines:

- Whether at least one reviewer approved the pull request, based on the latest review from each reviewer.
- Whether all required status checks passed before the merge date.

Required status checks are identified using the repository's active GitHub Rulesets. The program checks the results of the required check runs and commit statuses, taking their completion or update times into account.

The transformed data is saved in JSON and CSV formats.

A checkpoint file is also used to keep track of previously processed pull requests.

### 5.3 Main execution

The `main.py` file coordinates the extraction and transformation stages.

Run the complete pipeline using:

```bash
python main.py
```

To limit the number of pull requests processed during development or testing:

```bash
python main.py --max-prs 10
```

The `--max-prs` argument is optional. Without it, the program retrieves merged pull requests without a specified limit.

## 6. Output

The project generates the following files:

| File | Description |
|---|---|
| `merged_pull_requests.json` | Raw pull request data retrieved from GitHub. |
| `processed_pull_requests.json` | Processed pull request data in JSON format. |
| `pull_request_report.csv` | Final report containing the required pull request information. |
| `checkpoint.json` | Tracks previously processed pull requests. |

The CSV report contains the following columns:

| Column | Description |
|---|---|
| `number` | The pull request number. |
| `title` | The pull request title. |
| `author` | The GitHub username of the pull request author. |
| `merge_date` | The date and time the pull request was merged. |
| `CR_Passed` | Indicates whether at least one reviewer approved the pull request. |
| `CHECKS_PASSED` | Indicates whether all required status checks passed before the merge. |

## 7. Error Handling and Limitations

The project includes retry handling for temporary API and connection errors.

Pagination is used when retrieving pull requests and related information from GitHub.

The project uses GitHub Repository Rulesets to identify required status checks. This is important because repositories can configure required checks through rulesets rather than the traditional branch protection settings.

Check results are evaluated against the pull request's merge date so that checks completed after the merge are not counted.

The ruleset information retrieved represents the repository's accessible active rulesets. If rulesets have changed since an older pull request was merged, the current configuration may not represent the exact historical requirements at that time.

## 8. Future Improvements

Possible improvements include:

- Adding automated unit tests.
- Improving logging and error reporting.
- Supporting additional GitHub repositories.
- Supporting additional integrations such as JIRA.
- Providing further analysis and visualisation of pull request trends.

## 9. Author

**Marianne Grobbelaar**

Scytale Junior Data Engineer Home Assignment

GitHub: [Marianne-g19](https://github.com/Marianne-g19)
