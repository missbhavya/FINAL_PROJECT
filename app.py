import os
import json
import re
import secrets
from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

# ==========================================
# CONFIGURATION
# ==========================================
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # Generate a random secret key for sessions
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')

# ==========================================
# JSON DATABASE HANDLER
# ==========================================
class JsonDB:
    FILES = {
        'users': 'users.json',
        'movies': 'movies.json',
        'watch_history': 'watch_history.json',
        'user_preferences': 'user_preferences.json'
    }

    @staticmethod
    def init_db():
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        
        for key, filename in JsonDB.FILES.items():
            path = os.path.join(DATA_DIR, filename)
            if not os.path.exists(path):
                with open(path, 'w') as f:
                    json.dump([], f)
        
        if not JsonDB.get('movies'):
            JsonDB.populate_movies()

    @staticmethod
    def get(table):
        path = os.path.join(DATA_DIR, JsonDB.FILES[table])
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    @staticmethod
    def save(table, data):
        path = os.path.join(DATA_DIR, JsonDB.FILES[table])
        with open(path, 'w') as f:
            json.dump(data, f, indent=4)

    @staticmethod
    def next_id(table):
        data = JsonDB.get(table)
        if not data:
            return 1
        return max(item['id'] for item in data) + 1

    @staticmethod
    def populate_movies():
        movies = [
            {
                'title': 'Spider Verse',
                'description': 'Animated multiverse superhero adventure.',
                'video_url': 'https://www.youtube.com/embed/LXCaGFnbHfY',
                'image': '/static/image/spiderverse.jpeg',
                'backdrop': '/static/image/spiderverse.jpeg',
                'rating': 8.5, 'year': 2023, 'duration': '2m',
                'genres': ['animation', 'action'],
                'director': 'Soni'
            },
            {
                'title': 'Inside Out',
                'description': 'A young girls emotions guide her through life-changing experiences.',
                'video_url': 'https://www.youtube.com/embed/6_AVROEGlfE',
                'image': '/static/image/insideout.jpeg',
                'backdrop': '/static/image/insideout.jpeg',
                'rating': 8.2,
                'year': 2015,
                'duration': '2m Trailer',
                'genres': ['animation', 'family', 'comedy'],
                'director': 'Pete Docter'
            },
            {
                'title': 'Wednesday',
                'description': 'Wednesday Addams investigates supernatural mysteries at Nevermore Academy.',
                'video_url': 'https://www.youtube.com/embed/Di310WS8zLk',
                'image': '/static/image/wednesday.jpeg',
                'backdrop': '/static/image/wednesday.jpeg',
                'rating': 8.1,
                'year': 2022,
                'duration': '2m Trailer',
                'genres': ['mystery', 'comedy', 'fantasy'],
                'director': 'Tim Burton'
            },
            {
                'title': 'Interstellar',
                'description': 'A team of explorers travel through a wormhole in space to save humanity.',
                'video_url': 'https://www.youtube.com/embed/zSWdZVtXT7E',
                'image': '/static/image/Interstellar.jpeg',
                'backdrop': '/static/image/Interstellar.jpeg',
                'rating': 8.9,
                'year': 2014,
                'duration': '2m Trailer',
                'genres': ['sci-fi', 'drama', 'adventure'],
                'director': 'Christopher Nolan'
            },
            {
                'description': 'The Avengers reunite to reverse the destruction caused by Thanos.',
                'video_url': 'https://www.youtube.com/embed/LPhqL4DqzBg',
                'title': 'Avengers: Endgame',
                'image': '/static/image/Avengers_Endgame.jpeg',
                'backdrop': '/static/image/Avengers_Endgame.jpeg',
                'rating': 8.4,
                'year': 2019,
                'duration': '2m Trailer',
                'genres': ['action', 'sci-fi', 'adventure'],
                'director': 'Russo Brothers'
            },
            {
                'title': 'Stranger Things',
                'description': 'A group of kids uncover supernatural mysteries in their small town.',
                'video_url': 'https://www.youtube.com/embed/8ut8l5UMeFg',
                'image': '/static/image/stranger_things.jpeg',
                'backdrop': '/static/image/stranger_things.jpeg',
                'rating': 8.7,
                'year': 2016,
                'duration': '2m Trailer',
                'genres': ['sci-fi', 'thriller', 'drama'],
                'director': 'Duffer Brothers'
            },
            {
                'title': 'Spring',
                'description': 'A shepherd girl and her dog face ancient spirits in a mysterious cave.',
                'video_url': 'https://www.youtube.com/embed/Bk_D3Oab75E',
                'image': 'https://images.unsplash.com/photo-1509281373149-e957c6296406?w=400&h=600&fit=crop',
                'backdrop': 'https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=1200&h=600&fit=crop',
                'rating': 8.6, 'year': 2019, 'duration': '8m',
                'genres': ['animation', 'drama', 'fantasy'],
                'director': 'Andreas Goralczyk'
            },
            {
                'title': 'Hero',
                'description': 'A young hero embarks on an epic journey to save their kingdom.',
                'video_url': 'https://www.youtube.com/embed/LPhqL4DqzBg',
                'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=400&h=600&fit=crop',
                'backdrop': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=1200&h=600&fit=crop',
                'rating': 8.1, 'year': 2018, 'duration': '6m',
                'genres': ['action', 'animation', 'fantasy'],
                'director': 'Hjalti Hjalmarsson'
            },
            {
                'title': 'Glass Half',
                'description': 'A story about optimism and pessimism through two different perspectives.',
                'video_url': 'https://www.youtube.com/embed/LPhqL4DqzBg',
                'image': 'https://images.unsplash.com/photo-1635805737707-575885ab0820?w=400&h=600&fit=crop',
                'backdrop': 'https://images.unsplash.com/photo-1608889476561-6242cfdbf622?w=1200&h=600&fit=crop',
                'rating': 7.8, 'year': 2015, 'duration': '5m',
                'genres': ['comedy', 'animation'],
                'director': 'Simon Wittber'
            },
            {
                'title': 'Neon Horizon',
                'description': 'A hacker in a cyberpunk city discovers a conspiracy threatening humanity.',
                'video_url': 'https://www.youtube.com/embed/zSWdZVtXT7E',
                'image': 'https://images.unsplash.com/photo-1563089145-599997674d42?w=400&h=600&fit=crop',
                'backdrop': 'https://images.unsplash.com/photo-1515634928627-2a4e0dae3ddf?w=1200&h=600&fit=crop',
                'rating': 8.3, 'year': 2023, 'duration': '45m',
                'genres': ['sci-fi', 'action', 'thriller'],
                'director': 'Maya Chen'
            },
            {
                'title' : 'The Last Forest',
                'description': 'A documentary exploring the last remaining ancient forests and their hidden ecosystems.',
                'video_url': 'https://www.youtube.com/embed/Di310WS8zLk',
                'image': 'https://images.unsplash.com/photo-1448375240586-882707db888b?w=400&h=600&fit=crop',
                'backdrop': 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1200&h=600&fit=crop',
                'rating': 9.1, 'year': 2022, 'duration': '1h 32m',
                'genres': ['documentary', 'nature'],
                'director': 'Erik Johansson'
            },
            {
                'title': 'Midnight Runner',
                'description': 'A former racer returns to the underground circuit to save his family.',
                'video_url': 'https://www.youtube.com/embed/zSWdZVtXT7E',
                'image': '/static/image/insideout.jpeg',
                'backdrop': '/static/image/insideout.jpeg',
                'rating': 7.6, 'year': 2021, 'duration': '1h 58m',
                'genres': ['action', 'thriller', 'drama'],
                'director': 'Marcus Webb'
            }
        ]
        
        data = []
        for idx, movie in enumerate(movies):
            data.append({'id': idx + 1, **movie})
        JsonDB.save('movies', data)

