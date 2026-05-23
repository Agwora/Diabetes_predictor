from flask import Flask, render_template, request, redirect, url_for, jsonify
import markdown
import frontmatter
import os
import json
import hashlib
from datetime import datetime
import csv
from io import StringIO
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'unfinished-mirror-secret-key'

# Email configuration from .env file
EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


@app.before_request
def track_visit_middleware():
    """Track every page visit except static files and analytics page"""
    # Skip tracking for static files and analytics pages
    if request.endpoint and request.endpoint not in ['static', 'analytics_dashboard', 'export_analytics']:
        track_visit(
            page=request.path,
            ip=request.remote_addr,
            user_agent=request.headers.get('User-Agent', 'unknown'),
            referrer=request.headers.get('Referer', 'direct')
        )


# Paths
ARTICLES_DIR = 'articles'
COMMENTS_FILE = 'comments.json'
ANALYTICS_FILE = 'analytics.json'


# Initialize comments file if it doesn't exist or is invalid
def init_comments_file():
    """Initialize comments.json if it doesn't exist or is invalid"""
    if not os.path.exists(COMMENTS_FILE):
        with open(COMMENTS_FILE, 'w') as f:
            json.dump({}, f)
    else:
        try:
            with open(COMMENTS_FILE, 'r') as f:
                json.load(f)
        except json.JSONDecodeError:
            with open(COMMENTS_FILE, 'w') as f:
                json.dump({}, f)


init_comments_file()


def get_user_id_from_ip():
    """Generate a consistent 4-digit user ID based on IP (fallback to random)"""
    if request.headers.get('X-Forwarded-For'):
        ip = request.headers.get('X-Forwarded-For').split(',')[0]
    else:
        ip = request.remote_addr or '127.0.0.1'
    
    hash_obj = hashlib.md5(ip.encode())
    user_id = int(hash_obj.hexdigest()[:4], 16) % 10000
    return f"User #{user_id:04d}"


