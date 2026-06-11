from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class LogEntry(db.Model):
    __tablename__ = 'log_entries'
    
    id = db.Column(db.BigInteger, primary_key=True)
    ip_address = db.Column(db.String(45), nullable=False, index=True)
    request_time = db.Column(db.DateTime, nullable=False, index=True)
    method = db.Column(db.String(8))
    url = db.Column(db.Text)
    status_code = db.Column(db.SmallInteger, index=True)
    response_size = db.Column(db.Integer)
    user_agent = db.Column(db.Text)
    raw_line = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)