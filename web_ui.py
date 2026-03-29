import os
import re
from functools import wraps
from flask import Flask, render_template_string, jsonify, request, session, redirect, url_for
import config

app = Flask(__name__, static_folder='.', static_url_path='/static')
app.secret_key = 'AhmiXen_Admin_Secret_2026_XYZ!'

DEFAULT_KEYWORDS_STR = ", ".join(config.KEYWORDS)

# ─── Admin Credentials (hard-coded, not in .env for security) ───
ADMIN_EMAIL    = "mrahmixen@gmail.com"
ADMIN_PASSWORD = "AhmiXen@AI!021"
SECURITY_QUESTION = "What is the secret name of your brand?"
SECURITY_ANSWER   = "ahmixen!21"   # lowercase compare

ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')


# ─── Helper: read/write .env ───────────────────────────────────
def read_env():
    data = {}
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, 'r') as f:
            for line in f:
                line = line.strip()
                if line and '=' in line and not line.startswith('#'):
                    k, v = line.split('=', 1)
                    data[k.strip()] = v.strip()
    return data

def write_env(data: dict):
    with open(ENV_PATH, 'w') as f:
        for k, v in data.items():
            f.write(f"{k}={v}\n")
    # Reload environment
    for k, v in data.items():
        os.environ[k] = v

def reload_config():
    """Force config module to reload env values."""
    import importlib
    from dotenv import load_dotenv
    load_dotenv(ENV_PATH, override=True)
    importlib.reload(config)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