def load_articles():
    """Load all markdown articles from the articles folder and subfolders"""
    articles = []
    
    if not os.path.exists(ARTICLES_DIR):
        os.makedirs(ARTICLES_DIR)
        return articles
    
    # Walk through all files and subfolders
    for root, dirs, files in os.walk(ARTICLES_DIR):
        for filename in files:
            if filename.endswith('.md'):
                filepath = os.path.join(root, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    post = frontmatter.load(f)
                    
                    # Determine path (inside or through)
                    if 'path' in post:
                        path = post['path']
                    elif 'through-the-glass' in filepath:
                        path = 'through'
                    else:
                        path = 'inside'
                    
                    # Convert markdown content to HTML
                    content_html = markdown.markdown(post.content, extensions=['fenced_code', 'codehilite'])
                    # Generate excerpt (first 160 characters of plain text)
                    plain_text = post.content[:200].replace('\n', ' ')
                    excerpt = plain_text[:160] + '...' if len(plain_text) > 160 else plain_text
                    
                    articles.append({
                        'slug': filename.replace('.md', ''),
                        'title': post.get('title', 'Untitled'),
                        'subtitle': post.get('subtitle', ''),
                        'date': post.get('date', datetime.now().strftime('%Y-%m-%d')),
                        'author': post.get('author', 'The Mirror'),
                        'path': path,
                        'image': post.get('image', ''),
                        'content': content_html,
                        'excerpt': excerpt
                    })
    
    # Sort by date (newest first)
    articles.sort(key=lambda x: x['date'], reverse=True)
    return articles


def load_article(slug):
    """Load a single article by slug (searches in root and subfolders)"""
    # Search in main articles folder
    filepath = os.path.join(ARTICLES_DIR, f'{slug}.md')
    
    # Search in through-the-glass subfolder if not found
    if not os.path.exists(filepath):
        filepath = os.path.join(ARTICLES_DIR, 'through-the-glass', f'{slug}.md')
    
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r', encoding='utf-8') as f:
        post = frontmatter.load(f)
        content_html = markdown.markdown(post.content, extensions=['fenced_code', 'codehilite'])
        
        # Determine path
        if 'path' in post:
            path = post['path']
        elif 'through-the-glass' in filepath:
            path = 'through'
        else:
            path = 'inside'
        
        return {
            'slug': slug,
            'title': post.get('title', 'Untitled'),
            'subtitle': post.get('subtitle', ''),
            'date': post.get('date', datetime.now().strftime('%Y-%m-%d')),
            'author': post.get('author', 'The Mirror'),
            'path': path,
            'image': post.get('image', ''),
            'featured_image': post.get('featured_image', ''),
            'content': content_html
        }


def load_comments(article_slug):
    """Load comments for a specific article"""
    try:
        with open(COMMENTS_FILE, 'r') as f:
            all_comments = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        init_comments_file()
        all_comments = {}
    return all_comments.get(article_slug, [])


def save_comment(article_slug, user_id, comment_text):
    """Save a comment for an article"""
    try:
        with open(COMMENTS_FILE, 'r') as f:
            all_comments = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        all_comments = {}
    
    if article_slug not in all_comments:
        all_comments[article_slug] = []
    
    all_comments[article_slug].append({
        'user_id': user_id,
        'comment': comment_text,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M')
    })
    
    with open(COMMENTS_FILE, 'w') as f:
        json.dump(all_comments, f, indent=2)


def init_analytics_file():
    """Initialize analytics.json if it doesn't exist"""
    if not os.path.exists(ANALYTICS_FILE):
        with open(ANALYTICS_FILE, 'w') as f:
            json.dump([], f)


def track_visit(page, ip, user_agent, referrer):
    """Track a page visit to JSON file"""
    init_analytics_file()
    
    with open(ANALYTICS_FILE, 'r') as f:
        visits = json.load(f)
    
    visits.append({
        'page': page,
        'ip': ip,
        'user_agent': user_agent,
        'referrer': referrer,
        'timestamp': datetime.now().isoformat()
    })
    
    with open(ANALYTICS_FILE, 'w') as f:
        json.dump(visits, f, indent=2)


def get_referrer_stats(visits):
    """Get referrer statistics from visits"""
    referrer_counts = {}
    for v in visits:
        referrer = v.get('referrer', 'direct')
        if referrer == '' or referrer == 'direct':
            referrer = 'Direct'
        elif 'google' in referrer.lower():
            referrer = 'Google'
        elif 'twitter' in referrer.lower() or 'x.com' in referrer.lower():
            referrer = 'Twitter/X'
        elif 'facebook' in referrer.lower():
            referrer = 'Facebook'
        elif 'reddit' in referrer.lower():
            referrer = 'Reddit'
        else:
            # Keep domain only
            try:
                from urllib.parse import urlparse
                parsed = urlparse(referrer)
                referrer = parsed.netloc if parsed.netloc else referrer[:40]
            except:
                referrer = referrer[:40]
        
        referrer_counts[referrer] = referrer_counts.get(referrer, 0) + 1
    
    return [{'name': k, 'count': v} for k, v in sorted(referrer_counts.items(), key=lambda x: x[1], reverse=True)]


def get_analytics_stats():
    """Get analytics statistics from JSON file"""
    init_analytics_file()
    
    with open(ANALYTICS_FILE, 'r') as f:
        visits = json.load(f)
    
    # Total visits
    total_visits = len(visits)
    
    # Unique visitors (by IP)
    unique_ips = set()
    for v in visits:
        unique_ips.add(v['ip'])
    unique_visitors = len(unique_ips)
    
    # Today's visits
    today = datetime.now().strftime('%Y-%m-%d')
    today_visits = 0
    for v in visits:
        if v['timestamp'].startswith(today):
            today_visits += 1
    
    # Last 7 days
    from datetime import timedelta
    seven_days_ago = datetime.now() - timedelta(days=7)
    last_7_days = {}
    
    for v in visits:
        visit_date = datetime.fromisoformat(v['timestamp']).strftime('%Y-%m-%d')
        if datetime.fromisoformat(v['timestamp']) >= seven_days_ago:
            last_7_days[visit_date] = last_7_days.get(visit_date, 0) + 1
    
    # Sort by date
    last_7_days_list = [{'date': k, 'count': v} for k, v in sorted(last_7_days.items(), reverse=True)]
    
    # Top pages
    page_counts = {}
    for v in visits:
        page_counts[v['page']] = page_counts.get(v['page'], 0) + 1
    top_pages = [{'page': k, 'views': v} for k, v in sorted(page_counts.items(), key=lambda x: x[1], reverse=True)[:10]]
    
    # Recent visits
    recent = visits[-20:][::-1]  # Last 20, newest first
    
    if last_7_days_list:
        total_last_7 = sum(day['count'] for day in last_7_days_list)
        avg_daily = round(total_last_7 / len(last_7_days_list), 1)
    else:
        avg_daily = 0
        
    return {
        'total_visits': total_visits,
        'unique_visitors': unique_visitors,
        'today_visits': today_visits,
        'last_7_days': last_7_days_list,
        'top_pages': top_pages,
        'recent': recent,
        'referrer_stats': get_referrer_stats(visits),
        'avg_daily': avg_daily
    }


def send_email_via_smtp(name, email, message):
    """
    Send email using SMTP with app password
    Returns True if successful, False otherwise
    """
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = EMAIL_ADDRESS  # Send to yourself
        msg['Subject'] = f"📬 New Contact Message from {name} - Unfinished Mirror"
        
        # Create HTML email body
        html_body = f"""
        <html>
        <body style="font-family: 'Inter', sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background: #f9f9f9;">
            <div style="background: white; border-radius: 12px; padding: 25px; box-shadow: 0 2px 10px rgba(0,0,0,0.05);">
                <h2 style="color: #4a9b9b; margin-bottom: 20px;">🪞 New Message from the Mirror</h2>
                
                <div style="margin-bottom: 20px;">
                    <p style="color: #666; font-size: 0.85rem; margin-bottom: 5px;"><strong>From:</strong></p>
                    <p style="color: #222; font-size: 1rem; margin: 0;">{name}</p>
                </div>
                
                <div style="margin-bottom: 20px;">
                    <p style="color: #666; font-size: 0.85rem; margin-bottom: 5px;"><strong>Email:</strong></p>
                    <p style="color: #222; font-size: 1rem; margin: 0;">
                        <a href="mailto:{email}" style="color: #4a9b9b; text-decoration: none;">{email}</a>
                    </p>
                </div>
                
                <div style="margin-bottom: 20px;">
                    <p style="color: #666; font-size: 0.85rem; margin-bottom: 5px;"><strong>Time:</strong></p>
                    <p style="color: #222; font-size: 0.9rem; margin: 0;">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div style="background: #f8f9fa; border-radius: 8px; padding: 15px; margin-top: 20px;">
                    <p style="color: #666; font-size: 0.85rem; margin-bottom: 8px;"><strong>Message:</strong></p>
                    <p style="color: #222; font-size: 0.95rem; line-height: 1.5; margin: 0;">{message.replace(chr(10), '<br>')}</p>
                </div>
                
                <hr style="border: none; border-top: 1px solid #e0e0e0; margin: 20px 0;">
                
                <p style="color: #888; font-size: 0.75rem; text-align: center;">
                    This message was sent from your Unfinished Mirror contact form.
                </p>
            </div>
        </body>
        </html>
        """
        
        # Attach HTML body
        msg.attach(MIMEText(html_body, 'html'))
        
        # Connect to Gmail SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        
        return True
        
    except Exception as e:
        print(f"Email sending failed: {e}")
        return False


@app.route('/')
def home():
    """Home page with article list"""
    articles = load_articles()
    return render_template('home.html', articles=articles)


@app.route('/article/<slug>')
def article(slug):
    """Individual article page"""
    article_data = load_article(slug)
    if not article_data:
        return redirect(url_for('home'))
    
    comments = load_comments(slug)
    user_id = get_user_id_from_ip()
    
    return render_template('article.html', article=article_data, comments=comments, user_id=user_id)


@app.route('/comment/<slug>', methods=['POST'])
def add_comment(slug):
    """Add a comment to an article"""
    comment_text = request.form.get('comment')
    if comment_text and comment_text.strip():
        user_id = get_user_id_from_ip()
        save_comment(slug, user_id, comment_text.strip())
    
    return redirect(url_for('article', slug=slug))


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page — saves messages locally for manual review"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        
        # Validate input
        if not name or not email or not message:
            return render_template('contact.html', success=False, error="Please fill in all fields.")
        
        # Save message to JSON file
        messages_file = 'messages.json'
        new_message = {
            'id': datetime.now().strftime('%Y%m%d%H%M%S'),
            'name': name,
            'email': email,
            'message': message,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if os.path.exists(messages_file):
            with open(messages_file, 'r') as f:
                messages = json.load(f)
        else:
            messages = []
        
        messages.append(new_message)
        
        with open(messages_file, 'w') as f:
            json.dump(messages, f, indent=2)
        
        return render_template('contact.html', success=True)
    
    return render_template('contact.html', success=False)


    
@app.route('/view-messages')
def view_messages():
    """View all contact messages (password protected)"""
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied. Add ?password=brayo2884 to the URL", 401
    
    messages_file = 'messages.json'
    if os.path.exists(messages_file):
        with open(messages_file, 'r') as f:
            messages = json.load(f)
    else:
        messages = []
    
    # Build HTML without using .format()
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Messages — Unfinished Mirror</title>
        <style>
            body { font-family: monospace; max-width: 800px; margin: 2rem auto; padding: 1rem; }
            h1 { color: #4a9b9b; }
            .message { border: 1px solid #ddd; margin: 1rem 0; padding: 1rem; border-radius: 8px; background: #f9f9f9; }
            .message-header { font-weight: bold; color: #4a9b9b; margin-bottom: 0.5rem; }
            .message-date { color: #888; font-size: 0.8rem; }
            .message-content { margin-top: 0.5rem; white-space: pre-wrap; }
            hr { margin: 2rem 0; }
        </style>
    </head>
    <body>
        <h1>📬 Contact Messages</h1>
        <p>Total messages: <strong>""" + str(len(messages)) + """</strong></p>
        <hr>
    """
    
    for msg in reversed(messages):  # Show newest first
        html += f"""
        <div class="message">
            <div class="message-header">
                {msg['name']} ({msg['email']})
            </div>
            <div class="message-date">
                {msg['date']}
            </div>
            <div class="message-content">
                {msg['message'].replace(chr(10), '<br>')}
            </div>
        </div>
        """
    
    html += """
    </body>
    </html>
    """
    
    return html
     
@app.route('/analytics')
def analytics_dashboard():
    """Password-protected analytics dashboard"""
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied. wrong password", 401
    
    stats = get_analytics_stats()
    return render_template('analytics.html', stats=stats)


@app.route('/export-analytics')
def export_analytics():
    """Export analytics data to CSV"""
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied", 401
    
    init_analytics_file()
    with open(ANALYTICS_FILE, 'r') as f:
        visits = json.load(f)
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Page', 'IP', 'User Agent', 'Referrer', 'Timestamp'])
    
    for v in visits:
        writer.writerow([v['page'], v['ip'], v['user_agent'], v['referrer'], v['timestamp']])
    
    response = output.getvalue()
    return response, 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=analytics.csv'}


@app.route('/clear-analytics')
def clear_analytics():
    """Clear all analytics data (password protected)"""
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied", 401
    
    with open(ANALYTICS_FILE, 'w') as f:
        json.dump([], f)
    
    return redirect(url_for('analytics_dashboard', password='brayo2884'))

@app.route('/sitemap.xml')
def sitemap():
    """Generate sitemap dynamically"""
    from datetime import datetime
    
    articles = load_articles()
    
    # Your Render app URL - CHANGE THIS
    BASE_URL = "https://unfinished_mirrors.onrender.com"
    
    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap_xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    # Static pages
    static_pages = [
        {'loc': '/', 'priority': '1.0'},
        {'loc': '/about', 'priority': '0.8'},
        {'loc': '/contact', 'priority': '0.7'}
    ]
    
    for page in static_pages:
        sitemap_xml += f"""
    <url>
        <loc>{BASE_URL}{page['loc']}</loc>
        <lastmod>{datetime.now().strftime('%Y-%m-%d')}</lastmod>
        <priority>{page['priority']}</priority>
    </url>"""
    
    # Articles
    for article in articles:
        sitemap_xml += f"""
    <url>
        <loc>{BASE_URL}/article/{article['slug']}</loc>
        <lastmod>{article['date']}</lastmod>
        <priority>0.8</priority>
    </url>"""
    
    sitemap_xml += '\n</urlset>'
    
    return sitemap_xml, 200, {'Content-Type': 'application/xml'}
@app.route('/robots.txt')
def robots():
    """Serve a simple robots.txt."""
    robots_content = """User-agent: *
Allow: /

# Disallow analytics dashboard
Disallow: /analytics

# Sitemap location - Very important for SEO!
Sitemap: https://unfinished_mirrors.onrender.com/sitemap.xml
"""
    return robots_content, 200, {'Content-Type': 'text/plain'}
if __name__ == '__main__':
    app.run(debug=True)