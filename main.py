import logging
import schedule
import time
import requests
import importlib
from youtube_service import fetch_and_filter_videos
from email_template import generate_html_report
from gmail_service import send_email
from datetime import datetime, timedelta
import config

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ─── Admin / System notification email (always receives health alerts) ─────────
ADMIN_NOTIFY_EMAIL = "ahmadalihafiz@icloud.com"

# ─── Track API health state across checks ──────────────────────────────────────
_last_api_status   = None   # 'ok' | 'error'
_health_log        = []     # list of (timestamp, status, detail) tuples for 24-hr digest
_last_digest_sent  = None   # datetime of last digest email


# ═══════════════════════════════════════════════════════════════
#  CORE AUTOMATION
# ═══════════════════════════════════════════════════════════════
def run_automation(keywords=None, recipient_email=None):
    logger.info("Running YouTube Viral Video Automation...")
    try:
        viral_videos = fetch_and_filter_videos(keywords)
        
        if not viral_videos:
            logger.info("No viral videos found today. Sending fallback email.")
            html_content = "<p>The YouTube automation ran successfully, but no videos met the viral criteria in the last 24 hours.</p>"
            send_email("No Viral AI & Tech Videos Today", html_content, recipient_email)
            return

        logger.info(f"Found {len(viral_videos)} viral videos. Generating report...")
        html_content = generate_html_report(viral_videos)
        
        send_email("Daily Viral AI & Tech Videos (Last 24 Hours)", html_content, recipient_email)
        logger.info("Automation completed successfully.")
        
    except requests.RequestException as e:
        logger.error(f"Scrapingdog API Error: {e}")
        send_email("YouTube Automation Error - API Issue", f"<p>Error fetching from Scrapingdog: {e}</p>", recipient_email)
            
    except Exception as e:
        logger.exception("Error during automation")
        try:
            send_email("YouTube Automation Error", f"<p>An unexpected error occurred: {e}</p>", recipient_email)
        except:
            pass


# ═══════════════════════════════════════════════════════════════
#  API HEALTH CHECKER (runs every 30 minutes)
# ═══════════════════════════════════════════════════════════════
def _do_api_ping():
    """Ping Scrapingdog and return (status, detail). status = 'ok' | 'error'."""
    importlib.reload(config)
    api_key = config.SCRAPINGDOG_API_KEY
    api_url = getattr(config, 'SCRAPINGDOG_URL', 'https://api.scrapingdog.com/youtube/search')

    if not api_key:
        return 'error', 'SCRAPINGDOG_API_KEY is not set in .env'

    try:
        url = f"{api_url}?api_key={api_key}&search_query=AI"
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            if 'video_results' in data or 'organic_results' in data or isinstance(data, list):
                return 'ok', f'HTTP 200 — {len(data.get("video_results", data) if isinstance(data, dict) else data)} results'
            body = str(data)[:200].lower()
            if any(w in body for w in ['quota', 'limit', 'expired', 'invalid', 'unauthorized']):
                return 'error', f'API quota/key issue: {str(data)[:200]}'
            return 'ok', f'HTTP 200'
        elif resp.status_code in (401, 403):
            return 'error', f'HTTP {resp.status_code} — Invalid or expired API key'
        elif resp.status_code == 429:
            return 'error', 'HTTP 429 — Rate limit / credits exhausted'
        else:
            return 'error', f'HTTP {resp.status_code}: {resp.text[:200]}'
    except requests.exceptions.ConnectionError:
        return 'error', 'Could not connect to Scrapingdog servers'
    except requests.exceptions.Timeout:
        return 'error', 'Connection timed out after 15 seconds'
    except Exception as e:
        return 'error', str(e)


