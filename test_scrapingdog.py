import requests
import json
import sys

api_key = "69aff3b43d21f5ae4273ad2b"
# Test the search endpoint with a query "AI"
url = f"https://api.scrapingdog.com/youtube/search?api_key={api_key}&search_query=AI"

try:
    response = requests.get(url)
    data = response.json()
    print(json.dumps(data[:2], indent=2)) # Print first two items to understand schema
except Exception as e:
    print(f"Error: {e}")
