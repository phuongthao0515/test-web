from . import db 
from flask_login import UserMixin
from sqlalchemy.sql import func

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    first_name = db.Column(db.String(150))
    password = db.Column(db.String(150))
    sessions = db.relationship('Session', backref='user', lazy=True)

class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(150))
    criteria = db.Column(db.Text)
    documents = db.relationship('Document', backref='session', lazy=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('session.id'), nullable=False)
    filename = db.Column(db.String(255))
    filepath = db.Column(db.String(255))
    score = db.Column(db.Float)
    uploaded_at = db.Column(db.DateTime, default=db.func.current_timestamp())

