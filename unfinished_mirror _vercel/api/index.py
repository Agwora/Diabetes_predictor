from flask import Flask, render_template, request, redirect, url_for, jsonify
import markdown
import frontmatter
import os
import json
import hashlib
from datetime import datetime, timedelta
import csv
from io import StringIO
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pymongo import MongoClient
from bson.objectid import ObjectId
from urllib.parse import urlparse

# Load environment variables for local testing
# On Vercel, these are set in the dashboard
load_dotenv()

app = Flask(__name__, 
            template_folder='../templates', 
            static_folder='../static')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

# Email configuration from environment variables
EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# MongoDB Connection
MONGO_URI = os.getenv('MONGO_URI')
if not MONGO_URI:
    raise Exception("MONGO_URI environment variable not set!")

# Create MongoDB client (connection pooling handled automatically by Vercel)
client = MongoClient(MONGO_URI)
db = client['unfinished_mirror_db']
comments_col = db['comments']
messages_col = db['messages']
analytics_col = db['analytics']

# Create indexes for better performance
comments_col.create_index([("article_slug", 1), ("date", -1)])
messages_col.create_index([("date", -1)])
analytics_col.create_index([("timestamp", -1)])
analytics_col.create_index([("page", 1)])

# Paths for static content (still on filesystem)
ARTICLES_DIR = '../articles'


@app.before_request
def track_visit_middleware():
    """Track every page visit except static files and analytics pages"""
    # Skip tracking for static files and analytics pages
    if request.endpoint and request.endpoint not in ['static', 'analytics_dashboard', 'export_analytics']:
        track_visit(
            page=request.path,
            ip=request.headers.get('X-Forwarded-For', request.remote_addr or 'unknown').split(',')[0],
            user_agent=request.headers.get('User-Agent', 'unknown'),
            referrer=request.headers.get('Referer', 'direct')
        )


def get_user_id_from_ip():
    """Generate a consistent 4-digit user ID based on IP"""
    ip = request.headers.get('X-Forwarded-For', request.remote_addr or '127.0.0.1').split(',')[0]
    hash_obj = hashlib.md5(ip.encode())
    user_id = int(hash_obj.hexdigest()[:4], 16) % 10000
    return f"User #{user_id:04d}"


