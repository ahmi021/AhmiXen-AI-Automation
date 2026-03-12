def generate_html_report(videos: list):
    total_videos = len(videos)
    total_views = sum(v['views'] for v in videos)
    
    # Categorize videos based on views
    recommendation = videos[0] if videos else None
    
    # We slice out the top video, then filter the rest
    remaining = videos[1:] if len(videos) > 1 else []
    
    out_performance = [v for v in remaining if v['views'] >= 50000]
    viral = [v for v in remaining if v['views'] < 50000]

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #120921; color: #ffffff; margin: 0; padding: 20px; }}
            .container {{ max-width: 650px; margin: 0 auto; background-color: #21103A; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
            
            .header {{ background: linear-gradient(135deg, #2D1B4D, #120921); padding: 30px 20px; text-align: center; border-bottom: 3px solid #00B1FF; }}
            /* The image src will be linked using CID */
            .header img {{ max-width: 150px; margin-bottom: 10px; }}
            .header h1 {{ margin: 0; color: #ffffff; font-size: 24px; letter-spacing: 1px; }}
            .header p {{ color: #b39ddb; margin-top: 5px; font-size: 14px; }}
            
            .summary-bar {{ background-color: #673ab7; color: white; padding: 15px 20px; display: flex; justify-content: space-around; text-align: center; }}
            .summary-item strong {{ display: block; font-size: 20px; color: #00B1FF; }}
            .summary-item span {{ font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }}
            
            .section {{ padding: 20px; }}
            .section-title {{ color: #00B1FF; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 10px; margin-bottom: 20px; font-size: 18px; text-transform: uppercase; letter-spacing: 1px; }}
            
            .video-card {{ display: flex; background: rgba(0,0,0,0.2); border-radius: 8px; margin-bottom: 20px; padding: 15px; border-left: 4px solid #b39ddb; transition: transform 0.2s; text-decoration: none; color: white; }}
            .video-card:hover {{ transform: translateY(-3px); background: rgba(0, 177, 255, 0.1); border-left-color: #00B1FF; }}
            
            .rec-card {{ border-left: 4px solid #00B1FF; background: rgba(0, 177, 255, 0.05); }}
            
            .thumbnail {{ width: 180px; height: 101px; border-radius: 6px; object-fit: cover; margin-right: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.3); }}
            
            .video-info {{ flex-grow: 1; display: flex; flex-direction: column; justify-content: center; }}
            .video-title {{ margin: 0 0 10px 0; font-size: 15px; font-weight: 600; line-height: 1.4; }}
            
            .stats-row {{ display: flex; font-size: 13px; color: #b39ddb; align-items: center; gap: 15px; }}
            .stat {{ display: flex; align-items: center; gap: 5px; }}
            .stat-value {{ color: #ffffff; font-weight: bold; }}
            
            .author {{ color: #00B1FF; font-size: 13px; font-weight: bold; margin-bottom: 8px; }}
            
            .footer {{ text-align: center; padding: 30px 20px; background-color: #1a0b2e; color: #7a6b99; font-size: 12px; }}
            .footer a {{ color: #b39ddb; text-decoration: none; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <img src="cid:logo" alt="AhmiXen Logo">
                <h1>Viral Trend Intelligence</h1>
                <p>Curated AI & Technology Insights</p>
            </div>
            
            <div class="summary-bar">
                <div class="summary-item">
                    <strong>{total_videos}</strong>
                    <span>Videos Found</span>
                </div>
                <div class="summary-item">
                    <strong>{total_views:,}</strong>
                    <span>Combined Views</span>
                </div>
            </div>
    """
    
    def render_card(video, is_rec=False):
        extra_class = " rec-card" if is_rec else ""
        return f"""
            <a href="{video['url']}" class="video-card{extra_class}" target="_blank">
                <img class="thumbnail" src="{video['thumbnail_url']}" alt="Thumbnail">
                <div class="video-info">
                    <div class="author">{video['channel_name']}</div>
                    <h3 class="video-title">{video['title']}</h3>
                    <div class="stats-row">
                        <div class="stat">👁️ <span class="stat-value">{video['views']:,} views</span></div>
                        <div class="stat">🕒 <span class="stat-value">{video.get('upload_time', 'Recently')}</span></div>
                    </div>
                </div>
            </a>
        """

    if recommendation:
        html_content += """
            <div class="section">
                <h2 class="section-title">🌟 Recommendation Making Video</h2>
        """
        html_content += render_card(recommendation, is_rec=True)
        html_content += "</div>"
        
    if out_performance:
        html_content += """
            <div class="section">
                <h2 class="section-title">🔥 Out Performance Videos</h2>
        """
        for v in out_performance:
            html_content += render_card(v)
        html_content += "</div>"
        
    if viral:
        html_content += """
            <div class="section">
                <h2 class="section-title">📈 Viral Videos</h2>
        """
        for v in viral:
            html_content += render_card(v)
        html_content += "</div>"

    html_content += """
            <div class="footer">
                <p>Generated by the <a href="https://www.youtube.com/@ahmixen">AhmiXen AI</a> Trend System</p>
                <p>Automated intelligence by AhmiXen AI</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_content
