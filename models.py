from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    avatar_url = db.Column(db.String(256), default='/static/img/default-avatar.svg')
    
    # Relationship to store the user's roadmap state
    roadmap_state = db.relationship('RoadmapState', backref='user', uselist=False, lazy=True)

    def __repr__(self):
        return f'<User {self.email}>'

class RoadmapState(db.Model):
    __tablename__ = 'roadmap_states'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    # Storing the entire days array as JSON for simplicity and flexibility
    # In a production app, this would be normalized into a separate Day table
    days_json = db.Column(db.Text, nullable=False)
    settings_json = db.Column(db.Text, nullable=False, default='{}')
    
    def get_days(self):
        return json.loads(self.days_json)

    def set_days(self, days_list):
        self.days_json = json.dumps(days_list)

    def get_settings(self):
        return json.loads(self.settings_json)

    def set_settings(self, settings_dict):
        self.settings_json = json.dumps(settings_dict)

    def __repr__(self):
        return f'<RoadmapState for User {self.user_id}>'

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.String(120), nullable=False) # 'user' or 'ai'
    text = db.Column(db.Text, nullable=False)
    ts = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'user': self.user,
            'text': self.text,
            'ts': self.ts.isoformat()
        }

    def __repr__(self):
        return f'<ChatMessage {self.id} from {self.user}>'
