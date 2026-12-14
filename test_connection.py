import requests
from utils import get_headers

url = "https://api.github.com/repos/home-assistant/core"

response = requests.get(url, headers=get_headers())

print("Status code:", response.status_code)

if response.status_code == 200:
    data = response.json()
    print("GitHub connection successful!")
    print("Repository:", data["full_name"])
else:
    print("Something went wrong.")
    print("Response:", response.text)