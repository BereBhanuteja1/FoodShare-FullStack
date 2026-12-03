from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(os.path.dirname(__file__), "foodshare.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
CORS(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="donor")

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    food_name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.String(80), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    expiry = db.Column(db.String(80), nullable=False)
    notes = db.Column(db.String(500), default="")
    status = db.Column(db.String(30), default="Available")
    donor_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    donor_name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def current_user():
    user_id = request.headers.get("X-User-ID")
    return db.session.get(User, int(user_id)) if user_id and user_id.isdigit() else None

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "message": "FoodShare API is running"})

@app.post("/api/register")
def register():
    data = request.get_json() or {}
    name, email, password = data.get("name", "").strip(), data.get("email", "").strip().lower(), data.get("password", "")
    role = data.get("role", "donor")
    if not name or not email or len(password) < 6:
        return jsonify({"error": "Enter your name, valid email and password (at least 6 characters)."}), 400
    if role not in ("donor", "ngo"):
        return jsonify({"error": "Invalid account type."}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered. Please log in."}), 409
    user = User(name=name, email=email, password=generate_password_hash(password), role=role)
    db.session.add(user)
    db.session.commit()
    return jsonify({"id": user.id, "name": user.name, "email": user.email, "role": user.role}), 201

@app.post("/api/login")
def login():
    data = request.get_json() or {}
    user = User.query.filter_by(email=data.get("email", "").strip().lower()).first()
    if not user or not check_password_hash(user.password, data.get("password", "")):
        return jsonify({"error": "Incorrect email or password."}), 401
    return jsonify({"id": user.id, "name": user.name, "email": user.email, "role": user.role})

@app.get("/api/donations")
def donations():
    rows = Donation.query.order_by(Donation.created_at.desc()).all()
    return jsonify([{
        "id": d.id, "food_name": d.food_name, "quantity": d.quantity,
        "location": d.location, "expiry": d.expiry, "notes": d.notes,
        "status": d.status, "donor_name": d.donor_name, "donor_id": d.donor_id
    } for d in rows])

@app.post("/api/donations")
def add_donation():
    user = current_user()
    if not user:
        return jsonify({"error": "Please log in again."}), 401
    if user.role != "donor":
        return jsonify({"error": "Only donor accounts can add donations."}), 403
    data = request.get_json() or {}
    required = ["food_name", "quantity", "location", "expiry"]
    if any(not str(data.get(k, "")).strip() for k in required):
        return jsonify({"error": "Please complete all required fields."}), 400
    donation = Donation(
        food_name=data["food_name"].strip(), quantity=data["quantity"].strip(),
        location=data["location"].strip(), expiry=data["expiry"].strip(),
        notes=data.get("notes", "").strip(), donor_id=user.id, donor_name=user.name
    )
    db.session.add(donation)
    db.session.commit()
    return jsonify({"message": "Donation published!", "id": donation.id}), 201

@app.post("/api/donations/<int:donation_id>/claim")
def claim_donation(donation_id):
    user = current_user()
    if not user:
        return jsonify({"error": "Please log in again."}), 401
    if user.role != "ngo":
        return jsonify({"error": "Only NGO accounts can request food."}), 403
    donation = db.session.get(Donation, donation_id)
    if not donation:
        return jsonify({"error": "Donation not found."}), 404
    if donation.status != "Available":
        return jsonify({"error": "This donation is no longer available."}), 409
    donation.status = "Requested by " + user.name
    db.session.commit()
    return jsonify({"message": "Request submitted successfully."})

@app.get("/api/my-donations")
def my_donations():
    user = current_user()
    if not user:
        return jsonify({"error": "Please log in again."}), 401
    rows = Donation.query.filter_by(donor_id=user.id).order_by(Donation.created_at.desc()).all()
    return jsonify([{"id": d.id, "food_name": d.food_name, "quantity": d.quantity,
        "location": d.location, "expiry": d.expiry, "status": d.status} for d in rows])

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
