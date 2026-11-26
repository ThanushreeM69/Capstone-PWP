
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date

# Initialize database
db = SQLAlchemy()


# -------------------- USER MODEL --------------------

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(150), unique=True, nullable=False)

    password_hash = db.Column(db.String(256), nullable=False)


    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# -------------------- PERIOD TRACKER --------------------

class PeriodLog(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    start_date = db.Column(db.Date, nullable=False)

    end_date = db.Column(db.Date, nullable=True)

    cycle_length = db.Column(db.Integer, nullable=True)

    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# -------------------- SYMPTOM TRACKER --------------------

class SymptomLog(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    symptom = db.Column(db.String(100), nullable=False)

    severity = db.Column(db.String(30), nullable=True)

    log_date = db.Column(db.Date, default=date.today)

    notes = db.Column(db.Text, nullable=True)


# -------------------- WELLNESS TRACKER --------------------

class WellnessLog(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    water_glasses = db.Column(db.Integer, default=0)

    sleep_hours = db.Column(db.Float, default=0)

    steps = db.Column(db.Integer, default=0)

    mood = db.Column(db.String(50), nullable=True)

    log_date = db.Column(db.Date, default=date.today)


# -------------------- TRUSTED CONTACTS --------------------

class TrustedContact(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    name = db.Column(db.String(100), nullable=False)

    phone = db.Column(db.String(20), nullable=False)

    relationship = db.Column(db.String(50), nullable=True)


# -------------------- SAFE JOURNEY --------------------

class SafeJourney(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    destination = db.Column(db.String(200), nullable=False)

    start_time = db.Column(db.DateTime, default=datetime.utcnow)

    expected_arrival = db.Column(db.DateTime, nullable=True)

    status = db.Column(db.String(30), default="planned")


# -------------------- ASSISTANT CHAT HISTORY --------------------

class ChatMessage(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    message = db.Column(db.Text, nullable=False)

    response = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