# ==========================================
# RECOMMENDATION ENGINE
# ==========================================
class RecommendationEngine:
    def record_view(self, user_id, movie_id, progress=0, completed=False):
        history = JsonDB.get('watch_history')
        movies = JsonDB.get('movies')
        prefs = JsonDB.get('user_preferences')
        
        # Update History
        found = False
        for h in history:
            if h['user_id'] == user_id and h['movie_id'] == movie_id:
                h['progress'] = progress
                h['completed'] = completed
                h['watched_at'] = datetime.now().isoformat()
                found = True
                break
        
        if not found:
            history.append({
                'user_id': user_id,
                'movie_id': movie_id,
                'progress': progress,
                'completed': completed,
                'watched_at': datetime.now().isoformat()
            })
        JsonDB.save('watch_history', history)
        
        # Update Preferences
        movie = next((m for m in movies if m['id'] == movie_id), None)
        if movie and 'genres' in movie:
            weight = 3 if completed else 1
            for genre in movie['genres']:
                pref_found = False
                for p in prefs:
                    if p['user_id'] == user_id and p['genre'] == genre:
                        p['weight'] += weight
                        pref_found = True
                        break
                if not pref_found:
                    prefs.append({'user_id': user_id, 'genre': genre, 'weight': weight})
        JsonDB.save('user_preferences', prefs)

    def get_recommendations(self, user_id, limit=12):
        import random
        movies = JsonDB.get('movies')
        prefs = JsonDB.get('user_preferences')
        history = JsonDB.get('watch_history')
        
        user_prefs = {p['genre']: p['weight'] for p in prefs if p['user_id'] == user_id}
        watched_ids = {h['movie_id'] for h in history if h['user_id'] == user_id}
        
        scored = []
        for m in movies:
            if m['id'] in watched_ids:
                continue
            
            score = 0
            reason = "Trending now"
            if 'genres' in m:
                for g in m['genres']:
                    if g in user_prefs:
                        score += user_prefs[g] * 10
                        reason = f"Because you like {g}"
            
            score += m.get('rating', 5) * 3
            score += random.randint(0, 15) # Random factor
            
            m['score'] = score
            m['reason'] = reason
            scored.append(m)
            
        scored.sort(key=lambda x: x['score'], reverse=True)
        return scored[:limit]

    def get_similar(self, movie_id, limit=10):
        movies = JsonDB.get('movies')
        source = next((m for m in movies if m['id'] == movie_id), None)
        if not source: return []
        
        scored = []
        for m in movies:
            if m['id'] == movie_id: continue
            similarity = 0
            if 'genres' in m and 'genres' in source:
                for g in m['genres']:
                    if g in source['genres']:
                        similarity += 30
            similarity += (10 - abs(source.get('rating', 5) - m.get('rating', 5))) * 2
            if m.get('director') == source.get('director'):
                similarity += 20
            m['similarity'] = similarity
            scored.append(m)
        
        scored.sort(key=lambda x: x['similarity'], reverse=True)
        return scored[:limit]

    def get_history(self, user_id, limit=10):
        history = JsonDB.get('watch_history')
        movies = JsonDB.get('movies')
        
        user_history = [h for h in history if h['user_id'] == user_id]
        user_history.sort(key=lambda x: x['watched_at'], reverse=True)
        
        result = []
        for h in user_history[:limit]:
            movie = next((m for m in movies if m['id'] == h['movie_id']), None)
            if movie:
                result.append({**movie, 'progress': h['progress'], 'completed': h['completed']})
        return result

    def search(self, query):
        movies = JsonDB.get('movies')
        q = query.lower()
        return [m for m in movies if q in m['title'].lower() or q in m.get('description', '').lower()][:20]

engine = RecommendationEngine()

# ==========================================
# ROUTES
# ==========================================
@app.route('/')
def index():
    user = None
    if 'user_id' in session:
        users = JsonDB.get('users')
        user = next((u for u in users if u['id'] == session['user_id']), None)
    return render_template_string(HTML_TEMPLATE, user=user)

