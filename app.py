
from flask import Flask, jsonify, render_template, request
from database import (
    init_db,
    add_emergency_contact,
    get_emergency_contacts,
    delete_emergency_contact
)
from datetime import datetime, timezone
import sqlite3

app = Flask(__name__)

# Initialize database
init_db()


# --------------------------------
# HOME PAGE
# --------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------
# DASHBOARD PAGE
# --------------------------------

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# --------------------------------
# JOURNEY PAGE
# --------------------------------

@app.route("/journey")
def journey():
    return render_template("journey.html")


# --------------------------------
# BACKEND HEALTH CHECK
# --------------------------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "success": True,
        "application": "SafeHer AI",
        "message": "Backend is running successfully"
    }), 200


# --------------------------------
# ADD EMERGENCY CONTACT
# --------------------------------

@app.route("/api/contacts", methods=["POST"])
def add_contact():

    data = request.get_json(silent=True) or {}

    name = data.get("name")
    phone = data.get("phone")
    relationship = data.get("relationship", "")

    # Validate input
    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "success": False,
            "message": "Contact name is required"
        }), 400

    if not isinstance(phone, str) or not phone.strip():
        return jsonify({
            "success": False,
            "message": "Phone number is required"
        }), 400

    if not isinstance(relationship, str):
        return jsonify({
            "success": False,
            "message": "Relationship must be text"
        }), 400

    name = name.strip()
    phone = phone.strip()
    relationship = relationship.strip()

    if len(name) > 100 or len(phone) > 20 or len(relationship) > 50:
        return jsonify({
            "success": False,
            "message": "One or more fields are too long"
        }), 400

    created_at = datetime.now(timezone.utc).isoformat()

    try:

        contact_id = add_emergency_contact(
            name,
            phone,
            relationship,
            created_at
        )

        return jsonify({
            "success": True,
            "message": "Emergency contact added successfully",
            "contact_id": contact_id
        }), 201

    except sqlite3.IntegrityError:

        return jsonify({
            "success": False,
            "message": "This phone number is already registered"
        }), 409


# --------------------------------
# GET ALL EMERGENCY CONTACTS
# --------------------------------

@app.route("/api/contacts", methods=["GET"])
def view_contacts():

    contacts = get_emergency_contacts()

    return jsonify({
        "success": True,
        "count": len(contacts),
        "contacts": contacts
    }), 200


# --------------------------------
# DELETE EMERGENCY CONTACT
# --------------------------------

@app.route("/api/contacts/<int:contact_id>", methods=["DELETE"])
def remove_contact(contact_id):

    deleted = delete_emergency_contact(contact_id)

    if not deleted:

        return jsonify({
            "success": False,
            "message": "Contact not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Emergency contact deleted successfully"
    }), 200


# --------------------------------
# RUN FLASK SERVER
# --------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
