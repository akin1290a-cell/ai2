from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import json
import traceback
import requests

# Import database models
from models import db, User, RoadmapState, ChatMessage

# Load environment variables from a local .env file when present (development only).
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv is optional; the server will still read real environment variables
    pass

# --- Knowledge Base (kept for AI response logic) ---

def get_knowledge_base_response(query):
    """Get a response from our comprehensive knowledge base."""
    query = query.lower()
    
    # Comprehensive knowledge base with detailed responses
    KNOWLEDGE_BASE = {
        # ... (KNOWLEDGE_BASE content remains the same) ...
        'python string': {
            'title': 'Python String Operations',
            'content': '''Here are the most common Python string operations:
1. Creating strings:
   text = "Hello"           # Using double quotes
   text = 'World'           # Using single quotes
   multi_line = """This is
   multi-line text"""       # Using triple quotes

2. String operations:
   # Concatenation
   first = "Hello"
   second = "World"
   result = first + " " + second   # "Hello World"
   
   # String methods
   text = "hello world"
   text.upper()      # "HELLO WORLD"
   text.title()      # "Hello World"
   text.strip()      # Removes whitespace
   text.split()      # Converts to list ["hello", "world"]
   
3. String formatting:
   name = "Alice"
   age = 25
   # f-strings (modern way)
   print(f"Name: {name}, Age: {age}")
   # format() method
   print("Name: {}, Age: {}".format(name, age))
   
4. Accessing characters:
   text = "Python"
   first_char = text[0]     # "P"
   last_char = text[-1]     # "n"
   slice = text[0:2]        # "Py"
   
5. Useful string methods:
   - text.find("word")      # Find substring
   - text.replace("old", "new")
   - text.count("letter")   # Count occurrences
   - text.startswith("Py")  # Check prefix
   - text.endswith(".txt")  # Check suffix'''
        },
        'python': {
            'title': 'Python Programming',
            'content': '''Python Basics:
1. Data Types:
   - Strings: text = "Hello"
   - Numbers: num = 42
   - Lists: items = [1, 2, 3]
   - Dictionaries: dict = {"key": "value"}
   
2. Control Flow:
   - if/else statements
   - for and while loops
   - try/except for error handling
   
3. Functions:
   def greet(name):
       return f"Hello, {name}!"
   
4. Built-in Functions:
   - len(): Get length
   - print(): Output
   - input(): User input
   - type(): Check type
   
5. Common Operations:
   - Basic math
   - String manipulation
   - List operations
   - File handling'''
        },
        'internet': {
            'title': 'How the Internet Works',
            'content': '''The Internet is a global network of connected computers:
1. Data travels through network protocols (TCP/IP)
2. Websites are hosted on servers
3. Browsers request data from servers
4. DNS converts domain names to IP addresses
5. HTTPS ensures secure communication

Key concepts:
• Web servers and clients
• IP addresses and routing
• Browsers and rendering
• Web protocols
• Cloud computing'''
        },
        'ai': {
            'title': 'Artificial Intelligence',
            'content': '''AI systems simulate human intelligence:
1. Machine Learning
2. Natural Language Processing
3. Computer Vision
4. Robotics
5. Expert Systems

Applications include:
• Virtual assistants
• Recommendation systems
• Autonomous vehicles
• Medical diagnosis
• Gaming AI'''
        },
        'algorithm': {
            'title': 'Algorithms and Data Structures',
            'content': '''Algorithms are step-by-step procedures for solving problems:
1. Sorting (QuickSort, MergeSort)
2. Searching (Binary Search, DFS, BFS)
3. Graph algorithms (Dijkstra's, A*)
4. Dynamic Programming
5. Greedy Algorithms

Key concepts:
• Time complexity (Big O notation)
• Space complexity
• Optimization
• Problem-solving strategies'''
        },
        'web': {
            'title': 'Web Development',
            'content': '''Web development involves creating websites and web applications:
Frontend:
• HTML (structure)
• CSS (styling)
• JavaScript (interactivity)

Backend:
• Servers (Node.js, Python)
• Databases (SQL, MongoDB)
• APIs (REST, GraphQL)

Full Stack:
• Frontend frameworks (React, Vue)
• Backend frameworks (Django, Express)
• DevOps and deployment'''
        },
    }
    
    # Find the most relevant topic
    best_match = None
    max_match_words = 0
    
    for topic, content in KNOWLEDGE_BASE.items():
        # Count how many words from the query match this topic
        topic_words = set(topic.split())
        query_words = set(query.split())
        matching_words = len(topic_words.intersection(query_words))
        
        if matching_words > max_match_words:
            max_match_words = matching_words
            best_match = topic
    
    # If we found a good match, return that content
    if best_match:
        response = KNOWLEDGE_BASE[best_match]
        return f"Let me help you understand {response['title']}:\n\n{response['content']}"
    
    # Default response if no good match
    return '''I'll help you understand this topic. Here's a structured explanation:

1. Overview: Let's break down the concept
2. Key Components: Understanding the building blocks
3. How it Works: Step-by-step explanation
4. Applications: Real-world uses
5. Best Practices: Tips and recommendations

Would you like me to focus on any specific aspect?'''

