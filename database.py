from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class CityModel(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class CabModel(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    state = db.Column(db.String(20), nullable=False)
    city_id = db.Column(db.String(50), db.ForeignKey('city_model.id'), nullable=True)
    destination_city_id = db.Column(db.String(50), db.ForeignKey('city_model.id'), nullable=True)

class CabHistoryModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cab_id = db.Column(db.String(50), db.ForeignKey('cab_model.id'), nullable=False)
    state = db.Column(db.String(20), nullable=False)
    city_id = db.Column(db.String(50), nullable=True)
    destination_city_id = db.Column(db.String(50), nullable=True)
    start_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)

class BookingDemandModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    city_id = db.Column(db.String(50), nullable=False)
    destination_city_id = db.Column(db.String(50), nullable=True)
    request_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