# ════════════════════════════════════════════════════════════
#  PUBLIC PAGE
# ════════════════════════════════════════════════════════════
PUBLIC_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AhmiXen AI - YouTube Viral Video Finder</title>
    <meta name="google-site-verification" content="YxlLF38Q6vX8G32YehgwCXfXLgdDNGV5VeRjcJm7nqk" />
    <meta name="description" content="Instantly discover viral AI & Tech YouTube videos. Get a curated report delivered to your inbox.">
    
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-57BX8DHJN2"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){dataLayer.push(arguments);}
      gtag('js', new Date());
    
      gtag('config', 'G-57BX8DHJN2');
    </script>
    
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="icon" type="image/x-icon" href="/favicon.png">
    <style>
        *,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
        :root{
            --bg:#0d0618;--card:rgba(33,16,58,0.7);--border:rgba(255,255,255,0.08);
            --accent:#7c3aed;--accent2:#00b1ff;--text:#f1f0f5;--muted:#9d8ec4;
            --success:#22c55e;--error:#f43f5e;
        }
        html{scroll-behavior:smooth}
        body{font-family:'Inter',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;overflow-x:hidden}

        /* BG */
        .bg-canvas{position:fixed;inset:0;z-index:0;overflow:hidden;pointer-events:none}
        .orb{position:absolute;border-radius:50%;filter:blur(100px);opacity:.35;animation:drift 25s infinite ease-in-out alternate}
        .orb-1{width:600px;height:600px;background:#5b21b6;top:-200px;right:-150px;animation-delay:0s}
        .orb-2{width:500px;height:500px;background:#0369a1;bottom:-100px;left:-100px;animation-delay:-8s}
        .orb-3{width:300px;height:300px;background:#7c3aed;top:45%;left:50%;animation-delay:-15s}
        @keyframes drift{0%{transform:translate(0,0) scale(1)}50%{transform:translate(-40px,60px) scale(1.1)}100%{transform:translate(40px,-30px) scale(.95)}}

        .particles{position:fixed;inset:0;z-index:0;pointer-events:none}
        .particle{position:absolute;width:2px;height:2px;border-radius:50%;animation:float-particle linear infinite}
        @keyframes float-particle{0%{transform:translateY(100vh);opacity:0}10%{opacity:.8}90%{opacity:.6}100%{transform:translateY(-50px);opacity:0}}

        /* NAV */
        nav{position:fixed;top:0;left:0;right:0;z-index:100;display:flex;align-items:center;justify-content:space-between;padding:14px 40px;background:rgba(13,6,24,.88);backdrop-filter:blur(20px);border-bottom:1px solid var(--border)}
        .nav-logo img{height:36px;filter:drop-shadow(0 0 8px rgba(124,58,237,.4));transition:filter .3s}
        .nav-logo img:hover{filter:drop-shadow(0 0 14px rgba(0,177,255,.6))}
        .nav-links{display:flex;align-items:center;gap:12px}
        .yt-btn{display:flex;align-items:center;gap:8px;padding:9px 18px;border-radius:50px;background:linear-gradient(135deg,#ff0000,#cc0000);color:#fff;font-weight:600;font-size:.82rem;text-decoration:none;letter-spacing:.4px;transition:all .3s;box-shadow:0 0 20px rgba(255,0,0,.2)}
        .yt-btn:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(255,0,0,.4)}
        .yt-btn svg{width:15px;height:15px;flex-shrink:0}
        .admin-link{padding:8px 16px;border-radius:50px;background:rgba(124,58,237,.15);border:1px solid rgba(124,58,237,.3);color:#a78bfa;font-size:.8rem;font-weight:600;text-decoration:none;transition:all .3s}
        .admin-link:hover{background:rgba(124,58,237,.3);border-color:rgba(124,58,237,.6)}

        /* MAIN */
        main{position:relative;z-index:1;padding-top:90px}

        /* HERO */
        .hero{text-align:center;padding:70px 24px 30px;max-width:780px;margin:0 auto}
        .badge{display:inline-flex;align-items:center;gap:6px;padding:5px 14px;border-radius:50px;border:1px solid rgba(124,58,237,.4);background:rgba(124,58,237,.1);font-size:.78rem;font-weight:600;color:#a78bfa;margin-bottom:20px;animation:fadeDown .6s ease forwards}
        .badge::before{content:'';width:6px;height:6px;background:#a78bfa;border-radius:50%;animation:blink 1.5s infinite}
        @keyframes blink{50%{opacity:.2}}
        .hero h1{font-size:clamp(2rem,5vw,3.2rem);font-weight:800;line-height:1.15;margin-bottom:16px;background:linear-gradient(135deg,#fff 30%,#a78bfa 70%,#60a5fa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;animation:fadeDown .7s .1s ease both}
        .hero > p{font-size:1rem;color:var(--muted);max-width:520px;margin:0 auto 30px;line-height:1.7;animation:fadeDown .7s .2s ease both}
        @keyframes fadeDown{from{opacity:0;transform:translateY(-20px)}to{opacity:1;transform:translateY(0)}}

        /* FORM CARD */
        .form-wrap{max-width:620px;margin:0 auto 60px;padding:0 24px}
        .glass-card{background:var(--card);border:1px solid var(--border);border-radius:24px;padding:36px 32px;backdrop-filter:blur(20px);box-shadow:0 30px 60px rgba(0,0,0,.4)}
        .form-hdr{display:flex;align-items:center;gap:12px;margin-bottom:26px}
        .form-hdr-icon{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:flex;align-items:center;justify-content:center;font-size:1.1rem;flex-shrink:0}
        .form-hdr h2{font-size:1.1rem;font-weight:700}
        .form-hdr p{font-size:.78rem;color:var(--muted);margin-top:2px}

        .field-group{margin-bottom:18px}
        label.fl{display:block;font-size:.75rem;font-weight:600;color:var(--accent2);letter-spacing:1px;text-transform:uppercase;margin-bottom:7px}
        .iw{position:relative}
        .iico{position:absolute;left:13px;top:50%;transform:translateY(-50%);color:var(--muted);pointer-events:none}
        input.fi,textarea.fi{width:100%;background:rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.12);color:var(--text);padding:12px 13px 12px 40px;border-radius:10px;font-family:'Inter',sans-serif;font-size:.92rem;transition:border-color .3s,box-shadow .3s;outline:none;caret-color:var(--accent2)}
        textarea.fi{padding-left:13px;resize:vertical;min-height:86px}
        input.fi:focus,textarea.fi:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(0,177,255,.12)}
        input.fi::placeholder{color:var(--muted)}
        .rem-row{display:flex;align-items:center;gap:9px;margin-top:7px}
        .rem-row input[type=checkbox]{width:15px;height:15px;accent-color:var(--accent);cursor:pointer}
        .rem-row label{font-size:.8rem;color:var(--muted);cursor:pointer}
        .divider{border:none;border-top:1px solid var(--border);margin:22px 0}

        /* BUTTON */
        .trigger-btn{width:100%;padding:15px 24px;border:none;border-radius:12px;background:linear-gradient(135deg,var(--accent),#5b21b6 50%,var(--accent2));background-size:200% 200%;background-position:left center;color:#fff;font-family:'Inter',sans-serif;font-size:.95rem;font-weight:700;cursor:pointer;letter-spacing:1px;position:relative;overflow:hidden;transition:background-position .5s,transform .2s,box-shadow .3s;box-shadow:0 10px 30px rgba(124,58,237,.35)}
        .trigger-btn:hover{background-position:right center;transform:translateY(-2px);box-shadow:0 16px 40px rgba(124,58,237,.5)}
        .trigger-btn:active{transform:translateY(1px)}
        .trigger-btn::after{content:'';position:absolute;top:0;left:-100%;width:100%;height:100%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.15),transparent);transition:left .5s}
        .trigger-btn:hover::after{left:100%}
        .trigger-btn.loading{pointer-events:none;opacity:.85}
        .btn-inner{display:flex;align-items:center;justify-content:center;gap:10px}
        .spinner{display:none;width:17px;height:17px;border:2.5px solid rgba(255,255,255,.3);border-top-color:#fff;border-radius:50%;animation:spin .8s linear infinite}
        .trigger-btn.loading .spinner{display:block}
        @keyframes spin{to{transform:rotate(360deg)}}

        /* STATUS */
        .status-box{margin-top:18px;padding:13px 16px;border-radius:10px;font-size:.88rem;font-weight:500;display:none;align-items:center;gap:10px;animation:popUp .4s cubic-bezier(.34,1.56,.64,1) both}
        .status-box.show{display:flex}
        .status-box.success{background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);color:var(--success)}
        .status-box.error{background:rgba(244,63,94,.1);border:1px solid rgba(244,63,94,.3);color:var(--error)}
        .status-box.loading{background:rgba(0,177,255,.08);border:1px solid rgba(0,177,255,.2);color:var(--accent2)}
        @keyframes popUp{from{opacity:0;transform:scale(.95) translateY(6px)}to{opacity:1;transform:scale(1) translateY(0)}}

        /* TAGS */
        .feat-tags{display:flex;justify-content:center;flex-wrap:wrap;gap:10px;margin-top:24px}
        .feat-tag{display:flex;align-items:center;gap:6px;padding:5px 13px;border-radius:50px;border:1px solid var(--border);background:rgba(255,255,255,.03);font-size:.76rem;color:var(--muted)}
        .feat-tag .dot{width:5px;height:5px;border-radius:50%;background:var(--accent)}

        /* HOW IT WORKS */
        .section{max-width:940px;margin:0 auto 70px;padding:0 24px}
        .section-title{text-align:center;font-size:1rem;font-weight:700;color:var(--accent2);letter-spacing:2px;text-transform:uppercase;margin-bottom:30px}
        .steps-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:18px}
        .step-card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:26px 20px;text-align:center;transition:border-color .3s,transform .3s,box-shadow .3s;position:relative;overflow:hidden}
        .step-card:hover{border-color:rgba(124,58,237,.4);transform:translateY(-4px);box-shadow:0 20px 40px rgba(0,0,0,.3)}
        .step-icon{width:50px;height:50px;border-radius:14px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:flex;align-items:center;justify-content:center;font-size:1.3rem;margin:0 auto 14px;box-shadow:0 8px 20px rgba(124,58,237,.3)}
        .step-num{position:absolute;top:12px;right:14px;font-size:1.8rem;font-weight:800;color:rgba(255,255,255,.04);font-family:monospace}
        .step-card h3{font-size:.9rem;font-weight:700;margin-bottom:7px}
        .step-card p{font-size:.82rem;color:var(--muted);line-height:1.6}

        /* STATS */
        .stats-row{display:flex;justify-content:center;gap:40px;flex-wrap:wrap;margin-bottom:50px}
        .stat-num{font-size:1.7rem;font-weight:800;background:linear-gradient(135deg,var(--accent2),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
        .stat-lbl{font-size:.76rem;color:var(--muted);margin-top:3px;font-weight:500}

        /* FOOTER */
        footer{position:relative;z-index:1;text-align:center;padding:28px 20px;color:var(--muted);font-size:.8rem;border-top:1px solid var(--border)}
        footer a{color:var(--accent2);text-decoration:none}
        footer a:hover{text-decoration:underline}

        @media(max-width:600px){nav{padding:12px 16px}.hero{padding:55px 16px 20px}.glass-card{padding:26px 18px}}
    </style>
</head>
<body>
<div class="bg-canvas">
    <div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div>
</div>
<div class="particles" id="particles"></div>

<!-- NAVBAR -->
<nav>
    <a class="nav-logo" href="#"><img src="static/AhmiXen-Logo-WHITE.png" alt="AhmiXen"></a>
    <div class="nav-links">
        <a class="admin-link" href="/admin">⚙️ Admin</a>
        <a class="yt-btn" href="https://www.youtube.com/@AhmiXen" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" fill="currentColor"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8A3 3 0 0 0 2.6 20c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.7 15.5V8.5l6.3 3.5-6.3 3.5z"/></svg>
            AhmiXen AI YT
        </a>
    </div>
</nav>

<main>
    <!-- HERO -->
    <section class="hero">
        <div class="badge">🤖 AI-Powered YouTube Intelligence</div>
        <h1>Discover Viral AI &amp; Tech Videos — Instantly</h1>
        <p>Enter your keywords, hit the button, and get a curated report delivered to your inbox.</p>
    </section>

    <!-- ★ SCAN TOOL (above guidance) -->
    <div class="form-wrap">
        <div class="glass-card">
            <div class="form-hdr">
                <div class="form-hdr-icon">🚀</div>
                <div><h2>Launch a Scan</h2><p>Configure your scan and get results in seconds</p></div>
            </div>

            <div class="field-group">
                <label class="fl" for="emailInput">Recipient Email</label>
                <div class="iw">
                    <span class="iico"><svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 7 10 7 10-7"/></svg></span>
                    <input id="emailInput" class="fi" type="email" placeholder="you@example.com" autocomplete="email">
                </div>
                <div class="rem-row">
                    <input type="checkbox" id="rememberEmail">
                    <label for="rememberEmail">Remember my email for next time</label>
                </div>
            </div>

            <div class="field-group">
                <label class="fl" for="keywordsInput">Target Keywords <span style="color:var(--muted);font-weight:400;text-transform:none">(comma separated)</span></label>
                <textarea id="keywordsInput" class="fi" placeholder="e.g. AI Agents, Automation, Tech Startups">{{ default_keywords }}</textarea>
            </div>

            <hr class="divider">

            <button id="triggerBtn" class="trigger-btn" onclick="triggerScan()">
                <div class="btn-inner">
                    <div class="spinner"></div>
                    <span id="btnLabel">⚡ INITIALIZE SCAN</span>
                </div>
            </button>

            <div id="statusBox" class="status-box"></div>

            <div class="feat-tags">
                <div class="feat-tag"><span class="dot"></span>Real-time Scraping</div>
                <div class="feat-tag"><span class="dot"></span>Dark Purple Report</div>
                <div class="feat-tag"><span class="dot"></span>Viral + OutPerformer Sections</div>
                <div class="feat-tag"><span class="dot"></span>Auto-Scheduled Daily</div>
            </div>
        </div>
    </div>

    <!-- STATS -->
    <div style="margin-bottom:50px">
        <div class="stats-row">
            <div class="stat"><div class="stat-num">10+</div><div class="stat-lbl">AI Niches Tracked</div></div>
            <div class="stat"><div class="stat-num">3</div><div class="stat-lbl">Reports / Day</div></div>
            <div class="stat"><div class="stat-num">50K+</div><div class="stat-lbl">View Threshold</div></div>
        </div>
    </div>

    <!-- HOW IT WORKS -->
    <section class="section">
        <div class="section-title">How It Works</div>
        <div class="steps-grid">
            <div class="step-card"><span class="step-num">01</span><div class="step-icon">🔑</div><h3>Set Your Keywords</h3><p>Type any topics or niches — AI, Crypto, Startups, or anything else.</p></div>
            <div class="step-card"><span class="step-num">02</span><div class="step-icon">📧</div><h3>Enter Your Email</h3><p>Provide the email where you want the curated report delivered.</p></div>
            <div class="step-card"><span class="step-num">03</span><div class="step-icon">⚡</div><h3>Initialize Scan</h3><p>Click the button — our engine scrapes YouTube in real time for top videos.</p></div>
            <div class="step-card"><span class="step-num">04</span><div class="step-icon">📊</div><h3>Get Your Report</h3><p>Receive a beautiful email report with Recommendations, OutPerformers &amp; Virals.</p></div>
        </div>
    </section>
</main>

<footer>
    <p>Built with ❤️ by <a href="https://www.youtube.com/@AhmiXen" target="_blank">AhmiXen</a> · Powered by AhmiXen AI · © 2026</p>
</footer>

<script>
const container = document.getElementById('particles');
for(let i=0;i<30;i++){
    const p=document.createElement('div');p.className='particle';
    p.style.cssText=`left:${Math.random()*100}%;animation-duration:${8+Math.random()*14}s;animation-delay:${Math.random()*12}s;background:${Math.random()>.5?'rgba(124,58,237,.7)':'rgba(0,177,255,.7)'};width:${1+Math.random()*2}px;height:${1+Math.random()*2}px;`;
    container.appendChild(p);
}
const emailEl=document.getElementById('emailInput');
const remEl=document.getElementById('rememberEmail');
const saved=localStorage.getItem('axEmail');
const savedRem=localStorage.getItem('axRemember')==='true';
if(savedRem&&saved){emailEl.value=saved;remEl.checked=true;}
emailEl.addEventListener('input',()=>{if(remEl.checked)localStorage.setItem('axEmail',emailEl.value);});
remEl.addEventListener('change',()=>{localStorage.setItem('axRemember',remEl.checked);if(remEl.checked)localStorage.setItem('axEmail',emailEl.value);else localStorage.removeItem('axEmail');});

function setStatus(type,msg){
    const box=document.getElementById('statusBox');
    box.className='status-box show '+type;
    const icons={success:'✅',error:'❌',loading:'⏳'};
    box.innerHTML=`<span>${icons[type]}</span><span>${msg}</span>`;
}
function triggerScan(){
    const email=emailEl.value.trim();
    const kw=document.getElementById('keywordsInput').value.trim();
    const btn=document.getElementById('triggerBtn');
    if(!email){setStatus('error','Please enter a recipient email address.');return;}
    if(!email.includes('@')){setStatus('error','Please enter a valid email address.');return;}
    const kwList=kw.split(',').map(s=>s.trim()).filter(s=>s.length>0);
    if(kwList.length===0){setStatus('error','Please enter at least one keyword.');return;}
    if(remEl.checked)localStorage.setItem('axEmail',email);
    btn.classList.add('loading');
    document.getElementById('btnLabel').textContent='Scanning YouTube...';
    setStatus('loading','Fetching viral videos … this may take 20–40 seconds.');
    fetch('/api/trigger',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({keywords:kwList,recipient_email:email})})
    .then(r=>r.json()).then(data=>{
        btn.classList.remove('loading');
        document.getElementById('btnLabel').textContent='⚡ INITIALIZE SCAN';
        if(data.success)setStatus('success',data.message);
        else setStatus('error','Error: '+data.error);
    }).catch(()=>{btn.classList.remove('loading');document.getElementById('btnLabel').textContent='⚡ INITIALIZE SCAN';setStatus('error','Network error. Is the server running?');});
}
</script>
</body>
</html>
"""

# ════════════════════════════════════════════════════════════
#  ADMIN LOGIN
# ════════════════════════════════════════════════════════════
LOGIN_HTML = """
<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Admin Login – AhmiXen</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" type="image/x-icon" href="/favicon.png">

    <!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-57BX8DHJN2"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  gtag('config', 'G-57BX8DHJN2');
</script>
    
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0618;--card:rgba(33,16,58,.8);--border:rgba(255,255,255,.08);--accent:#7c3aed;--accent2:#00b1ff;--text:#f1f0f5;--muted:#9d8ec4;--error:#f43f5e}
body{font-family:'Inter',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;display:flex;align-items:center;justify-content:center;overflow:hidden}
.bg-canvas{position:fixed;inset:0;z-index:0;pointer-events:none}
.orb{position:absolute;border-radius:50%;filter:blur(100px);opacity:.3;animation:drift 25s infinite ease-in-out alternate}
.orb-1{width:500px;height:500px;background:#5b21b6;top:-150px;right:-100px}
.orb-2{width:400px;height:400px;background:#0369a1;bottom:-80px;left:-80px;animation-delay:-10s}
@keyframes drift{0%{transform:translate(0,0)}100%{transform:translate(-40px,50px)}}
.card{position:relative;z-index:1;background:var(--card);border:1px solid var(--border);border-radius:24px;padding:44px 40px;width:100%;max-width:400px;backdrop-filter:blur(20px);box-shadow:0 30px 60px rgba(0,0,0,.5);animation:slideUp .7s ease forwards;opacity:0;transform:translateY(24px)}
@keyframes slideUp{to{opacity:1;transform:translateY(0)}}
.logo-wrap{text-align:center;margin-bottom:28px}
.logo-wrap img{height:40px;filter:drop-shadow(0 0 10px rgba(124,58,237,.5))}
h1{text-align:center;font-size:1.3rem;font-weight:800;margin-bottom:6px;background:linear-gradient(135deg,#fff,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
.sub{text-align:center;font-size:.82rem;color:var(--muted);margin-bottom:28px}
.fl{display:block;font-size:.74rem;font-weight:600;color:var(--accent2);letter-spacing:1px;text-transform:uppercase;margin-bottom:7px}
.iw{position:relative;margin-bottom:16px}
.iico{position:absolute;left:13px;top:50%;transform:translateY(-50%);color:var(--muted);pointer-events:none}
.fi{width:100%;background:rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.12);color:var(--text);padding:12px 13px 12px 40px;border-radius:10px;font-family:'Inter',sans-serif;font-size:.9rem;outline:none;transition:border-color .3s,box-shadow .3s;caret-color:var(--accent2)}
.fi:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(0,177,255,.12)}
.fi::placeholder{color:var(--muted)}
.btn{width:100%;padding:14px;border:none;border-radius:12px;background:linear-gradient(135deg,var(--accent),#5b21b6,var(--accent2));background-size:200%;background-position:left;color:#fff;font-family:'Inter',sans-serif;font-size:.95rem;font-weight:700;cursor:pointer;letter-spacing:.8px;transition:background-position .5s,transform .2s,box-shadow .3s;box-shadow:0 10px 30px rgba(124,58,237,.3);margin-top:6px}
.btn:hover{background-position:right;transform:translateY(-2px);box-shadow:0 14px 36px rgba(124,58,237,.5)}
.alert{padding:11px 14px;border-radius:8px;font-size:.85rem;margin-bottom:18px;display:flex;align-items:center;gap:8px}
.alert.error{background:rgba(244,63,94,.1);border:1px solid rgba(244,63,94,.3);color:var(--error)}
.alert.success{background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);color:#22c55e}
.forgot{display:block;text-align:center;margin-top:16px;font-size:.8rem;color:var(--muted);text-decoration:none;transition:color .2s}
.forgot:hover{color:var(--accent2)}
.back{display:block;text-align:center;margin-top:12px;font-size:.8rem;color:var(--muted);text-decoration:none}
.back:hover{color:var(--text)}
</style></head><body>
<div class="bg-canvas"><div class="orb orb-1"></div><div class="orb orb-2"></div></div>
<div class="card">
    <div class="logo-wrap"><img src="/AhmiXen-Logo-WHITE.png" alt="AhmiXen"></div>
    <h1>Admin Login</h1>
    <p class="sub">Manage API credentials &amp; settings</p>
    {% if error %}<div class="alert error">❌ {{ error }}</div>{% endif %}
    {% if success %}<div class="alert success">✅ {{ success }}</div>{% endif %}
    <form method="POST">
        <label class="fl" for="em">Email</label>
        <div class="iw">
            <span class="iico"><svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 7 10 7 10-7"/></svg></span>
            <input class="fi" id="em" name="email" type="email" placeholder="admin@example.com" required autocomplete="username" value="{{ prefill or '' }}">
        </div>
        <label class="fl" for="pw">Password</label>
        <div class="iw">
            <span class="iico"><svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg></span>
            <input class="fi" id="pw" name="password" type="password" placeholder="••••••••" required autocomplete="current-password">
        </div>
        <button class="btn" type="submit">🔐 LOGIN</button>
    </form>
    <a class="forgot" href="/admin/forgot-password">Forgot password?</a>
    <a class="back" href="/">← Back to Tool</a>
</div>
</body></html>
"""

# ════════════════════════════════════════════════════════════
#  FORGOT PASSWORD
# ════════════════════════════════════════════════════════════
FORGOT_HTML = """
<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Forgot Password – AhmiXen Admin</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" type="image/x-icon" href="/favicon.png">
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0618;--card:rgba(33,16,58,.8);--border:rgba(255,255,255,.08);--accent:#7c3aed;--accent2:#00b1ff;--text:#f1f0f5;--muted:#9d8ec4;--error:#f43f5e}
body{font-family:'Inter',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;display:flex;align-items:center;justify-content:center;overflow:hidden}
.bg-canvas{position:fixed;inset:0;z-index:0;pointer-events:none}
.orb{position:absolute;border-radius:50%;filter:blur(100px);opacity:.3;animation:drift 25s infinite ease-in-out alternate}
.orb-1{width:500px;height:500px;background:#5b21b6;top:-150px;right:-100px}
.orb-2{width:400px;height:400px;background:#0369a1;bottom:-80px;left:-80px;animation-delay:-10s}
@keyframes drift{0%{transform:translate(0,0)}100%{transform:translate(-40px,50px)}}
.card{position:relative;z-index:1;background:var(--card);border:1px solid var(--border);border-radius:24px;padding:40px 36px;width:100%;max-width:400px;backdrop-filter:blur(20px);box-shadow:0 30px 60px rgba(0,0,0,.5);animation:slideUp .7s ease forwards;opacity:0;transform:translateY(24px)}
@keyframes slideUp{to{opacity:1;transform:translateY(0)}}
h1{font-size:1.2rem;font-weight:800;margin-bottom:6px;background:linear-gradient(135deg,#fff,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
.sub{font-size:.82rem;color:var(--muted);margin-bottom:26px;line-height:1.5}
.fl{display:block;font-size:.74rem;font-weight:600;color:var(--accent2);letter-spacing:1px;text-transform:uppercase;margin-bottom:7px}
.iw{margin-bottom:16px}
.fi{width:100%;background:rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.12);color:var(--text);padding:12px 13px;border-radius:10px;font-family:'Inter',sans-serif;font-size:.9rem;outline:none;transition:border-color .3s;caret-color:var(--accent2)}
.fi:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(0,177,255,.12)}
.fi::placeholder{color:var(--muted)}
.btn{width:100%;padding:13px;border:none;border-radius:12px;background:linear-gradient(135deg,var(--accent),#5b21b6);color:#fff;font-family:'Inter',sans-serif;font-size:.92rem;font-weight:700;cursor:pointer;transition:opacity .3s;box-shadow:0 10px 30px rgba(124,58,237,.3)}
.btn:hover{opacity:.9}
.alert{padding:11px 14px;border-radius:8px;font-size:.85rem;margin-bottom:18px;display:flex;align-items:center;gap:8px}
.alert.error{background:rgba(244,63,94,.1);border:1px solid rgba(244,63,94,.3);color:var(--error)}
.alert.success{background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);color:#22c55e}
.info-box{background:rgba(0,177,255,.06);border:1px solid rgba(0,177,255,.2);border-radius:10px;padding:14px 16px;font-size:.82rem;color:var(--accent2);margin-bottom:22px;line-height:1.6}
.back{display:block;text-align:center;margin-top:16px;font-size:.8rem;color:var(--muted);text-decoration:none}
.back:hover{color:var(--text)}
</style></head><body>
<div class="bg-canvas"><div class="orb orb-1"></div><div class="orb orb-2"></div></div>
<div class="card">
    <h1>🔑 Forgot Password</h1>
    <p class="sub">Answer the security question to reveal your password.</p>
    <div class="info-box">Security Question:<br><strong>{{ question }}</strong></div>
    {% if error %}<div class="alert error">❌ {{ error }}</div>{% endif %}
    {% if revealed %}
        <div class="alert success" style="flex-direction:column;align-items:flex-start;gap:4px">
            <span>✅ Correct! Your password is:</span>
            <strong style="font-size:1rem;letter-spacing:.5px">{{ revealed }}</strong>
        </div>
        <a class="back" href="/admin">← Go to Login</a>
    {% else %}
        <form method="POST">
            <label class="fl" for="ans">Your Answer</label>
            <div class="iw"><input class="fi" id="ans" name="answer" type="text" placeholder="Type your answer…" required></div>
            <button class="btn" type="submit">Reveal Password</button>
        </form>
        <a class="back" href="/admin">← Back to Login</a>
    {% endif %}
</div>
</body></html>
"""

# ════════════════════════════════════════════════════════════
#  ADMIN DASHBOARD
# ════════════════════════════════════════════════════════════
ADMIN_HTML = """
<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Admin Dashboard – AhmiXen</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" type="image/x-icon" href="/favicon.png">
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0618;--card:rgba(33,16,58,.7);--border:rgba(255,255,255,.08);--accent:#7c3aed;--accent2:#00b1ff;--text:#f1f0f5;--muted:#9d8ec4;--success:#22c55e;--error:#f43f5e}
body{font-family:'Inter',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;overflow-x:hidden}
.bg-canvas{position:fixed;inset:0;z-index:0;pointer-events:none}
.orb{position:absolute;border-radius:50%;filter:blur(100px);opacity:.25;animation:drift 25s infinite ease-in-out alternate}
.orb-1{width:600px;height:600px;background:#5b21b6;top:-200px;right:-150px}
.orb-2{width:400px;height:400px;background:#0369a1;bottom:-100px;left:-50px;animation-delay:-10s}
@keyframes drift{0%{transform:translate(0,0)}100%{transform:translate(-40px,50px)}}
nav{position:fixed;top:0;left:0;right:0;z-index:100;display:flex;align-items:center;justify-content:space-between;padding:13px 40px;background:rgba(13,6,24,.9);backdrop-filter:blur(20px);border-bottom:1px solid var(--border)}
.nav-logo img{height:34px;filter:drop-shadow(0 0 8px rgba(124,58,237,.4))}
.nav-links{display:flex;align-items:center;gap:10px}
.nav-tag{font-size:.78rem;font-weight:600;color:#a78bfa;background:rgba(124,58,237,.15);border:1px solid rgba(124,58,237,.3);padding:5px 12px;border-radius:50px}
.logout-btn{padding:7px 16px;border-radius:50px;background:rgba(244,63,94,.12);border:1px solid rgba(244,63,94,.3);color:#f87171;font-size:.78rem;font-weight:600;text-decoration:none;transition:all .3s}
.logout-btn:hover{background:rgba(244,63,94,.25)}
.back-btn{padding:7px 16px;border-radius:50px;background:rgba(255,255,255,.05);border:1px solid var(--border);color:var(--muted);font-size:.78rem;font-weight:600;text-decoration:none;transition:all .3s}
.back-btn:hover{color:var(--text)}
main{position:relative;z-index:1;padding:100px 24px 60px;max-width:800px;margin:0 auto}
.page-title{font-size:1.8rem;font-weight:800;background:linear-gradient(135deg,#fff,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:6px}
.page-sub{color:var(--muted);font-size:.9rem;margin-bottom:36px}
.section-label{font-size:.78rem;font-weight:700;color:var(--accent2);letter-spacing:2px;text-transform:uppercase;margin-bottom:16px;display:flex;align-items:center;gap:8px}
.section-label::after{content:'';flex:1;height:1px;background:var(--border)}
.card{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:28px 26px;backdrop-filter:blur(20px);margin-bottom:24px;box-shadow:0 20px 40px rgba(0,0,0,.3)}
.fields-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:600px){.fields-grid{grid-template-columns:1fr}}
.field-group{display:flex;flex-direction:column;gap:6px}
.fl{font-size:.74rem;font-weight:600;color:var(--accent2);letter-spacing:1px;text-transform:uppercase}
.fi{width:100%;background:rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.12);color:var(--text);padding:11px 13px;border-radius:9px;font-family:'Inter',sans-serif;font-size:.88rem;outline:none;transition:border-color .3s,box-shadow .3s;caret-color:var(--accent2)}
.fi:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(0,177,255,.1)}
.fi::placeholder{color:var(--muted)}
.hint{font-size:.73rem;color:var(--muted);margin-top:3px;line-height:1.4}
.save-btn{margin-top:20px;padding:13px 32px;border:none;border-radius:10px;background:linear-gradient(135deg,var(--accent),#5b21b6);color:#fff;font-family:'Inter',sans-serif;font-size:.9rem;font-weight:700;cursor:pointer;letter-spacing:.6px;transition:opacity .3s,transform .2s,box-shadow .3s;box-shadow:0 8px 24px rgba(124,58,237,.3)}
.save-btn:hover{opacity:.9;transform:translateY(-2px);box-shadow:0 14px 32px rgba(124,58,237,.5)}
.alert{padding:12px 16px;border-radius:10px;font-size:.87rem;margin-bottom:22px;display:flex;align-items:center;gap:10px;animation:popUp .4s ease both}
.alert.success{background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);color:var(--success)}
.alert.error{background:rgba(244,63,94,.1);border:1px solid rgba(244,63,94,.3);color:var(--error)}
@keyframes popUp{from{opacity:0;transform:scale(.95) translateY(6px)}to{opacity:1;transform:scale(1) translateY(0)}}
.info-banner{background:rgba(0,177,255,.06);border:1px solid rgba(0,177,255,.15);border-radius:12px;padding:14px 18px;font-size:.82rem;color:var(--accent2);margin-bottom:28px;line-height:1.6}
/* health check */
.health-card{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:26px;margin-bottom:24px;box-shadow:0 20px 40px rgba(0,0,0,.3)}
.health-row{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.check-btn{padding:11px 24px;border:none;border-radius:10px;background:linear-gradient(135deg,var(--accent2),#0284c7);color:#fff;font-family:'Inter',sans-serif;font-size:.85rem;font-weight:700;cursor:pointer;letter-spacing:.5px;transition:opacity .3s,transform .2s;box-shadow:0 6px 18px rgba(0,177,255,.25);white-space:nowrap}
.check-btn:hover{opacity:.9;transform:translateY(-1px)}
.check-btn:disabled{opacity:.6;cursor:default;transform:none}
.health-status{font-size:.88rem;font-weight:500;padding:10px 16px;border-radius:8px;display:none;align-items:center;gap:8px;animation:popUp .4s ease both}
.health-status.show{display:flex}
.health-status.ok{background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);color:#22c55e}
.health-status.warn{background:rgba(251,191,36,.08);border:1px solid rgba(251,191,36,.3);color:#fbbf24}
.health-status.bad{background:rgba(244,63,94,.1);border:1px solid rgba(244,63,94,.3);color:var(--error)}
.health-meta{font-size:.78rem;color:var(--muted);margin-top:8px;line-height:1.5}
/* times editor */
.times-wrap{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}
.time-chip{display:flex;align-items:center;gap:6px;background:rgba(124,58,237,.15);border:1px solid rgba(124,58,237,.3);border-radius:8px;padding:6px 12px;font-size:.88rem;font-weight:600;color:#a78bfa}
.time-chip button{background:none;border:none;color:#f43f5e;cursor:pointer;font-size:.9rem;line-height:1;padding:0;margin-left:2px}
.add-time-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.time-fi{background:rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.12);color:var(--text);padding:9px 12px;border-radius:8px;font-family:'Inter',sans-serif;font-size:.88rem;outline:none;transition:border-color .3s;width:110px}
.time-fi:focus{border-color:var(--accent2)}
.add-time-btn{padding:9px 18px;background:rgba(124,58,237,.2);border:1px solid rgba(124,58,237,.4);color:#a78bfa;border-radius:8px;font-size:.85rem;font-weight:600;cursor:pointer;transition:all .2s}
.add-time-btn:hover{background:rgba(124,58,237,.35)}
</style></head>
<body>
<div class="bg-canvas"><div class="orb orb-1"></div><div class="orb orb-2"></div></div>
<nav>
    <a class="nav-logo" href="/"><img src="/AhmiXen-Logo-WHITE.png" alt="AhmiXen"></a>
    <div class="nav-links">
        <span class="nav-tag">⚙️ Admin Panel</span>
        <a class="back-btn" href="/">← Tool</a>
        <a class="logout-btn" href="/admin/logout">Logout</a>
    </div>
</nav>
<main>
    <div class="page-title">Admin Dashboard</div>
    <p class="page-sub">Update API credentials, email settings, and other configuration. Changes apply immediately.</p>

    <div class="info-banner">
        ℹ️ All settings are saved directly to your <strong>.env</strong> file and take effect on the next scan. The current values are pre-filled below.
    </div>

    {% if success %}<div class="alert success">✅ {{ success }}</div>{% endif %}
    {% if error %}<div class="alert error">❌ {{ error }}</div>{% endif %}

    <!-- ── API HEALTH CHECK ── -->
    <div class="section-label">🩺 API Status Check</div>
    <div class="health-card">
        <div class="health-row">
            <button class="check-btn" type="button" id="checkBtn" onclick="checkApiHealth()">🔍 Test API Connection</button>
            <div class="health-status" id="healthStatus"></div>
        </div>
        <div class="health-meta" id="healthMeta"></div>
    </div>

    <form method="POST" action="/admin/update">

        <!-- API Settings -->
        <div class="section-label">🔌 Scrapingdog API</div>
        <div class="card">
            <div class="fields-grid">
                <div class="field-group">
                    <label class="fl" for="api_key">API Key</label>
                    <input class="fi" id="api_key" name="SCRAPINGDOG_API_KEY" type="text" value="{{ env.SCRAPINGDOG_API_KEY or '' }}" placeholder="Your Scrapingdog API Key">
                    <span class="hint">Get your key from scrapingdog.com</span>
                </div>
                <div class="field-group">
                    <label class="fl" for="api_url">API Base URL</label>
                    <input class="fi" id="api_url" name="SCRAPINGDOG_URL" type="text" value="{{ env.SCRAPINGDOG_URL or 'https://api.scrapingdog.com/youtube/search' }}" placeholder="https://api.scrapingdog.com/…">
                    <span class="hint">Change if the endpoint updates</span>
                </div>
            </div>
        </div>

        <!-- Gmail Settings -->
        <div class="section-label">📧 Gmail Sender</div>
        <div class="card">
            <div class="fields-grid">
                <div class="field-group">
                    <label class="fl" for="sender">Sender Email</label>
                    <input class="fi" id="sender" name="GMAIL_SENDER" type="email" value="{{ env.GMAIL_SENDER or '' }}" placeholder="sender@gmail.com">
                    <span class="hint">The Gmail account used to send reports</span>
                </div>
                <div class="field-group">
                    <label class="fl" for="app_pw">Gmail App Password</label>
                    <input class="fi" id="app_pw" name="GMAIL_APP_PASSWORD" type="password" value="{{ env.GMAIL_APP_PASSWORD or '' }}" placeholder="••••••••••••••••">
                    <span class="hint">Google Account → Security → App Passwords</span>
                </div>
                <div class="field-group">
                    <label class="fl" for="recipient">Default Recipient Email</label>
                    <input class="fi" id="recipient" name="GMAIL_RECIPIENT" type="email" value="{{ env.GMAIL_RECIPIENT or '' }}" placeholder="recipient@example.com">
                    <span class="hint">Used when no email is typed in the tool</span>
                </div>
                <div class="field-group">
                    <label class="fl" for="yt_key">YouTube API Key</label>
                    <input class="fi" id="yt_key" name="YOUTUBE_API_KEY" type="text" value="{{ env.YOUTUBE_API_KEY or '' }}" placeholder="Optional fallback key">
                    <span class="hint">Optional – kept for future fallback</span>
                </div>
            </div>
        </div>

        <!-- Schedule Times -->
        <div class="section-label">⏰ Automation Schedule</div>
        <div class="card">
            <p style="font-size:.82rem;color:var(--muted);margin-bottom:16px">Set the times (24-hr format) when the automation should run and send email reports. You can add up to 10 times per day.</p>
            <div class="times-wrap" id="timesWrap"></div>
            <div class="add-time-row">
                <input class="time-fi" type="time" id="newTimeInput" placeholder="HH:MM">
                <button type="button" class="add-time-btn" onclick="addTime()">+ Add Time</button>
            </div>
            <!-- Hidden field that carries the final comma-separated value -->
            <input type="hidden" name="SCHEDULE_TIMES" id="scheduleTimesHidden" value="{{ env.SCHEDULE_TIMES or '08:00,17:00,21:00' }}">
        </div>

        <button class="save-btn" type="submit">💾 Save All Settings</button>
    </form>
</main>
<script>
function checkApiHealth(){
    const btn=document.getElementById('checkBtn');
    const statusEl=document.getElementById('healthStatus');
    const metaEl=document.getElementById('healthMeta');
    btn.disabled=true;btn.textContent='Checking…';
    statusEl.className='health-status show warn';
    statusEl.innerHTML='⏳ Pinging Scrapingdog API…';
    metaEl.textContent='';
    fetch('/admin/api-health')
    .then(r=>r.json()).then(data=>{
        btn.disabled=false;btn.textContent='🔍 Test API Connection';
        if(data.status==='ok'){
            statusEl.className='health-status show ok';
            statusEl.innerHTML='✅ API is healthy — credentials valid';
        } else if(data.status==='no_key'){
            statusEl.className='health-status show warn';
            statusEl.innerHTML='⚠️ No API Key set — please add one below';
        } else if(data.status==='expired'){
            statusEl.className='health-status show bad';
            statusEl.innerHTML='❌ API Key expired or credits exhausted';
        } else if(data.status==='network'){
            statusEl.className='health-status show bad';
            statusEl.innerHTML='❌ Could not reach Scrapingdog (network error)';
        } else {
            statusEl.className='health-status show bad';
            statusEl.innerHTML='❌ API Error: '+data.detail;
        }
        if(data.detail)metaEl.textContent='Detail: '+data.detail;
    }).catch(()=>{
        btn.disabled=false;btn.textContent='🔍 Test API Connection';
        statusEl.className='health-status show bad';
        statusEl.innerHTML='❌ Could not reach admin endpoint';
    });
}

/* ── Schedule Times Editor ── */
let scheduleTimes = [];
function initTimes(){
    const hidden = document.getElementById('scheduleTimesHidden');
    scheduleTimes = hidden.value.split(',').map(s=>s.trim()).filter(s=>s);
    renderChips();
}
function renderChips(){
    const wrap = document.getElementById('timesWrap');
    document.getElementById('scheduleTimesHidden').value = scheduleTimes.join(',');
    wrap.innerHTML = '';
    scheduleTimes.forEach((t,i)=>{
        const chip = document.createElement('div');
        chip.className = 'time-chip';
        chip.innerHTML = `🕐 ${t} <button type="button" onclick="removeTime(${i})" title="Remove">✕</button>`;
        wrap.appendChild(chip);
    });
    if(scheduleTimes.length===0){
        wrap.innerHTML='<span style="color:var(--muted);font-size:.82rem">No times set. Add at least one.</span>';
    }
}
function addTime(){
    const input = document.getElementById('newTimeInput');
    const val = input.value.trim();
    if(!val){alert('Please pick a time first.');return;}
    if(scheduleTimes.includes(val)){alert('This time is already in the list.');return;}
    if(scheduleTimes.length>=10){alert('Maximum 10 scheduled times allowed.');return;}
    scheduleTimes.push(val);
    scheduleTimes.sort();
    input.value='';
    renderChips();
}
function removeTime(i){
    scheduleTimes.splice(i,1);
    renderChips();
}
document.addEventListener('DOMContentLoaded', initTimes);
</script>
</body></html>
"""


# ════════════════════════════════════════════════════════════
#  ROUTES
# ════════════════════════════════════════════════════════════

@app.route('/')
def index():
    return render_template_string(PUBLIC_HTML, default_keywords=DEFAULT_KEYWORDS_STR)


@app.route('/api/trigger', methods=['POST'])
def trigger_automation():
    from main import run_automation
    try:
        data = request.get_json() or {}
        custom_keywords = data.get('keywords', None)
        recipient_email = data.get('recipient_email', None)
        run_automation(keywords=custom_keywords, recipient_email=recipient_email)
        count  = len(custom_keywords) if custom_keywords else "default"
        target = recipient_email if recipient_email else "default inbox"
        return jsonify({"success": True, "message": f"Report sent to {target} for {count} topic(s)!"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─── Admin Login ───────────────────────────────────────────
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))

    error = success = prefill = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        prefill = email
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            error = "Invalid email or password. Please try again."

    return render_template_string(LOGIN_HTML, error=error, success=success, prefill=prefill)


# ─── Admin Dashboard ───────────────────────────────────────
@app.route('/admin/dashboard', methods=['GET'])
@login_required
def admin_dashboard():
    env = read_env()
    success = request.args.get('saved')
    error   = request.args.get('err')
    return render_template_string(ADMIN_HTML, env=env,
                                  success="Settings saved successfully!" if success else None,
                                  error=error)


# ─── Save Settings ─────────────────────────────────────────
@app.route('/admin/update', methods=['POST'])
@login_required
def admin_update():
    try:
        from main import reschedule_automation
        env = read_env()
        fields = ['SCRAPINGDOG_API_KEY', 'SCRAPINGDOG_URL', 'GMAIL_SENDER',
                  'GMAIL_APP_PASSWORD', 'GMAIL_RECIPIENT', 'YOUTUBE_API_KEY', 'SCHEDULE_TIMES']
        for f in fields:
            val = request.form.get(f, '').strip()
            if val:
                env[f] = val
        write_env(env)
        reload_config()
        reschedule_automation()
        return redirect(url_for('admin_dashboard') + '?saved=1')
    except Exception as e:
        return redirect(url_for('admin_dashboard') + f'?err={str(e)}')


# ─── API Health Check ───────────────────────────────────────
@app.route('/admin/api-health')
@login_required
def api_health():
    import requests as req_lib
    import importlib, config as cfg
    importlib.reload(cfg)  # ensure we read latest .env values

    api_key = cfg.SCRAPINGDOG_API_KEY
    api_url = getattr(cfg, 'SCRAPINGDOG_URL', 'https://api.scrapingdog.com/youtube/search')

    if not api_key:
        return jsonify({'status': 'no_key', 'detail': 'SCRAPINGDOG_API_KEY is not set in .env'})

    try:
        test_url = f"{api_url}?api_key={api_key}&search_query=AI&type=search"
        resp = req_lib.get(test_url, timeout=12)

        # Scrapingdog returns 200 with results on success
        if resp.status_code == 200:
            data = resp.json()
            # If results existing means the key is valid
            if 'video_results' in data or 'organic_results' in data or isinstance(data, list):
                return jsonify({'status': 'ok', 'detail': f'HTTP {resp.status_code} — results received'})
            # 200 but unexpected body (quota message, error msg in json)
            text = str(data)[:200]
            if any(w in text.lower() for w in ['quota', 'limit', 'expired', 'invalid', 'unauthorized']):
                return jsonify({'status': 'expired', 'detail': text})
            return jsonify({'status': 'ok', 'detail': f'HTTP {resp.status_code}'})

        elif resp.status_code in (401, 403):
            return jsonify({'status': 'expired', 'detail': f'HTTP {resp.status_code} — Unauthorized / Invalid API Key'})
        elif resp.status_code == 429:
            return jsonify({'status': 'expired', 'detail': 'HTTP 429 — Rate limit or credits exhausted'})
        else:
            return jsonify({'status': 'error', 'detail': f'HTTP {resp.status_code}: {resp.text[:200]}'})

    except req_lib.exceptions.ConnectionError:
        return jsonify({'status': 'network', 'detail': 'Could not connect to Scrapingdog servers'})
    except req_lib.exceptions.Timeout:
        return jsonify({'status': 'network', 'detail': 'Connection timed out after 12 seconds'})
    except Exception as e:
        return jsonify({'status': 'error', 'detail': str(e)})


# ─── Forgot Password ───────────────────────────────────────
@app.route('/admin/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    error = None
    revealed = None
    if request.method == 'POST':
        answer = request.form.get('answer', '').strip().lower()
        if answer == SECURITY_ANSWER:
            revealed = ADMIN_PASSWORD
        else:
            error = "Incorrect answer. Please try again."
    return render_template_string(FORGOT_HTML, question=SECURITY_QUESTION,
                                  error=error, revealed=revealed)


# ─── Logout ────────────────────────────────────────────────
@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))


# ════════════════════════════════════════════════════════════
def start_flask():
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

if __name__ == '__main__':
    print("Starting Web UI on http://localhost:5000")
    start_flask()
