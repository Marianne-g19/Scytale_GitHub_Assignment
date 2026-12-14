import os
import requests
from dotenv import load_dotenv

# Load the environment variables from .env
# read token from the .env file
load_dotenv(override=True)

# Get the GitHub token
# Takes the token out
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# GitHub API URL
BASE_URL = "https://api.github.com"

# Prepares security info for what githup needs
def get_headers():
    if not GITHUB_TOKEN:
        raise ValueError("GitHub token was not found!")

    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