@app.route('/api/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    users = JsonDB.get('users')
    user = next((u for u in users if u['username'] == username or u['email'] == username), None)
    
    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Invalid credentials'})

@app.route('/api/register', methods=['POST'])
def register():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    
    users = JsonDB.get('users')
    if any(u['username'] == username or u['email'] == email for u in users):
        return jsonify({'success': False, 'error': 'User already exists'})
    
    colors = ['#ff3d00', '#00d47e', '#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b']
    new_user = {
        'id': JsonDB.next_id('users'),
        'username': username,
        'email': email,
        'password': generate_password_hash(password),
        'avatar_color': random.choice(colors)
    }
    users.append(new_user)
    JsonDB.save('users', users)
    session['user_id'] = new_user['id']
    return jsonify({'success': True})

@app.route('/api/logout')
def logout():
    session.pop('user_id', None)
    return jsonify({'success': True})

@app.route('/api/recommendations')
def recommendations():
    if 'user_id' not in session:
        movies = JsonDB.get('movies')
        movies.sort(key=lambda x: x.get('rating', 0), reverse=True)
        return jsonify({'movies': movies[:12]})
    
    recs = engine.get_recommendations(session['user_id'])
    return jsonify({'movies': recs})

@app.route('/api/history')
def history():
    if 'user_id' not in session:
        return jsonify({'movies': []})
    return jsonify({'movies': engine.get_history(session['user_id'])})

@app.route('/api/movie/<int:movie_id>')
def movie_detail(movie_id):
    movies = JsonDB.get('movies')
    movie = next((m for m in movies if m['id'] == movie_id), None)
    return jsonify({'movie': movie})

@app.route('/api/similar/<int:movie_id>')
def similar(movie_id):
    return jsonify({'movies': engine.get_similar(movie_id)})

@app.route('/api/search')
def search():
    query = request.args.get('q', '')
    return jsonify({'movies': engine.search(query)})

@app.route('/api/record_view', methods=['POST'])
def record_view():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'})
    
    engine.record_view(
        session['user_id'],
        int(request.form.get('movie_id')),
        int(request.form.get('progress', 0)),
        request.form.get('completed') == 'true'
    )
    return jsonify({'success': True})


@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    plan = request.form.get('plan')
    if not plan:
        return jsonify({'success': False, 'error': 'No plan provided'}), 400
    users = JsonDB.get('users')
    updated = False
    for u in users:
        if u['id'] == session['user_id']:
            u['subscription'] = plan
            u.setdefault('subscription_started_at', datetime.now().isoformat())
            updated = True
            break
    if updated:
        JsonDB.save('users', users)
        return jsonify({'success': True, 'plan': plan})
    return jsonify({'success': False, 'error': 'User not found'}), 404

# ==========================================
# HTML TEMPLATE
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NEXSTREAM - AI Streaming Platform</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Space+Grotesk:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #050508; --bg-secondary: #0c0c12; --fg: #f0f0f5; --muted: #6b6b7a;
            --accent: #ff3d00; --accent-secondary: #ff6b35; --card: rgba(12, 12, 18, 0.95);
            --border: rgba(255, 255, 255, 0.06); --success: #00d47e;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Space Grotesk', sans-serif; background: var(--bg); color: var(--fg); overflow-x: hidden; min-height: 100vh; }
        .font-display { font-family: 'Bebas Neue', sans-serif; letter-spacing: 0.08em; }
        
        .ambient-bg { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: -1; overflow: hidden; background: radial-gradient(ellipse at 20% 0%, rgba(255, 61, 0, 0.08) 0%, transparent 50%), radial-gradient(ellipse at 80% 100%, rgba(139, 92, 246, 0.05) 0%, transparent 50%); }
        .ambient-orb { position: absolute; border-radius: 50%; filter: blur(150px); opacity: 0.15; animation: float 40s ease-in-out infinite; }
        .orb-1 { width: 600px; height: 600px; background: var(--accent); top: -200px; right: -100px; }
        .orb-2 { width: 500px; height: 500px; background: #3b82f6; bottom: -150px; left: -150px; animation-delay: -15s; }
        
        @keyframes float { 0%, 100% { transform: translate(0, 0) scale(1); } 50% { transform: translate(-20px, 20px) scale(0.95); } }
        
        .noise-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 1000; pointer-events: none; opacity: 0.03; background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 400 400' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"); }
        ::-webkit-scrollbar { width: 5px; } ::-webkit-scrollbar-track { background: var(--bg-secondary); } ::-webkit-scrollbar-thumb { background: var(--accent); border-radius: 3px; }
        .nav-glass { background: rgba(5, 5, 8, 0.85); backdrop-filter: blur(24px); border-bottom: 1px solid var(--border); }
        
        .hero-section { position: relative; height: 85vh; min-height: 550px; overflow: hidden; }
        .hero-gradient { position: absolute; inset: 0; background: linear-gradient(to right, var(--bg) 0%, rgba(5, 5, 8, 0.95) 40%, transparent 100%), linear-gradient(to top, var(--bg) 0%, transparent 70%); z-index: 2; }
        .hero-bg-img { position: absolute; inset: 0; background-size: cover; background-position: center 20%; opacity: 0.4; transition: transform 20s ease; filter: brightness(0.7) saturate(1.2); }
        .hero-section:hover .hero-bg-img { transform: scale(1.08); }

        .content-card { position: relative; border-radius: 10px; overflow: hidden; cursor: pointer; transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); background: var(--card); border: 1px solid var(--border); }
        .content-card:hover { transform: scale(1.07) translateY(-10px); box-shadow: 0 25px 50px -12px rgba(255, 61, 0, 0.35); z-index: 10; border-color: var(--accent); }
        .content-card img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.6s ease, opacity 0.3s ease; opacity: 0.75; }
        .content-card:hover img { opacity: 1; transform: scale(1.12); }
        .card-overlay { position: absolute; bottom: 0; left: 0; right: 0; padding: 16px; background: linear-gradient(to top, rgba(0,0,0,0.95), transparent); opacity: 0; transform: translateY(15px); transition: all 0.35s ease; }
        .content-card:hover .card-overlay { opacity: 1; transform: translateY(0); }

        .carousel-track { display: flex; gap: 14px; overflow-x: auto; scroll-behavior: smooth; scrollbar-width: none; padding: 20px 0; }
        .carousel-track::-webkit-scrollbar { display: none; }
        .carousel-item { flex: 0 0 auto; width: 180px; }
        @media (max-width: 768px) { .carousel-item { width: 130px; } }

        .ai-badge { display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; background: linear-gradient(135deg, var(--accent), var(--accent-secondary)); border-radius: 6px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; }

        .score-ring { position: relative; width: 40px; height: 40px; }
        .score-ring svg { transform: rotate(-90deg); width: 40px; height: 40px; }
        .score-ring circle { fill: none; stroke-width: 3; }
        .score-ring .bg { stroke: rgba(255,255,255,0.08); }
        .score-ring .fg { stroke: var(--success); stroke-linecap: round; stroke-dasharray: 113; transition: stroke-dashoffset 0.6s ease; }
        .score-ring span { position: absolute; top: 0; left: 0; width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 700; }

        .btn-play { display: inline-flex; align-items: center; gap: 10px; padding: 14px 28px; background: var(--accent); color: white; border: none; border-radius: 8px; font-weight: 600; font-size: 14px; cursor: pointer; transition: all 0.3s ease; text-transform: uppercase; }
        .btn-play:hover { background: var(--accent-secondary); transform: translateY(-3px); box-shadow: 0 15px 35px -10px rgba(255, 61, 0, 0.4); }
        .btn-secondary { padding: 14px 24px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.05); color: var(--fg); font-weight: 600; cursor: pointer; transition: all 0.3s ease; }
        .btn-secondary:hover { background: rgba(255,255,255,0.1); }

        .modal-overlay { position: fixed; inset: 0; background: rgba(0, 0, 0, 0.97); z-index: 2000; display: flex; align-items: center; justify-content: center; opacity: 0; visibility: hidden; transition: all 0.35s ease; }
        .modal-overlay.active { opacity: 1; visibility: visible; }
        .modal-content { background: var(--bg-secondary); border-radius: 16px; max-width: 1100px; width: 95%; max-height: 92vh; overflow-y: auto; transform: scale(0.92); transition: transform 0.35s ease; border: 1px solid var(--border); }
        .modal-overlay.active .modal-content { transform: scale(1); }

        .player-wrapper { position: relative; width: 100%; background: #000; border-radius: 16px 16px 0 0; overflow: hidden; aspect-ratio: 16/9; }
        video { width: 100%; height: 100%; object-fit: cover; }
        .video-controls { position: absolute; bottom: 0; left: 0; right: 0; padding: 24px 20px 16px; background: linear-gradient(to top, rgba(0,0,0,0.9), transparent); opacity: 0; transition: opacity 0.3s ease; }
        .player-wrapper:hover .video-controls { opacity: 1; }
        .video-progress { width: 100%; height: 4px; background: rgba(255,255,255,0.15); border-radius: 2px; cursor: pointer; margin-bottom: 12px; }
        .video-progress-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent-secondary)); border-radius: 2px; width: 0%; }
        .video-btn { background: none; border: none; color: white; cursor: pointer; padding: 8px; border-radius: 50%; transition: all 0.2s ease; }
        .video-btn:hover { background: rgba(255,255,255,0.15); transform: scale(1.1); }

        .auth-card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 32px; width: 100%; max-width: 400px; }
        .auth-input { width: 100%; padding: 14px 16px; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: 8px; color: var(--fg); font-size: 15px; transition: all 0.3s ease; }
        .auth-input:focus { outline: none; border-color: var(--accent); }
        .auth-btn { width: 100%; padding: 14px; background: var(--accent); border: none; border-radius: 8px; color: white; font-weight: 600; cursor: pointer; transition: all 0.3s ease; text-transform: uppercase; }
        .auth-btn:hover { background: var(--accent-secondary); transform: translateY(-2px); }

        .tag { display: inline-block; padding: 5px 10px; background: rgba(255, 255, 255, 0.06); border-radius: 6px; font-size: 11px; color: var(--muted); margin-right: 6px; margin-bottom: 6px; text-transform: uppercase; }
        
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(25px); } to { opacity: 1; transform: translateY(0); } }
        .animate-in { animation: fadeInUp 0.7s ease forwards; }
        /* Nav link animated underline */
        .nav-link { color: var(--muted); padding: 8px 10px; position: relative; transition: color 0.25s ease, transform 0.18s ease; }
        .nav-link::after { content: ''; position: absolute; left: 50%; transform: translateX(-50%) scaleX(0); bottom: -6px; height: 3px; width: 60%; background: linear-gradient(90deg, var(--accent), var(--accent-secondary)); border-radius: 3px; transition: transform 0.32s cubic-bezier(.2,.9,.2,1), opacity 0.25s; opacity: 0; transform-origin: center; }
        .nav-link:hover { color: white; transform: translateY(-2px); }
        .nav-link:hover::after { transform: translateX(-50%) scaleX(1); opacity: 1; }

        /* About section entrance animation */
        .about-animate { opacity: 0; transform: translateY(30px) scale(0.995); transition: opacity 0.7s cubic-bezier(.2,.9,.2,1), transform 0.7s cubic-bezier(.2,.9,.2,1); }
        .about-animate.in-view { opacity: 1; transform: translateY(0) scale(1); }

        /* Subscription card subtle float and entrance */
        .subscription-card { transform: translateY(12px) scale(0.995); opacity: 0; transition: transform 0.6s cubic-bezier(.2,.9,.2,1), opacity 0.6s; }
        .subscription-card.in-view { transform: translateY(0) scale(1); opacity: 1; }

        /* Ripple effect for buttons */
        .ripple { position: relative; overflow: hidden; }
        .ripple span { position: absolute; border-radius: 50%; transform: scale(0); background: rgba(255,255,255,0.12); animation: ripple 0.6s linear; }
        @keyframes ripple { to { transform: scale(4); opacity: 0; } }
        
        #particles-canvas { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: -1; pointer-events: none; }
        .rank-number { font-family: 'Bebas Neue', sans-serif; font-size: 7rem; line-height: 1; color: transparent; -webkit-text-stroke: 2px rgba(255,255,255,0.08); position: absolute; left: -15px; bottom: 0; pointer-events: none; z-index: 5; }
        .skeleton { background: linear-gradient(90deg, var(--card) 25%, rgba(255,255,255,0.05) 50%, var(--card) 75%); background-size: 200% 100%; animation: shimmer 1.5s infinite; border-radius: 8px; }
        @keyframes shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
    </style>