def _build_alert_email(detail: str) -> str:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"""
    <div style="font-family:Arial,sans-serif;background:#120921;color:#f1f0f5;padding:30px;border-radius:12px;max-width:600px;margin:auto">
        <h2 style="color:#f43f5e;margin-bottom:8px">⚠️ AhmiXen API Alert</h2>
        <p style="color:#9d8ec4;margin-bottom:20px">A problem was detected with your Scrapingdog API connection.</p>
        <div style="background:rgba(244,63,94,.1);border:1px solid rgba(244,63,94,.3);border-radius:8px;padding:16px;margin-bottom:20px">
            <strong style="color:#f43f5e">Error Detail:</strong><br>
            <span style="color:#fca5a5;font-family:monospace;font-size:0.9em">{detail}</span>
        </div>
        <p style="color:#9d8ec4;font-size:0.85em">Detected at: {ts}</p>
        <p style="color:#9d8ec4;font-size:0.85em">
            👉 Please log in to your <strong>Admin Panel</strong> to update your API key or check your Scrapingdog credits.
        </p>
        <hr style="border-color:rgba(255,255,255,.08);margin:20px 0">
        <p style="color:#6b7280;font-size:0.75em">AhmiXen AI Automation System • This is an automated alert.</p>
    </div>"""


def _build_digest_email(log: list) -> str:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ok_count    = sum(1 for _, s, _ in log if s == 'ok')
    fail_count  = sum(1 for _, s, _ in log if s == 'error')
    total       = len(log)
    health_pct  = int((ok_count / total * 100) if total else 0)
    status_color = "#22c55e" if fail_count == 0 else ("#fbbf24" if health_pct >= 50 else "#f43f5e")
    status_label = "All Systems Go ✅" if fail_count == 0 else (f"Degraded ⚠️ ({fail_count} failures)" if health_pct >= 50 else f"Critical ❌ ({fail_count} failures)")

    rows = ""
    for (t, s, d) in log[-20:]:   # show last 20 events max
        icon  = "✅" if s == 'ok' else "❌"
        color = "#22c55e" if s == 'ok' else "#f43f5e"
        rows += f"""<tr>
            <td style="padding:6px 10px;color:#9d8ec4;font-size:.78em">{t}</td>
            <td style="padding:6px 10px;color:{color};font-weight:600">{icon} {s.upper()}</td>
            <td style="padding:6px 10px;color:#9d8ec4;font-size:.78em;word-break:break-word">{d[:80]}</td>
        </tr>"""

    return f"""
    <div style="font-family:Arial,sans-serif;background:#120921;color:#f1f0f5;padding:30px;border-radius:12px;max-width:660px;margin:auto">
        <h2 style="margin-bottom:4px">📊 24-Hour API Health Digest</h2>
        <p style="color:#9d8ec4;margin-bottom:24px">AhmiXen AI Automation · Report generated at {ts}</p>
        <div style="background:rgba(124,58,237,.15);border:1px solid rgba(124,58,237,.3);border-radius:10px;padding:18px;margin-bottom:24px;display:flex;gap:30px;flex-wrap:wrap">
            <div><div style="font-size:2rem;font-weight:800;color:{status_color}">{health_pct}%</div><div style="color:#9d8ec4;font-size:.8em">Uptime</div></div>
            <div><div style="font-size:2rem;font-weight:800;color:#22c55e">{ok_count}</div><div style="color:#9d8ec4;font-size:.8em">Passed Checks</div></div>
            <div><div style="font-size:2rem;font-weight:800;color:#f43f5e">{fail_count}</div><div style="color:#9d8ec4;font-size:.8em">Failed Checks</div></div>
            <div><div style="font-size:1.2rem;font-weight:700;color:{status_color}">{status_label}</div><div style="color:#9d8ec4;font-size:.8em">Overall Status</div></div>
        </div>
        <table style="width:100%;border-collapse:collapse;font-size:.85em">
            <thead><tr style="background:rgba(255,255,255,.05)">
                <th style="padding:8px 10px;text-align:left;color:#a78bfa">Time</th>
                <th style="padding:8px 10px;text-align:left;color:#a78bfa">Status</th>
                <th style="padding:8px 10px;text-align:left;color:#a78bfa">Detail</th>
            </tr></thead>
            <tbody>{rows if rows else '<tr><td colspan="3" style="padding:12px;color:#6b7280;text-align:center">No checks recorded yet.</td></tr>'}</tbody>
        </table>
        <hr style="border-color:rgba(255,255,255,.08);margin:20px 0">
        <p style="color:#6b7280;font-size:.75em">AhmiXen AI Automation System • Automated 24-hr digest.</p>
    </div>"""


