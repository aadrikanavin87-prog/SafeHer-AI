
from flask import Flask, jsonify, render_template

app = Flask(__name__)

# -----------------------------
# HOME PAGE
# -----------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# DASHBOARD PAGE
# -----------------------------

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# -----------------------------
# JOURNEY PAGE
# -----------------------------

@app.route("/journey")
def journey():
    return render_template("journey.html")


# -----------------------------
# BACKEND HEALTH CHECK
# -----------------------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "success": True,
        "application": "SafeHer AI",
        "message": "Backend is running successfully"
    })


# -----------------------------
# RUN FLASK SERVER
# -----------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