</head>
<body>
    <div class="ambient-bg"><div class="ambient-orb orb-1"></div><div class="ambient-orb orb-2"></div></div>
    <div class="noise-overlay"></div>
    <canvas id="particles-canvas"></canvas>

    <div id="app">
        {% if not user %}
        <!-- Auth Screen -->
        <div class="min-h-screen flex items-center justify-center p-4">
            <div class="auth-card">
                <div class="text-center mb-8">
                    <h1 class="font-display text-5xl mb-2">NEX<span class="text-[var(--accent)]">STREAM</span></h1>
                    <p class="text-[var(--muted)]">AI-Powered Streaming Platform</p>
                </div>
                <div id="auth-tabs" class="flex mb-6 bg-[var(--bg)] rounded-lg p-1">
                    <button class="flex-1 py-2 rounded-md text-sm font-medium transition-all bg-[var(--accent)] text-white" id="login-tab" onclick="switchTab('login')">Sign In</button>
                    <button class="flex-1 py-2 rounded-md text-sm font-medium transition-all text-[var(--muted)]" id="register-tab" onclick="switchTab('register')">Sign Up</button>
                </div>
                
                <form id="login-form" onsubmit="handleLogin(event)">
                    <div class="space-y-4">
                        <input type="text" name="username" class="auth-input" placeholder="Username or Email" required>
                        <input type="password" name="password" class="auth-input" placeholder="Password" required>
                    </div>
                    <div id="login-error" class="text-red-400 text-sm mt-3 hidden"></div>
                    <button type="submit" class="auth-btn mt-6" id="login-btn">Sign In</button>
                </form>
                
                <form id="register-form" class="hidden" onsubmit="handleRegister(event)">
                    <div class="space-y-4">
                        <input type="text" name="username" class="auth-input" placeholder="Username" required>
                        <input type="email" name="email" class="auth-input" placeholder="Email Address" required>
                        <input type="password" name="password" class="auth-input" placeholder="Password" required minlength="6">
                    </div>
                    <div id="register-error" class="text-red-400 text-sm mt-3 hidden"></div>
                    <button type="submit" class="auth-btn mt-6">Create Account</button>
                </form>
            </div>
        </div>
        {% else %}
        <!-- Main App -->
        <nav class="nav-glass fixed top-0 left-0 right-0 z-50">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="flex items-center justify-between h-16">
                    <div class="flex items-center gap-8">
                        <a href="/" class="font-display text-3xl text-white tracking-wider">NEX<span class="text-[var(--accent)]">STREAM</span></a>
                    </div>
                    <div class="flex items-center gap-4">
                        <a href="#hero-section" class="nav-link">Home</a>
                        <a href="#about-section" class="nav-link">About</a>
                        <a href="#subscription-section" class="nav-link">Subscription</a>
                    </div>
                    <div class="flex items-center gap-4">
                        <div class="relative hidden sm:block">
                            <input type="text" id="search-input" class="auth-input py-2 pl-10 pr-4 text-sm w-56" placeholder="Search movies...">
                            <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
                        </div>
                        <div class="w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold cursor-pointer" style="background: {{ user.avatar_color }}">{{ user.username[0] | upper }}</div>
                        <button onclick="handleLogout()" class="text-[var(--muted)] hover:text-white transition-colors text-sm">Logout</button>
                    </div>
                </div>
            </div>
        </nav>

        <section class="hero-section" id="hero-section">
            <div class="hero-bg-img" id="hero-bg-img"></div>
            <div class="hero-gradient"></div>
            <div class="relative z-10 h-full flex items-center">
                <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 w-full pt-16">
                    <div class="max-w-2xl">
                        <div class="ai-badge mb-4 opacity-0 animate-in" style="animation-delay: 0.1s">AI Recommended</div>
                        <h1 class="font-display text-5xl md:text-7xl text-white mb-4 opacity-0 animate-in" style="animation-delay: 0.2s" id="hero-title">LOADING...</h1>
                        <div class="flex items-center gap-3 mb-4 opacity-0 animate-in" style="animation-delay: 0.3s" id="hero-meta"></div>
                        <p class="text-gray-300 text-base md:text-lg mb-8 max-w-xl opacity-0 animate-in line-clamp-3" style="animation-delay: 0.4s" id="hero-desc"></p>
                        <div class="flex gap-4 opacity-0 animate-in flex-wrap" style="animation-delay: 0.5s">
                            <button class="btn-play" id="hero-play-btn">
                                <svg class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
                                Watch Now
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <section id="about-section" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
            <div class="bg-[var(--card)] border border-[var(--border)] rounded-3xl p-8 shadow-[0_20px_80px_rgba(0,0,0,0.25)] backdrop-blur-xl">
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-10 items-center">
                    <div class="about-animate">
                        <p class="text-[var(--accent)] uppercase text-sm tracking-[0.24em] mb-4">About NEXSTREAM</p>
                        <h2 class="text-3xl md:text-4xl font-semibold mb-4">Smart streaming with personalized recommendations.</h2>
                        <p class="text-gray-300 mb-6">NEXSTREAM combines AI-powered suggestions, curated watchlists, and a polished interface to give you a faster route from discovery to play. Find top movies, keep watching where you left off, and explore content with ease.</p>
                        <div class="grid gap-4 sm:grid-cols-2">
                            <div class="p-4 border border-white/10 rounded-2xl">
                                <p class="text-sm text-gray-400 mb-2">Personalized Picks</p>
                                <p class="font-semibold">Tailored movie suggestions based on your taste.</p>
                            </div>
                            <div class="p-4 border border-white/10 rounded-2xl">
                                <p class="text-sm text-gray-400 mb-2">Instant Search</p>
                                <p class="font-semibold">Search and browse quickly with instant results.</p>
                            </div>
                            <div class="p-4 border border-white/10 rounded-2xl">
                                <p class="text-sm text-gray-400 mb-2">Continue Watching</p>
                                <p class="font-semibold">Pick up right where you left off.</p>
                            </div>
                            <div class="p-4 border border-white/10 rounded-2xl">
                                <p class="text-sm text-gray-400 mb-2">Secure Login</p>
                                <p class="font-semibold">Easy sign in with account and session management.</p>
                            </div>
                        </div>
                    </div>
                    <div class="rounded-3xl overflow-hidden border border-white/10 bg-[rgba(255,255,255,0.03)] p-6 about-animate">
                        <img src="/static/image/insideout.jpeg" alt="About image" class="w-full h-72 object-cover rounded-3xl shadow-[0_30px_90px_rgba(0,0,0,0.25)]">
                    </div>
                </div>
            </div>
        </section>

        <!-- subscription placeholder removed from here and will be rendered after the movie sections -->

        <main class="relative z-10 -mt-24 pb-20">
            <div id="dynamic-sections" class="space-y-8">
                <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div class="skeleton h-6 w-48 mb-4"></div>
                    <div class="carousel-track">
                        <div class="carousel-item"><div class="skeleton aspect-[2/3]"></div></div>
                        <div class="carousel-item"><div class="skeleton aspect-[2/3]"></div></div>
                    </div>
                </div>
            </div>
        </main>

        <section id="subscription-section" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
            <div class="text-center mb-10">
                <p class="text-[var(--accent)] uppercase text-sm tracking-[0.24em] mb-3">Subscription</p>
                <h2 class="text-3xl md:text-4xl font-semibold">Choose the plan that fits your binge mode.</h2>
                <p class="text-gray-400 max-w-2xl mx-auto mt-4">Simple subscription plans with no hidden fees and flexible access to your favorite movies.</p>
            </div>
            <div id="subscription-cards" class="grid grid-cols-1 md:grid-cols-3 gap-6"></div>
        </section>

        <!-- Subscription Modal -->
        <div class="modal-overlay" id="subscribe-modal">
            <div class="modal-content p-6 max-w-md text-left">
                <button onclick="closeSubscribeModal()" class="absolute top-4 right-4 bg-black/60 hover:bg-black/80 p-2 rounded-full transition-all z-50">
                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
                </button>
                <h3 class="text-2xl font-semibold mb-4" id="subscribe-modal-title">Subscribe</h3>
                <p id="subscribe-modal-body" class="text-gray-300 mb-6"></p>
                <div class="flex justify-end">
                    <button class="btn-secondary mr-3" onclick="closeSubscribeModal()">Cancel</button>
                    <button class="btn-play" id="confirm-subscribe-btn">Confirm</button>
                </div>
            </div>
        </div>

        <footer class="bg-[var(--bg-secondary)] border-t border-[var(--border)] mt-16">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        
        <!-- Top Section -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
            
            <!-- Logo / About -->
            <div>
                <h2 class="font-display text-2xl mb-3">
                    NEX<span class="text-[var(--accent)]">STREAM</span>
                </h2>
                <p class="text-sm text-gray-400">
                    AI-powered OTT platform providing personalized recommendations 
                    and seamless streaming experience.
                </p>
            </div>

            <!-- Links -->
            <div>
                <h3 class="text-white font-semibold mb-3">Explore</h3>
                <ul class="space-y-2 text-sm text-gray-400">
                    <li class="hover:text-white cursor-pointer">Home</li>
                    <li class="hover:text-white cursor-pointer">Trending</li>
                    <li class="hover:text-white cursor-pointer">Top Rated</li>
                    <li class="hover:text-white cursor-pointer">My List</li>
                </ul>
            </div>

            <!-- Categories -->
            <div>
                <h3 class="text-white font-semibold mb-3">Categories</h3>
                <ul class="space-y-2 text-sm text-gray-400">
                    <li>Action</li>
                    <li>Comedy</li>
                    <li>Drama</li>
                    <li>Sci-Fi</li>
                </ul>
            </div>

            <!-- Contact -->
            <div>
                <h3 class="text-white font-semibold mb-3">Contact</h3>
                <p class="text-sm text-gray-400">Email: support@nexstream.com</p>
                <p class="text-sm text-gray-400">Phone: +91 8700 394028</p>
            </div>

        </div>

        <!-- Bottom Section -->
        <div class="border-t border-[var(--border)] pt-6 flex flex-col md:flex-row justify-between items-center text-sm text-gray-500">
            <p>© 2026 NEXSTREAM. All rights reserved.</p>
            <p>Developed using Flask & AI Recommendation System</p>
        </div>

    </div>
