import requests
import logging
from config import SCRAPINGDOG_API_KEY, SCRAPINGDOG_URL, KEYWORDS

logger = logging.getLogger(__name__)

def fetch_and_filter_videos(custom_keywords=None):
    if not SCRAPINGDOG_API_KEY:
        raise ValueError("SCRAPINGDOG_API_KEY is not set.")
        
    viral_videos = []
    seen_ids = set()
    
    # Use custom keywords if provided, otherwise fallback to the default config list
    target_keywords = custom_keywords if custom_keywords else KEYWORDS
    
    for keyword in target_keywords:
        url = f"https://api.scrapingdog.com/youtube/search?api_key={SCRAPINGDOG_API_KEY}&search_query={keyword}"
        logger.info(f"Fetching Scrapingdog results for: {keyword}")
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            
            for video in data.get('video_results', []):
                # Scrapingdog returns views like "28,703 views"
                views_str = video.get('views', '0')
                views_int = int(''.join(filter(str.isdigit, views_str))) if any(char.isdigit() for char in views_str) else 0
                
                published = video.get('published_date', '')
                # Basic check for last 24 hours
                is_recent = any(x in published.lower() for x in ["hour", "day ago", "minute", "second"])
                
                video_url = video.get('link', '')
                video_id = video_url.split('v=')[-1] if 'v=' in video_url else video_url
                
                # Our new viral criteria: > 10,000 views in the last 24ish hours
                if is_recent and views_int > 10000 and video_id not in seen_ids:
                    seen_ids.add(video_id)
                    viral_videos.append({
                        'id': video_id,
                        'title': video.get('title', ''),
                        'channel_name': video.get('channel', {}).get('name', ''),
                        'url': video_url,
                        'thumbnail_url': video.get('thumbnail', {}).get('static', ''),
                        'upload_time': published,
                        'views': views_int
                    })
        except Exception as e:
            logger.error(f"Error fetching for keyword '{keyword}': {e}")
            
    # Sort by views descending
    viral_videos.sort(key=lambda x: x['views'], reverse=True)
    return viral_videos