# --- Flask App Setup ---

app = Flask(__name__)

# Configuration for SQLAlchemy
# Use DATABASE_URL environment variable (standard for Vercel/Heroku/etc.)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database
db.init_app(app)

# Configure static files
app.static_folder = 'static'
app.static_url_path = '/static'
app.template_folder = 'templates'

# Disable caching for development
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

@app.after_request
def add_header(response):
    # Disable caching for all responses
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Helper Functions ---

def get_user_by_email(email):
    return User.query.filter_by(email=email).first()

def get_user_state(user_id):
    return RoadmapState.query.filter_by(user_id=user_id).first()

def create_default_roadmap_state(user_id):
    # This function needs the defaultDays logic from app.js, which is not available in Python.
    # For now, we'll use a placeholder structure. The frontend will handle the default data population.
    # In a real app, this default data would be stored in the backend or a static file.
    # Since the original app's logic for default days is complex and in JS, we'll rely on the frontend
    # to send the initial state upon first login/signup.
    # For now, we create an empty state.
    
    # Placeholder for default days (300 days of empty tasks)
    default_days_list = []
    for i in range(1, 301):
        default_days_list.append({
            "day": i,
            "title": f"Day {i} Topic",
            "focus": f"Focus for Day {i}",
            "complete": False,
            "favorite": False,
            "resources": [],
            "notes": []
        })
        
    new_state = RoadmapState(
        user_id=user_id,
        days_json=json.dumps(default_days_list),
        settings_json='{}'
    )
    db.session.add(new_state)
    db.session.commit()
    return new_state

# --- Routes ---

@app.route('/')
def index():
    # Ensure database tables are created on first run (for simple Vercel deployment)
    with app.app_context():
        db.create_all()
    return render_template('index.html')

