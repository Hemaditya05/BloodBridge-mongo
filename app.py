from pymongo import MongoClient
from bson import ObjectId
from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime
import uuid
import os
from dotenv import load_dotenv # Add this
load_dotenv() # Load environment variables from .env file
app = Flask(__name__)
app.secret_key = "your_secret_key"  # Needed for flash messages
 
# Initialize MongoDB (Atlas)
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise RuntimeError("MONGO_URI env var not set")

client = MongoClient(MONGO_URI)
db = client["bloodbridge"]
users_table = db["users"]
requests_table = db["requests"]

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]
        blood_type = request.form["blood_type"]

        existing = users_table.find_one({"email": email})
        if existing:
            flash("Email already exists! Please log in.")
            return redirect(url_for("login"))

        users_table.insert_one({
            "email": email,
            "fullname": fullname,
            "password": password,
            "blood_type": blood_type
        })

        session["user"] = {"fullname": fullname, "email": email, "blood_type": blood_type}
        flash("Registration successful! Please log in.")
        return redirect(url_for("confirm"))

    return render_template("register.html")


@app.route("/confirm")
def confirm():
    user = session.get("user")
    return render_template("confirmation.html", user=user)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = users_table.find_one({"email": email})
        if user and user.get("password") == password:
            session["user"] = {
                "fullname": user.get("fullname", ""),
                "email": user.get("email", email),
                "blood_type": user.get("blood_type", "")
            }
            return redirect(url_for("dashboard"))

        flash("Invalid login credentials!")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    # Show pending requests matching logged-in user's blood type
    cursor = requests_table.find({"blood_type": user["blood_type"], "status": "pending"})
    request_data = list(cursor)

    # Convert Mongo ObjectId to string for templates/URLs
    for r in request_data:
        r["_id"] = str(r["_id"])

    return render_template("dashboard.html", user=user, requests=request_data)


@app.route("/request", methods=["GET", "POST"])
def req():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":
        location = request.form["location"]
        blood_type = request.form["blood_type"]
        urgency = request.form["urgency"]

        requests_table.insert_one({
            "requester_email": user["email"],
            "blood_type": blood_type,
            "location": location,
            "urgency": urgency,
            "status": "pending",
            "date": datetime.utcnow().isoformat()
        })

        flash("Blood request submitted!")
        return redirect(url_for("dashboard"))

    return render_template("request.html", user=user)


@app.route("/respond/<request_id>")
def respond(request_id):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    # request_id is Mongo _id in string form
    try:
        req_oid = ObjectId(request_id)
    except Exception:
        flash("Invalid request id!")
        return redirect(url_for("dashboard"))

    request_data = requests_table.find_one({"_id": req_oid})
    if not request_data:
        flash("Request not found!")
        return redirect(url_for("dashboard"))

    requester_email = request_data.get("requester_email")
    requester_data = users_table.find_one({"email": requester_email}) or {}

    # Make ids/template-friendly
    request_data["_id"] = str(request_data["_id"])
    if requester_data.get("_id"):
        requester_data["_id"] = str(requester_data["_id"])

    return render_template(
        "respond.html",
        request_data=request_data,
        requester_data=requester_data,
        request_id=request_id
    )


@app.route("/donate-blood/<request_id>", methods=["POST"])
def donate_blood(request_id):
    try:
        req_oid = ObjectId(request_id)
    except Exception:
        flash("Invalid request id!")
        return redirect(url_for("dashboard"))

    requests_table.update_one(
        {"_id": req_oid},
        {"$set": {"status": "donated"}}
    )
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)