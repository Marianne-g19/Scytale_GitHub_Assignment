# GitHub integration prompt

Create a Python integration that:

1. Authenticates to a REST API using an environment variable.
2. Paginates through merged pull requests for one repository.
3. Saves the raw API response as JSON.
4. Retrieves the latest review state and merge commit status/check information.
5. Produces a CSV and processed JSON containing PR number, title, author, merge date,
   code-review pass status, and required-check pass status.
6. Uses reusable HTTP sessions, retries, clear errors, and command-line limits for testing.
