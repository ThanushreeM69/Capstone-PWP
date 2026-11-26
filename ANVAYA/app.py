from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user
)
from flask_wtf.csrf import CSRFProtect
from datetime import datetime
from models import db, User, TrustedContact, SafeJourney

# Initialize Flask application
app = Flask(__name__)

# Application configuration
app.config["SECRET_KEY"] = "anvaya-development-secret-key-change-before-deployment"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///anvaya.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database and CSRF protection
db.init_app(app)
csrf = CSRFProtect(app)

# Configure Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."


# Load logged-in user
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Create database tables
with app.app_context():
    db.create_all()


# ---------------- WELCOME PAGE ----------------

@app.route("/")
def welcome():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    return render_template("welcome.html")


# ---------------- LOGIN PAGE ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)

            flash("Welcome back! Your ANVAYA journey continues.", "success")

            return redirect(url_for("dashboard"))

        flash("Incorrect email or password. Please try again.", "danger")

    return render_template("auth.html")


# ---------------- REGISTER PAGE ----------------

@app.route("/register", methods=["POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not all([name, email, password, confirm_password]):
        flash("Please fill in all the fields.", "danger")
        return redirect(url_for("login"))

    if len(password) < 8:
        flash("Password must contain at least 8 characters.", "danger")
        return redirect(url_for("login"))

    if password != confirm_password:
        flash("Passwords do not match.", "danger")
        return redirect(url_for("login"))

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        flash("This email is already registered. Please log in.", "danger")
        return redirect(url_for("login"))

    user = User(name=name, email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    login_user(user)

    flash("Your ANVAYA account has been created successfully!", "success")

    return redirect(url_for("dashboard"))


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


# ---------------- TRACKER ----------------

@app.route("/tracker")
@login_required
def tracker():
    return render_template("tracker.html")


# ---------------- INSIGHTS ----------------

@app.route("/insights")
@login_required
def insights():
    return render_template("analytics.html")


# ---------------- ASSISTANT ----------------

@app.route("/assistant")
@login_required
def assistant():
    return render_template("assistant.html")


# ---------------- SOS PAGE ----------------

@app.route("/sos")
@login_required
def sos():
    return render_template("sos.html")


# ---------------- GET TRUSTED CONTACTS ----------------

@app.route("/api/trusted-contacts", methods=["GET"])
@login_required
def get_trusted_contacts():

    contacts = TrustedContact.query.filter_by(
        user_id=current_user.id
    ).all()

    return jsonify([
        {
            "id": contact.id,
            "name": contact.name,
            "phone": contact.phone,
            "relationship": contact.relationship or ""
        }
        for contact in contacts
    ])


# ---------------- ADD TRUSTED CONTACT ----------------

@app.route("/api/trusted-contacts", methods=["POST"])
@login_required
def add_trusted_contact():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    relationship = str(data.get("relationship", "")).strip()

    if not name or not phone:
        return jsonify({
            "success": False,
            "message": "Name and phone number are required."
        }), 400

    if len(name) > 100 or len(phone) > 20 or len(relationship) > 50:
        return jsonify({
            "success": False,
            "message": "Please check the length of your entered details."
        }), 400

    contact = TrustedContact(
        user_id=current_user.id,
        name=name,
        phone=phone,
        relationship=relationship or None
    )

    try:
        db.session.add(contact)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Trusted contact saved successfully.",
            "contact": {
                "id": contact.id,
                "name": contact.name,
                "phone": contact.phone,
                "relationship": contact.relationship or ""
            }
        }), 201

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Could not save the contact. Please try again."
        }), 500


# ---------------- GET SAFE JOURNEYS ----------------

@app.route("/api/safe-journeys", methods=["GET"])
@login_required
def get_safe_journeys():

    journeys = SafeJourney.query.filter_by(
        user_id=current_user.id
    ).order_by(SafeJourney.start_time.desc()).all()

    return jsonify([
        {
            "id": journey.id,
            "destination": journey.destination,
            "start_time": journey.start_time.isoformat() if journey.start_time else "",
            "expected_arrival": journey.expected_arrival.isoformat() if journey.expected_arrival else "",
            "status": journey.status
        }
        for journey in journeys
    ])


# ---------------- SAVE SAFE JOURNEY ----------------

@app.route("/api/safe-journeys", methods=["POST"])
@login_required
def add_safe_journey():

    data = request.get_json(silent=True) or {}

    destination = str(data.get("destination", "")).strip()
    arrival_value = data.get("expected_arrival")

    if not destination:
        return jsonify({
            "success": False,
            "message": "Please enter your destination."
        }), 400

    if len(destination) > 200:
        return jsonify({
            "success": False,
            "message": "Destination must be 200 characters or fewer."
        }), 400

    expected_arrival = None

    if arrival_value:
        try:
            expected_arrival = datetime.fromisoformat(arrival_value)
        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "message": "Please enter a valid arrival date and time."
            }), 400

    journey = SafeJourney(
        user_id=current_user.id,
        destination=destination,
        expected_arrival=expected_arrival,
        status="planned"
    )

    try:
        db.session.add(journey)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Your journey plan has been saved.",
            "journey": {
                "id": journey.id,
                "destination": journey.destination,
                "start_time": journey.start_time.isoformat() if journey.start_time else "",
                "expected_arrival": journey.expected_arrival.isoformat() if journey.expected_arrival else "",
                "status": journey.status
            }
        }), 201

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Could not save your journey. Please try again."
        }), 500


# ---------------- PROFILE ----------------

@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
@login_required
def logout():
    logout_user()

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("login"))


# ---------------- 404 PAGE ----------------

@app.errorhandler(404)
def page_not_found(error):
    return render_template("coming_soon.html"), 404


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)