def load_articles():
    """Load all markdown articles from the articles folder and subfolders"""
    articles = []
    articles_path = os.path.join(os.path.dirname(__file__), ARTICLES_DIR)
    
    if not os.path.exists(articles_path):
        os.makedirs(articles_path)
        return articles
    
    for root, dirs, files in os.walk(articles_path):
        for filename in files:
            if filename.endswith('.md'):
                filepath = os.path.join(root, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    post = frontmatter.load(f)
                    
                    if 'path' in post:
                        path = post['path']
                    elif 'through-the-glass' in filepath:
                        path = 'through'
                    else:
                        path = 'inside'
                    
                    content_html = markdown.markdown(post.content, extensions=['fenced_code', 'codehilite'])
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
    
    articles.sort(key=lambda x: x['date'], reverse=True)
    return articles


def load_article(slug):
    """Load a single article by slug"""
    articles_path = os.path.join(os.path.dirname(__file__), ARTICLES_DIR)
    filepath = os.path.join(articles_path, f'{slug}.md')
    
    if not os.path.exists(filepath):
        filepath = os.path.join(articles_path, 'through-the-glass', f'{slug}.md')
    
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r', encoding='utf-8') as f:
        post = frontmatter.load(f)
        content_html = markdown.markdown(post.content, extensions=['fenced_code', 'codehilite'])
        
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
    """Load comments for a specific article from MongoDB"""
    comments = list(comments_col.find(
        {'article_slug': article_slug},
        {'_id': 0, 'user_id': 1, 'comment': 1, 'date': 1}
    ).sort('date', 1))
    return comments


def save_comment(article_slug, user_id, comment_text):
    """Save a comment to MongoDB"""
    comments_col.insert_one({
        'article_slug': article_slug,
        'user_id': user_id,
        'comment': comment_text,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M')
    })


def track_visit(page, ip, user_agent, referrer):
    """Track a page visit to MongoDB"""
    analytics_col.insert_one({
        'page': page,
        'ip': ip,
        'user_agent': user_agent,
        'referrer': referrer,
        'timestamp': datetime.now().isoformat()
    })


def get_referrer_stats():
    """Get referrer statistics from MongoDB"""
    pipeline = [
        {'$group': {
            '_id': {
                '$cond': [
                    {'$eq': ['$referrer', '']}, 'Direct',
                    {'$cond': [
                        {'$regexMatch': {'input': '$referrer', 'regex': 'google', 'options': 'i'}},
                        'Google',
                        {'$cond': [
                            {'$regexMatch': {'input': '$referrer', 'regex': 'twitter|x.com', 'options': 'i'}},
                            'Twitter/X',
                            {'$cond': [
                                {'$regexMatch': {'input': '$referrer', 'regex': 'facebook', 'options': 'i'}},
                                'Facebook',
                                {'$cond': [
                                    {'$regexMatch': {'input': '$referrer', 'regex': 'reddit', 'options': 'i'}},
                                    'Reddit',
                                    {'$ifNull': ['$referrer', 'Direct']}
                                ]}
                            ]}
                        ]}
                    ]}
                ]
            },
            'count': {'$sum': 1}
        }},
        {'$sort': {'count': -1}}
    ]
    
    results = list(analytics_col.aggregate(pipeline))
    return [{'name': r['_id'], 'count': r['count']} for r in results]


def get_analytics_stats():
    """Get analytics statistics from MongoDB"""
    # Total visits
    total_visits = analytics_col.count_documents({})
    
    # Unique visitors
    unique_visitors = len(analytics_col.distinct('ip'))
    
    # Today's visits
    today = datetime.now().strftime('%Y-%m-%d')
    today_visits = analytics_col.count_documents({
        'timestamp': {'$regex': f'^{today}'}
    })
    
    # Last 7 days
    seven_days_ago = datetime.now() - timedelta(days=7)
    last_7_days_pipeline = [
        {'$match': {'timestamp': {'$gte': seven_days_ago.isoformat()}}},
        {'$group': {
            '_id': {'$substr': ['$timestamp', 0, 10]},
            'count': {'$sum': 1}
        }},
        {'$sort': {'_id': -1}}
    ]
    last_7_days_list = [{'date': r['_id'], 'count': r['count']} for r in analytics_col.aggregate(last_7_days_pipeline)]
    
    # Top pages
    top_pages_pipeline = [
        {'$group': {'_id': '$page', 'views': {'$sum': 1}}},
        {'$sort': {'views': -1}},
        {'$limit': 10}
    ]
    top_pages = [{'page': r['_id'], 'views': r['views']} for r in analytics_col.aggregate(top_pages_pipeline)]
    
    # Recent visits
    recent = list(analytics_col.find({}, {'_id': 0}).sort('timestamp', -1).limit(20))
    
    # Average daily (last 7 days)
    if last_7_days_list:
        total_last_7 = sum(day['count'] for day in last_7_days_list)
        avg_daily = round(total_last_7 / len(last_7_days_list), 1)
    else:
        avg_daily = 0
    
    # Referrer stats
    referrer_stats = get_referrer_stats()
    
    return {
        'total_visits': total_visits,
        'unique_visitors': unique_visitors,
        'today_visits': today_visits,
        'last_7_days': last_7_days_list,
        'top_pages': top_pages,
        'recent': recent,
        'referrer_stats': referrer_stats,
        'avg_daily': avg_daily
    }


def send_email_via_smtp(name, email, message):
    """Send email using SMTP with app password"""
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = EMAIL_ADDRESS
        msg['Subject'] = f"📬 New Contact Message from {name} - Unfinished Mirror"
        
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
        
        msg.attach(MIMEText(html_body, 'html'))
        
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
    articles = load_articles()
    return render_template('home.html', articles=articles)


@app.route('/article/<slug>')
def article(slug):
    article_data = load_article(slug)
    if not article_data:
        return redirect(url_for('home'))
    
    comments = load_comments(slug)
    user_id = get_user_id_from_ip()
    
    return render_template('article.html', article=article_data, comments=comments, user_id=user_id)


@app.route('/comment/<slug>', methods=['POST'])
def add_comment(slug):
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
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        
        if not name or not email or not message:
            return render_template('contact.html', success=False, error="Please fill in all fields.")
        
        # Save to MongoDB instead of JSON
        messages_col.insert_one({
            'name': name,
            'email': email,
            'message': message,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
        # Optional: Send email notification
        send_email_via_smtp(name, email, message)
        
        return render_template('contact.html', success=True)
    
    return render_template('contact.html', success=False)


@app.route('/view-messages')
def view_messages():
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied. Add ?password=brayo2884 to the URL", 401
    
    # Load from MongoDB
    messages = list(messages_col.find({}, {'_id': 0}).sort('date', -1))
    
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
    
    for msg in messages:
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
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied. wrong password", 401
    
    stats = get_analytics_stats()
    return render_template('analytics.html', stats=stats)


@app.route('/export-analytics')
def export_analytics():
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied", 401
    
    visits = list(analytics_col.find({}, {'_id': 0}))
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Page', 'IP', 'User Agent', 'Referrer', 'Timestamp'])
    
    for v in visits:
        writer.writerow([v['page'], v['ip'], v['user_agent'], v['referrer'], v['timestamp']])
    
    response = output.getvalue()
    return response, 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=analytics.csv'}


@app.route('/clear-analytics')
def clear_analytics():
    password = request.args.get('password', '')
    if password != 'brayo2884':
        return "Access denied", 401
    
    analytics_col.delete_many({})
    return redirect(url_for('analytics_dashboard', password='brayo2884'))


@app.route('/sitemap.xml')
def sitemap():
    articles = load_articles()
    
    # Update this to your Vercel URL after deployment!
    BASE_URL = "https://your-vercel-app.vercel.app"
    
    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap_xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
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
    robots_content = """User-agent: *
Allow: /

# Disallow analytics dashboard
Disallow: /analytics

# Sitemap location - Update this after deployment!
Sitemap: https://your-vercel-app.vercel.app/sitemap.xml
"""
    return robots_content, 200, {'Content-Type': 'text/plain'}


# This is required for Vercel serverless deployment
app = app