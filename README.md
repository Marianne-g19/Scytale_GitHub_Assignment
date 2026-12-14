# Scytale GitHub Pull Request Analysis

## 1. Project Overview

This project was developed as part of the Scytale Junior Data Engineer Home Assignment.

The purpose of the project is to extract merged pull requests from the `home-assistant/core` GitHub repository, process the information, and generate a report containing details about each pull request.

The report focuses on two key indicators:

- **CR_Passed:** Indicates whether at least one reviewer approved the pull request.
- **CHECKS_PASSED:** Indicates whether the available status checks for the pull request passed before it was merged.

The project uses the GitHub REST API to retrieve pull request information, reviews, and CI check results.

## 2. Project Requirements

The project uses the following:

- Python
- GitHub REST API
- GitHub Personal Access Token
- Requests
- Pandas
- CSV and JSON for data storage and reporting

## 3. Project Structure

```text
Scytale_GitHub_Assignment/
│
├── ai_utils/
│   └── github_prompt.md
│
├── data/
│   └── processed/
│       ├── processed_pull_requests.json
│       └── pull_request_report.csv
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

**Note:** The `.env` file contains the GitHub access token and is intentionally excluded from version control.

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

The project is divided into three main stages:

### 5.1 Extraction

The `extract.py` file communicates with the GitHub REST API.

It retrieves:

- Merged pull requests from the `home-assistant/core` repository.
- Pull request details, including the number, title, author, and merge date.
- Pull request reviews.
- Commit check runs and combined commit statuses.
- Required status check information where the API permissions allow access.

Pagination is used to retrieve results across multiple API pages. Retry handling is also included to handle temporary API and connection errors.

### 5.2 Transformation

The `transform.py` file processes the extracted information.

It determines:

- Whether a pull request received at least one reviewer approval.
- Whether the available CI status checks passed.
- The final report structure for each pull request.

The transformed data is saved in JSON and CSV formats.

### 5.3 Main execution

The `main.py` file coordinates the extraction and transformation stages.

Run the complete pipeline using:

```bash
python main.py
```

To limit the number of pull requests processed:

```bash
python main.py --max-prs 10
```

## 6. Output

The project generates the following processed files:

| File | Description |
|---|---|
| `processed_pull_requests.json` | Processed pull request data in JSON format. |
| `pull_request_report.csv` | Final report containing the pull request information and results. |

The CSV report contains the following columns:

| Column | Description |
|---|---|
| `PR_NUMBER` | The pull request number. |
| `TITLE` | The pull request title. |
| `AUTHOR` | The GitHub username of the pull request author. |
| `MERGE_DATE` | The date and time the pull request was merged. |
| `CR_Passed` | Indicates whether at least one reviewer approved the pull request. |
| `CHECKS_PASSED` | Indicates whether the available status checks passed. |

## 7. Error Handling and Limitations

The project includes retry handling for temporary API and connection errors.

Pagination is used when retrieving pull requests and related information from GitHub.

Some GitHub API endpoints require additional repository permissions. For example, accessing branch protection and required status check information may be restricted by the permissions assigned to the Personal Access Token.

When required status check information cannot be accessed, the project cannot independently confirm the complete list of checks required by the branch protection rules. Therefore, the `CHECKS_PASSED` result should be interpreted in the context of the check information available through the API.

## 8. Future Improvements

Possible improvements include:

- Adding automated unit tests.
- Improving the handling and reporting of API permission limitations.
- Adding more detailed logging.
- Supporting additional GitHub repositories.
- Providing further analysis and visualisation of pull request trends.

## 9. Author

**Marianne Grobbelaar**

Scytale Junior Data Engineer Home Assignment

GitHub: [Marianne-g19](https://github.com/Marianne-g19)

