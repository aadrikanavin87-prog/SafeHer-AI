from notifications import send_emergency_alert
from flask import Flask, jsonify, render_template, request
from database import (
    init_db,
    add_emergency_contact,
    get_emergency_contacts,
    delete_emergency_contact,
    create_emergency,
    get_emergency,
    save_location,
    log_notification
)
from datetime import datetime, timezone
import sqlite3
import math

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
# SIMULATE EMERGENCY ALERTS



@app.route("/api/sos", methods=["POST"])
def trigger_sos():

    data = request.get_json(silent=True) or {}

    reason = data.get("reason")
    latitude = data.get("latitude")
    longitude = data.get("longitude")

    # Validate emergency reason

    if not isinstance(reason, str) or not reason.strip():

        return jsonify({
            "success": False,
            "message": "Emergency reason is required"
        }), 400

    reason = reason.strip()

    if len(reason) > 500:

        return jsonify({
            "success": False,
            "message": "Emergency reason is too long"
        }), 400

    # Validate GPS coordinates

    if (
        isinstance(latitude, bool)
        or isinstance(longitude, bool)
        or not isinstance(latitude, (int, float))
        or not isinstance(longitude, (int, float))
        or not math.isfinite(latitude)
        or not math.isfinite(longitude)
    ):

        return jsonify({
            "success": False,
            "message": "Valid GPS coordinates are required"
        }), 400

    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):

        return jsonify({
            "success": False,
            "message": "GPS coordinates are out of range"
        }), 400

    created_at = datetime.now(timezone.utc).isoformat()

    try:

        # 1. Save emergency in database

        emergency_id = create_emergency(
            reason,
            latitude,
            longitude,
            created_at,
            "active",
            "simulated"
        )

        # 2. Save GPS location

        save_location(
            emergency_id,
            None,
            latitude,
            longitude,
            created_at
        )

        # 3. Prepare emergency information

        emergency = {
            "id": emergency_id,
            "reason": reason,
            "latitude": latitude,
            "longitude": longitude
        }

        # 4. Retrieve saved emergency contacts

        contacts = get_emergency_contacts()

        # 5. Generate simulated alerts

        notifications = send_emergency_alert(
            contacts,
            emergency
        )

        # 6. Save notification logs

        for notification in notifications:

            log_notification(
                emergency_id,
                None,
                notification["phone"],
                notification["message"],
                "simulated",
                created_at
            )

        # 7. Return SOS response

        return jsonify({
            "success": True,
            "message": "Emergency recorded successfully",
            "emergency_id": emergency_id,
            "status": "active",
            "notification_status": (
                "simulated" if contacts else "no_contacts"
            ),
            "contacts_notified": len(notifications),
            "notifications": notifications
        }), 201

    except sqlite3.Error:

        app.logger.exception("SOS database operation failed")

        return jsonify({
            "success": False,
            "message": "Database error while recording emergency"
        }), 500


# --------------------------------
# RUN FLASK SERVER
# --------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