# --- Authentication API ---

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'ok': False, 'error': 'Email and password required'}), 400

    if get_user_by_email(email):
        return jsonify({'ok': False, 'error': 'User already exists'}), 409

    hashed_password = generate_password_hash(password)
    
    new_user = User(email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    
    # Create default roadmap state for the new user
    create_default_roadmap_state(new_user.id)

    return jsonify({
        'ok': True, 
        'user': {'id': new_user.id, 'email': new_user.email, 'avatar_url': new_user.avatar_url}
    })

@app.route('/api/auth/signin', methods=['POST'])
def signin():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    user = get_user_by_email(email)
    
    if user and check_password_hash(user.password_hash, password):
        return jsonify({
            'ok': True, 
            'user': {'id': user.id, 'email': user.email, 'avatar_url': user.avatar_url}
        })
    
    return jsonify({'ok': False, 'error': 'Invalid credentials'}), 401

# --- Roadmap State API (Replaces local storage) ---

@app.route('/api/state/<int:user_id>', methods=['GET'])
def get_state(user_id):
    # Basic security: In a real app, user_id would come from a session/token, not URL
    user_state = get_user_state(user_id)
    
    if not user_state:
        # Should not happen if signup worked, but handle defensively
        user_state = create_default_roadmap_state(user_id)
        
    return jsonify({
        'ok': True,
        'days': user_state.get_days(),
        'settings': user_state.get_settings()
    })

@app.route('/api/state/<int:user_id>', methods=['POST'])
def save_state(user_id):
    # Basic security: In a real app, user_id would come from a session/token, not URL
    data = request.get_json()
    days = data.get('days')
    settings = data.get('settings')
    
    if days is None or settings is None:
        return jsonify({'ok': False, 'error': 'Invalid state payload'}), 400
        
    user_state = get_user_state(user_id)
    
    if not user_state:
        return jsonify({'ok': False, 'error': 'User state not found'}), 404
        
    try:
        user_state.set_days(days)
        user_state.set_settings(settings)
        db.session.commit()
        return jsonify({'ok': True})
    except Exception as e:
        db.session.rollback()
        print(f"Error saving state: {e}")
        return jsonify({'ok': False, 'error': 'Failed to save state'}), 500

# --- Chat API (Replaces local JSON file) ---

@app.route('/api/chat/messages', methods=['GET'])
def get_chat_messages():
    try:
        # Get the last 200 messages, ordered by timestamp
        msgs = ChatMessage.query.order_by(ChatMessage.ts.desc()).limit(200).all()
        # Reverse to show oldest first (standard chat order)
        msgs.reverse()
        
        return jsonify({'ok': True, 'messages': [msg.to_dict() for msg in msgs]})
    except Exception as e:
        tb = traceback.format_exc()
        print('Error in /api/chat/messages GET:\n', tb)
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/api/chat/messages', methods=['POST'])
def post_chat_message():
    data = request.get_json()
    if not data or 'user' not in data or 'text' not in data:
        return jsonify({'ok': False, 'error': 'invalid payload'}), 400
    
    new_msg = ChatMessage(
        user=data.get('user'),
        text=data.get('text'),
        ts=datetime.utcnow()
    )
    
    try:
        db.session.add(new_msg)
        db.session.commit()
        return jsonify({'ok': True, 'message': new_msg.to_dict()})
    except Exception as e:
        db.session.rollback()
        print(f"Error posting chat message: {e}")
        return jsonify({'ok': False, 'error': str(e)}), 500

# --- AI Response API (Kept the same) ---

@app.route('/api/ai/respond', methods=['POST'])
def ai_respond():
    """Endpoint to get AI responses or fall back to knowledge base.
    Body: { "q": "user question" }
    Returns: { ok: true, text: '...' }
    """
    try:
        data = request.get_json() or {}
        q = data.get('q', '').lower()
        
        # Return helpful message if no question provided
        if not q:
            return jsonify({
                'ok': True,
                'text': 'I can help you with topics like Python programming, web development, algorithms, and more. What would you like to learn about?'
            })

        # Map common variations to main topics
        topic_keywords = {
            'string': ['string', 'str', 'text', 'character'],
            'python': ['python', 'code', 'program', 'function'],
            'web': ['web', 'html', 'css', 'javascript', 'website'],
            'ai': ['ai', 'machine', 'learning', 'artificial'],
            'algorithm': ['algorithm', 'data structure', 'sort', 'search']
        }

        # Find matching topic
        user_words = set(q.split())
        best_topic = None
        max_matches = 0

        for topic, keywords in topic_keywords.items():
            for keyword in keywords:
                if keyword in q:
                    # Simple match, prioritize longer keywords
                    if len(keyword.split()) > max_matches:
                        max_matches = len(keyword.split())
                        best_topic = topic
                    break # Move to next topic once a match is found

        if best_topic:
            # Use the knowledge base response
            response_text = get_knowledge_base_response(best_topic)
        else:
            # Fallback to the generic response
            response_text = get_knowledge_base_response(q)

        return jsonify({
            'ok': True,
            'text': response_text
        })

    except Exception as e:
        tb = traceback.format_exc()
        print('Error in /api/ai/respond:\n', tb)
        return jsonify({'ok': False, 'error': str(e)}), 500

# --- File Upload/Backup API (Kept the same, but backup is now less critical) ---

@app.route('/api/backup', methods=['POST'])
def backup():
    # Accept JSON backup from client and save with timestamp
    data = request.get_json()
    if not data:
        return jsonify({'error': 'no data'}), 400
    fname = datetime.utcnow().strftime('backup_%Y%m%dT%H%M%SZ.json')
    path = os.path.join(UPLOAD_DIR, fname)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    # Note: For Vercel, this file will be saved to the ephemeral file system, 
    # which is not persistent. A real backup would go to S3 or similar.
    return jsonify({'ok': True, 'file': '/uploads/' + fname})


@app.route('/api/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'no file'}), 400
    f = request.files['file']
    ts = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    filename = ts + '_' + f.filename.replace(' ', '_')
    path = os.path.join(UPLOAD_DIR, filename)
    f.save(path)
    # Note: For Vercel, this file will be saved to the ephemeral file system, 
    # which is not persistent. A real upload would go to S3 or similar.
    return jsonify({'ok': True, 'url': '/uploads/' + filename})


@app.route('/uploads/<path:fname>')
def uploaded_file(fname):
    return send_from_directory(UPLOAD_DIR, fname)

# --- Main execution block (removed, as Vercel uses the app object directly) ---
