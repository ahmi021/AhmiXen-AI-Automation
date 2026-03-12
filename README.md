# Ahmad AI - Viral Video Automation

This is a complete Python automation workflow to discover viral videos in AI and tech niches, sending a professional email report using a Gmail App Password.

## Requirements
- Python 3.8+
- YouTube Data API v3 Key
- Gmail App Password

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Rename `.env.example` to `.env` and fill in your details:
   ```
   YOUTUBE_API_KEY=your_api_key_here
   GMAIL_SENDER=your_email@gmail.com
   GMAIL_APP_PASSWORD=your_gmail_app_password
   GMAIL_RECIPIENT=your_email@gmail.com
   ```

3. **Get a Gmail App Password**
   - Go to your Google Account (Manage your Google Account).
   - Go to **Security**.
   - Ensure **2-Step Verification** is turned on.
   - Search for **App passwords** in the top search bar.
   - Create a new App Password (name it "YouTube Automation" or similar).
   - Copy the 16-character password into the `.env` file under `GMAIL_APP_PASSWORD` (no spaces).

4. **Running the Automation**
   Run the main script to start the scheduler.
   ```bash
   python main.py
   ```

## Schedule
The script runs every day at:
- 08:00 AM
- 05:00 PM (17:00)
- 09:00 PM (21:00)

## Features
- Fetches videos from the last 24 hours.
- Filtering based on view counts, engagement rate (likes + comments) / views > 3%, and small channel bursts.
- Generates a neat, branded HTML responsive email report.
- Sends the email flawlessly in the background using Gmail's SMTP servers and your App Password.
- Handles standard errors like YouTube Quota exceptions by emailing you a graceful fallback alert.
