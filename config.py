import os
from dotenv import load_dotenv

load_dotenv()

# We keep YOUTUBE_API_KEY just in case, but add SCRAPINGDOG_API_KEY
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
SCRAPINGDOG_API_KEY = os.getenv("SCRAPINGDOG_API_KEY")
SCRAPINGDOG_URL = os.getenv("SCRAPINGDOG_URL", "https://api.scrapingdog.com/youtube/search")
GMAIL_SENDER = os.getenv("GMAIL_SENDER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
GMAIL_RECIPIENT = os.getenv("GMAIL_RECIPIENT")
SCHEDULE_TIMES = os.getenv("SCHEDULE_TIMES", "08:00,17:00,21:00")

KEYWORDS = [
    "AI",
    "AI Agents",
    "Automation Tools",
    "Tech Innovations",
    "New Technologies",
    "Startups",
    "Online Business",
    "Entrepreneurship",
    "Tech Podcast",
    "AI Podcast"
]