def check_api_health():
    """Run every 30 minutes. Sends alert email on NEW failures. Always logs result."""
    global _last_api_status

    status, detail = _do_api_ping()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _health_log.append((ts, status, detail))

    logger.info(f"API Health Check: {status.upper()} — {detail}")

    # Only send alert email if status just changed from ok → error (avoid spam)
    if status == 'error' and _last_api_status != 'error':
        logger.error(f"API issue detected — sending alert to {ADMIN_NOTIFY_EMAIL}")
        try:
            send_email(
                "🚨 AhmiXen API Alert — Connection Issue Detected",
                _build_alert_email(detail),
                ADMIN_NOTIFY_EMAIL
            )
        except Exception as e:
            logger.exception("Failed to send health alert email")
    elif status == 'ok' and _last_api_status == 'error':
        # API recovered — send a recovery notification
        logger.info(f"API recovered — sending recovery notice to {ADMIN_NOTIFY_EMAIL}")
        try:
            send_email(
                "✅ AhmiXen API Recovered — Connection Restored",
                _build_alert_email(f"API is back online as of {ts}. No action needed.").replace(
                    "⚠️ AhmiXen API Alert", "✅ AhmiXen API Recovered"
                ).replace("color:#f43f5e", "color:#22c55e"),
                ADMIN_NOTIFY_EMAIL
            )
        except Exception as e:
            logger.exception("Failed to send recovery email")

    _last_api_status = status


def send_daily_health_digest():
    """Send 24-hour API health digest email every day."""
    global _last_digest_sent

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] Sending 24-hour API health digest to {ADMIN_NOTIFY_EMAIL}")
    try:
        send_email(
            f"📊 AhmiXen 24-Hr API Health Digest — {datetime.now().strftime('%b %d, %Y')}",
            _build_digest_email(_health_log),
            ADMIN_NOTIFY_EMAIL
        )
        _last_digest_sent = datetime.now()
    except Exception as e:
        print(f"Failed to send digest email: {e}")


# ═══════════════════════════════════════════════════════════════
#  SCHEDULER SETUP
# ═══════════════════════════════════════════════════════════════
def _parse_times(times_str: str) -> list:
    """Parse a comma-separated HH:MM string, return list of valid times."""
    import re
    valid = []
    for t in times_str.split(','):
        t = t.strip()
        if re.match(r'^\d{2}:\d{2}$', t):
            valid.append(t)
    return valid


def reschedule_automation():
    """Cancel all existing video-automation jobs and reschedule using current config."""
    from dotenv import load_dotenv
    import os
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path, override=True)
    
    times_str = os.getenv('SCHEDULE_TIMES', '08:00,17:00,21:00')
    times = _parse_times(times_str)

    # Clear only automation jobs cleanly using tags
    schedule.clear('automation')

    for t in times:
        schedule.every().day.at(t).do(run_automation).tag('automation')

    print(f"[{datetime.now()}] [Scheduler] Rescheduled automation to: {', '.join(times)}")
    return times


def setup_scheduler():
    print("Setting up scheduler...")
    from dotenv import load_dotenv
    import os
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path, override=True)
    
    times_str = os.getenv('SCHEDULE_TIMES', '08:00,17:00,21:00')
    times = _parse_times(times_str)

    # ── Video automation ──────────────────────────────────────
    for t in times:
        schedule.every().day.at(t).do(run_automation).tag('automation')

    # ── API health checks every 30 minutes ───────────────────
    schedule.every(30).minutes.do(check_api_health).tag('health')

    # ── 24-hour digest email (daily at 09:00) ─────────────────
    schedule.every().day.at("09:00").do(send_daily_health_digest).tag('digest')

    print(f"[{datetime.now()}] Scheduler running. Video: {', '.join(times)}")

    # Run an immediate health check at startup
    check_api_health()

    while True:
        schedule.run_pending()
        time.sleep(60)


# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import threading
    from web_ui import start_flask

    # Start Flask web server in background thread
    web_thread = threading.Thread(target=start_flask, daemon=True)
    web_thread.start()

    logger.info("Web UI started. You can manually trigger automation by visiting http://localhost:5000")

    # Run scheduler in main thread
    setup_scheduler()
