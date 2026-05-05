from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    amount = db.Column(db.Float)
    location = db.Column(db.String(100))

    # 🔥 ADD THESE TWO LINES
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)

    is_fraud = db.Column(db.Boolean)
    timestamp = db.Column(db.DateTime)