</footer>
        {% endif %}
    </div>

    <!-- Video Modal -->
    <div class="modal-overlay" id="video-modal">
        <div class="modal-content" id="video-modal-body"></div>
    </div>

    <!-- Search Modal -->
    <div class="modal-overlay" id="search-modal">
        <div class="modal-content max-w-2xl p-6">
            <div class="flex justify-between items-center mb-6">
                <h3 class="text-xl font-semibold">Search Results</h3>
                <button onclick="closeSearchModal()" class="text-gray-400 hover:text-white p-2 hover:bg-white/10 rounded-full transition-all">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
                </button>
            </div>
            <div id="search-results" class="space-y-3 max-h-[60vh] overflow-y-auto"></div>
        </div>
    </div>

    <script>
        const APP = {
            isLoggedIn: {{ 'true' if user else 'false' }},
            user: {{ user | tojson | safe if user else 'null' }}
        };

        // Particles
        function initParticles() {
            const canvas = document.getElementById('particles-canvas');
            if (!canvas) return;
            const ctx = canvas.getContext('2d');
            let particles = [];
            function resize() { canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
            window.addEventListener('resize', resize); resize();
            function create() {
                particles = [];
                for (let i = 0; i < 60; i++) particles.push({
                    x: Math.random() * canvas.width, y: Math.random() * canvas.height,
                    r: Math.random() * 1.5 + 0.5, dx: (Math.random() - 0.5) * 0.25, dy: (Math.random() - 0.5) * 0.25,
                    opacity: Math.random() * 0.5 + 0.3
                });
            }
            create();
            function animate() {
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                particles.forEach(p => {
                    p.x += p.dx; p.y += p.dy;
                    if (p.x < 0 || p.x > canvas.width) p.dx *= -1;
                    if (p.y < 0 || p.y > canvas.height) p.dy *= -1;
                    ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(0.1, p.r), 0, Math.PI * 2);
                    ctx.fillStyle = `rgba(255, 61, 0, ${p.opacity})`; ctx.fill();
                });
                requestAnimationFrame(animate);
            }
            if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) animate();
        }

        // Auth
        function switchTab(tab) {
            const loginTab = document.getElementById('login-tab');
            const registerTab = document.getElementById('register-tab');
            const loginForm = document.getElementById('login-form');
            const registerForm = document.getElementById('register-form');
            if (tab === 'login') {
                loginTab.classList.add('bg-[var(--accent)]', 'text-white'); loginTab.classList.remove('text-[var(--muted)]');
                registerTab.classList.remove('bg-[var(--accent)]', 'text-white'); registerTab.classList.add('text-[var(--muted)]');
                loginForm.classList.remove('hidden'); registerForm.classList.add('hidden');
            } else {
                registerTab.classList.add('bg-[var(--accent)]', 'text-white'); registerTab.classList.remove('text-[var(--muted)]');
                loginTab.classList.remove('bg-[var(--accent)]', 'text-white'); loginTab.classList.add('text-[var(--muted)]');
                registerForm.classList.remove('hidden'); loginForm.classList.add('hidden');
            }
        }

        async function handleLogin(e) {
            e.preventDefault();
            const btn = document.getElementById('login-btn');
            const errorDiv = document.getElementById('login-error');
            const formData = new FormData(e.target);
            btn.disabled = true; btn.textContent = 'Signing in...'; errorDiv.classList.add('hidden');
            try {
                const response = await fetch('/api/login', { method: 'POST', body: formData });
                const result = await response.json();
                if (result.success) window.location.reload();
                else { errorDiv.textContent = result.error || 'Login failed'; errorDiv.classList.remove('hidden'); }
            } catch (err) { errorDiv.textContent = 'Connection error'; errorDiv.classList.remove('hidden'); }
            btn.disabled = false; btn.textContent = 'Sign In';
        }

        async function handleRegister(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button[type="submit"]');
            const errorDiv = document.getElementById('register-error');
            const formData = new FormData(e.target);
            btn.disabled = true; btn.textContent = 'Creating...'; errorDiv.classList.add('hidden');
            try {
                const response = await fetch('/api/register', { method: 'POST', body: formData });
                const result = await response.json();
                if (result.success) window.location.reload();
                else { errorDiv.textContent = result.error || 'Registration failed'; errorDiv.classList.remove('hidden'); }
            } catch (err) { errorDiv.textContent = 'Connection error'; errorDiv.classList.remove('hidden'); }
            btn.disabled = false; btn.textContent = 'Create Account';
        }

        async function handleLogout() { await fetch('/api/logout'); window.location.reload(); }

        // Data
        async function fetchRecommendations() { try { const r = await fetch('/api/recommendations'); return (await r.json()).movies || []; } catch { return []; } }
        async function fetchSimilar(id) { try { const r = await fetch(`/api/similar/${id}`); return (await r.json()).movies || []; } catch { return []; } }
        async function fetchHistory() { try { const r = await fetch('/api/history'); return (await r.json()).movies || []; } catch { return []; } }
        async function fetchMovie(id) { try { const r = await fetch(`/api/movie/${id}`); return (await r.json()).movie; } catch { return null; } }
        async function searchMovies(q) { try { const r = await fetch(`/api/search?q=${encodeURIComponent(q)}`); return (await r.json()).movies || []; } catch { return []; } }
        async function recordView(id, prog, comp) {
            const fd = new FormData();
            fd.append('movie_id', id); fd.append('progress', prog);
            if (comp) fd.append('completed', 'true');
            await fetch('/api/record_view', { method: 'POST', body: fd });
        }

        // UI
        function renderHero(m) {
            if (!m) return;
            document.getElementById('hero-bg-img').style.backgroundImage = `url(${m.backdrop || m.image})`;
            document.getElementById('hero-title').textContent = m.title.toUpperCase();
            document.getElementById('hero-desc').textContent = m.description;
            const genres = m.genres || [];
            document.getElementById('hero-meta').innerHTML = `
                <span class="text-yellow-400 font-bold flex items-center gap-1">
                    <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>
                    ${m.rating}
                </span>
                <span class="text-gray-400">${m.year}</span>
                <span class="text-gray-400">${m.duration}</span>
                ${genres.length > 0 ? `<span class="tag">${genres[0]}</span>` : ''}`;
            document.getElementById('hero-play-btn').onclick = () => openVideoModal(m.id);
        }

        function renderSections(recs, history) {
            const container = document.getElementById('dynamic-sections');
            let html = '';
            if (recs.length > 0) html += createSection('Recommended For You', recs.slice(0, 12), true);
            if (history.length > 0) {
                html += createSection('Continue Watching', history.slice(0, 8), false, true);
                setTimeout(async () => {
                    const sim = await fetchSimilar(history[0].id);
                    if (sim.length > 0) container.insertAdjacentHTML('beforeend', createSection(`Because you watched ${history[0].title}`, sim));
                }, 100);
            }
            const top = [...recs].sort((a,b) => b.rating - a.rating).slice(0, 10);
            if (top.length > 0) html += createSection('Top Rated', top, false, false, true);
            container.innerHTML = html;
        }

        function createSection(title, items, reason = false, prog = false, rank = false) {
            return `<section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <h3 class="text-lg font-semibold mb-1 text-white/90">${title}</h3>
                <div class="carousel-track">${items.map((i, idx) => createCard(i, idx, reason, prog, rank)).join('')}</div>
            </section>`;
        }

        function createCard(i, idx, reason, prog, rank) {
            const score = Math.min(99, Math.round((i.rating || 7) * 10));
            const progVal = prog && i.progress ? Math.min(100, i.progress) : 0;
            return `<div class="carousel-item" onclick="openVideoModal(${i.id})">
                <div class="content-card aspect-[2/3] relative group">
                    ${rank && idx < 10 ? `<div class="rank-number">${idx + 1}</div>` : ''}
                    <img src="${i.image}" alt="${i.title}" loading="lazy" class="w-full h-full">
                    ${progVal > 0 ? `<div class="absolute bottom-0 left-0 right-0 h-1 bg-white/20"><div class="h-full bg-[var(--accent)]" style="width: ${progVal}%"></div></div>` : ''}
                    <div class="card-overlay">
                        <div class="flex justify-between items-center mb-1">
                            <div class="score-ring">
                                <svg viewBox="0 0 40 40"><circle class="bg" cx="20" cy="20" r="18"/><circle class="fg" cx="20" cy="20" r="18" style="stroke-dashoffset: ${113 - (113 * score / 100)}"/></svg>
                                <span>${score}%</span>
                            </div>
                            <span class="text-xs text-gray-400">${i.year}</span>
                        </div>
                        <h4 class="font-semibold text-sm truncate">${i.title}</h4>
                        ${reason && i.reason ? `<p class="text-xs text-gray-400 mt-1 truncate">${i.reason}</p>` : ''}
                    </div>
                </div>
            </div>`;
        }

        // Modal
        async function openVideoModal(id) {
            const m = await fetchMovie(id);
            if (!m) return;
            const modal = document.getElementById('video-modal');
            const body = document.getElementById('video-modal-body');
            const genres = m.genres || [];
            body.innerHTML = `
                <div class="relative">
                    <div class="player-wrapper" id="player-wrapper">
                       <iframe
                            width="100%"
                            height="100%"
                            src="${m.video_url}"
                            title="${m.title}"
                            frameborder="0"
                            allowfullscreen>
                       </iframe>
                        <div class="video-controls" id="video-controls">
                            <div class="video-progress" id="video-progress" onclick="seekVideo(event)"><div class="video-progress-fill" id="video-progress-fill"></div></div>
                            <div class="flex items-center justify-between">
                                <div class="flex items-center gap-2">
                                    <button class="video-btn" onclick="togglePlay()">
                                        <svg class="w-6 h-6" id="play-icon" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
                                        <svg class="w-6 h-6 hidden" id="pause-icon" fill="currentColor" viewBox="0 0 24 24"><path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z"/></svg>
                                    </button>
                                    <span class="text-sm text-gray-300 ml-2" id="time-display">0:00 / 0:00</span>
                                </div>
                                <button class="video-btn" onclick="toggleFullscreen()"><svg class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg></button>
                            </div>
                        </div>
                    </div>
                    <button onclick="closeVideoModal()" class="absolute top-4 right-4 bg-black/60 hover:bg-black/80 p-2 rounded-full transition-all z-50">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
                    </button>
                </div>
                <div class="p-6 md:p-8">
                    <h2 class="font-display text-3xl md:text-4xl mb-2">${m.title}</h2>
                    <div class="flex flex-wrap items-center gap-3 text-sm text-gray-400 mb-4">
                        <span class="text-yellow-400 font-bold">${m.rating}</span><span>${m.year}</span><span>${m.duration}</span>
                    </div>
                    <p class="text-gray-300 mb-6">${m.description}</p>
                    <div class="mb-4">${genres.map(g => `<span class="tag">${g}</span>`).join('')}</div>
                </div>`;
            modal.classList.add('active');
            document.body.style.overflow = 'hidden';
            setTimeout(() => initPlayer(id), 100);
            recordView(id, 0, false);
            setTimeout(async () => { renderSections(await fetchRecommendations(), await fetchHistory()); }, 1500);
        }

        function initPlayer(id) {
            const v = document.getElementById('video-player');
            const fill = document.getElementById('video-progress-fill');
            const time = document.getElementById('time-display');
            const playI = document.getElementById('play-icon');
            const pauseI = document.getElementById('pause-icon');
            if(!v) return;
            const fmt = s => isNaN(s)?"0:00":`${Math.floor(s/60)}:${Math.floor(s%60).toString().padStart(2,'0')}`;
            const upd = () => { if(v.duration){ const p=(v.currentTime/v.duration)*100; fill.style.width=p+"%"; time.textContent=`${fmt(v.currentTime)} / ${fmt(v.duration)}`; if(Math.round(p)%10===0) recordView(id, Math.round(p), p>=90); }};
            const ui = () => { v.paused ? (playI.classList.remove('hidden'), pauseI.classList.add('hidden')) : (playI.classList.add('hidden'), pauseI.classList.remove('hidden')); };
            v.addEventListener('timeupdate', upd); v.addEventListener('play', ui); v.addEventListener('pause', ui); v.addEventListener('ended', () => recordView(id, 100, true));
            v.play().catch(()=>{});
        }
        
        function togglePlay() { const v = document.getElementById('video-player'); if(v) v.paused ? v.play() : v.pause(); }
        function seekVideo(e) { const v = document.getElementById('video-player'); const r = e.currentTarget.getBoundingClientRect(); const p = (e.clientX - r.left) / r.width; if(v && v.duration) v.currentTime = p * v.duration; }
        function toggleFullscreen() { const w = document.getElementById('player-wrapper'); document.fullscreenElement ? document.exitFullscreen() : w.requestFullscreen(); }
        function closeVideoModal() { const v = document.getElementById('video-player'); if(v) v.pause(); document.getElementById('video-modal').classList.remove('active'); document.body.style.overflow = ''; }

        // Search
        async function openSearchModal(q) {
            const res = await searchMovies(q);
            const modal = document.getElementById('search-modal');
            const cont = document.getElementById('search-results');
            cont.innerHTML = res.length > 0 ? res.map(m => `
                <div class="flex gap-4 p-3 hover:bg-white/5 rounded-lg cursor-pointer transition-all" onclick="closeSearchModal(); openVideoModal(${m.id})">
                    <img src="${m.image}" class="w-16 h-24 object-cover rounded-md flex-shrink-0">
                    <div class="flex-1 min-w-0">
                        <h4 class="font-semibold truncate">${m.title}</h4>
                        <p class="text-sm text-gray-400">${m.year} - ${m.duration}</p>
                    </div>
                    <div class="text-yellow-400 text-sm font-bold">${m.rating}</div>
                </div>
            `).join('') : '<p class="text-gray-500 text-center py-12">No results found</p>';
            modal.classList.add('active');
        }
        function closeSearchModal() { document.getElementById('search-modal').classList.remove('active'); }

        // Init
        function setupEvents() {
            const search = document.getElementById('search-input');
            if(search) {
                let t;
                search.addEventListener('input', e => { clearTimeout(t); t = setTimeout(() => { if(e.target.value.length > 1) openSearchModal(e.target.value); }, 300); });
            }
            document.getElementById('video-modal')?.addEventListener('click', e => { if(e.target.id === 'video-modal') closeVideoModal(); });
            document.getElementById('search-modal')?.addEventListener('click', e => { if(e.target.id === 'search-modal') closeSearchModal(); });
            document.addEventListener('keydown', e => { if(e.key === 'Escape') { closeVideoModal(); closeSearchModal(); } });

            // About image fallback handler
            const aboutImg = document.querySelector('#about-section img');
            if (aboutImg) {
                aboutImg.addEventListener('error', () => {
                    aboutImg.style.display = 'none';
                    const ph = document.getElementById('about-image-placeholder');
                    if (ph) ph.style.display = 'flex';
                });
                if (aboutImg.complete && aboutImg.naturalWidth === 0) {
                    aboutImg.style.display = 'none';
                    const ph = document.getElementById('about-image-placeholder');
                    if (ph) ph.style.display = 'flex';
                }
            }
            // Setup animations and ripples
            setupScrollAnimations();
            setupRipples();
        }

        // Scroll-triggered entrance animations using IntersectionObserver
        function setupScrollAnimations() {
            if (!('IntersectionObserver' in window)) {
                // Fallback: reveal immediately
                document.querySelectorAll('.about-animate').forEach(el => el.classList.add('in-view'));
                return;
            }
            console.debug('setupScrollAnimations: creating observer for .about-animate');
            const io = new IntersectionObserver((entries, obs) => {
                entries.forEach(en => {
                    if (en.isIntersecting) {
                        en.target.classList.add('in-view');
                        obs.unobserve(en.target);
                    }
                });
            }, { threshold: 0.12 });
            const els = Array.from(document.querySelectorAll('.about-animate'));
            if (els.length === 0) console.debug('setupScrollAnimations: no .about-animate elements found');
            els.forEach(el => io.observe(el));
        }

        // Animate subscription cards with a stagger
        function animateSubscriptionCards() {
            const cards = Array.from(document.querySelectorAll('#subscription-cards .subscription-card'));
            if (!cards.length) { console.debug('animateSubscriptionCards: no cards found'); return; }
            console.debug('animateSubscriptionCards: animating', cards.length, 'cards');
            cards.forEach((c, i) => setTimeout(() => c.classList.add('in-view'), i * 140));
        }

        // Simple ripple effect for buttons with class `ripple`
        function setupRipples() {
            document.addEventListener('click', (e) => {
                const btn = e.target.closest('.ripple');
                if (!btn) return;
                const rect = btn.getBoundingClientRect();
                const span = document.createElement('span');
                const size = Math.max(rect.width, rect.height) * 1.2;
                span.style.width = span.style.height = size + 'px';
                span.style.left = (e.clientX - rect.left - size / 2) + 'px';
                span.style.top = (e.clientY - rect.top - size / 2) + 'px';
                btn.appendChild(span);
                setTimeout(() => span.remove(), 650);
            });
        }

        // Subscription cards and modal
        function createSubscriptionCard(plan) {
            const featuresHtml = (plan.features || []).map(f => `<li class="text-sm text-gray-400">${f}</li>`).join('');
            return `
                <div class="subscription-card p-6 rounded-2xl border border-white/10 bg-[var(--card)] flex flex-col gap-4 ${plan.highlighted ? 'scale-105 shadow-[0_20px_60px_rgba(255,61,0,0.12)]' : ''}" data-plan="${plan.name}">
                    <div class="text-sm text-gray-400">${plan.name}</div>
                    <div class="text-2xl font-semibold">${plan.price}</div>
                    <ul class="mt-2 space-y-1">${featuresHtml}</ul>
                    <div class="mt-auto w-full flex justify-between items-center">
                        <button class="btn-secondary ripple" onclick="showSubscribeModal('${plan.name}','${plan.price}')">Details</button>
                        <button class="btn-play ripple" onclick="showSubscribeModal('${plan.name}','${plan.price}')">Choose</button>
                    </div>
                </div>`;
        }

        function renderSubscriptionCards() {
            const plans = [
                { name: 'Basic', price: 'Free', features: ['Access to select titles', 'Standard streaming quality', 'Search and recommendations'], highlighted: true },
                { name: 'Premium', price: '$9.99/mo', features: ['Unlimited access', 'HD streaming', 'Offline downloads'], highlighted: false },
                { name: 'Pro', price: '$14.99/mo', features: ['4K viewing', 'Family profiles', 'Early access'], highlighted: false }
            ];
            const container = document.getElementById('subscription-cards');
            if (!container) return;
            container.innerHTML = plans.map(p => createSubscriptionCard(p)).join('');
            // animate cards into view with a small stagger
            setTimeout(() => animateSubscriptionCards(), 300);
        }

        function showSubscribeModal(name, price) {
            const title = document.getElementById('subscribe-modal-title');
            const body = document.getElementById('subscribe-modal-body');
            const confirmBtn = document.getElementById('confirm-subscribe-btn');
            title.textContent = `Subscribe: ${name}`;
            body.textContent = `${price} — Confirm subscription to ${name} plan?`;
            confirmBtn.onclick = async () => {
                try {
                    if (!APP.isLoggedIn) {
                        alert('Please sign in to subscribe.');
                        closeSubscribeModal();
                        return;
                    }
                    const fd = new FormData();
                    fd.append('plan', name);
                    const res = await fetch('/api/subscribe', { method: 'POST', body: fd });
                    const json = await res.json();
                    if (json.success) {
                        alert(`Subscribed to ${name} (${price})`);
                        closeSubscribeModal();
                        window.location.reload();
                    } else {
                        alert(json.error || 'Subscription failed');
                    }
                } catch (err) {
                    alert('Network error');
                }
            };
            document.getElementById('subscribe-modal').classList.add('active');
            document.body.style.overflow = 'hidden';
        }

        function closeSubscribeModal() {
            document.getElementById('subscribe-modal').classList.remove('active');
            document.body.style.overflow = '';
        }

        async function init() {
            initParticles();
            if (APP.isLoggedIn) {
                setupEvents();
                const [recs, hist] = await Promise.all([fetchRecommendations(), fetchHistory()]);
                renderHero(hist.length > 0 ? hist[0] : recs[0]);
                renderSections(recs, hist);
                renderSubscriptionCards();
                // Fallback: ensure animations run after DOM updates
                setTimeout(() => { try { animateSubscriptionCards(); setupScrollAnimations(); } catch(e) { console.debug('init fallback animation error', e); } }, 600);
            }
        }

        document.addEventListener('DOMContentLoaded', init);
    </script>
</body>
</html>
"""

# Add random import needed for backend logic
import random
from datetime import datetime

if __name__ == '__main__':
    JsonDB.init_db()
    app.run(debug=True)
