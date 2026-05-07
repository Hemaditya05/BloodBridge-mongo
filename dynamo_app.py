import os
import uuid
import boto3
from boto3.dynamodb.conditions import Key, Attr
from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Initialize DynamoDB using the EC2 IAM Role
# Boto3 automatically finds credentials via the Instance Profile
REGION = os.getenv("AWS_REGION", "ap-south-1")
dynamodb = boto3.resource('dynamodb', region_name=REGION)

# Get table names from env or use defaults
users_table = dynamodb.Table(os.getenv("USERS_TABLE", "users"))
requests_table = dynamodb.Table(os.getenv("REQUESTS_TABLE", "requests"))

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

        # Check if user exists
        response = users_table.get_item(Key={'email': email})
        if 'Item' in response:
            flash("Email already exists!")
            return redirect(url_for("login"))

        users_table.put_item(Item={
            "email": email,
            "fullname": fullname,
            "password": password,
            "blood_type": blood_type
        })

        session["user"] = {"fullname": fullname, "email": email, "blood_type": blood_type}
        return redirect(url_for("confirm"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        response = users_table.get_item(Key={'email': email})
        user = response.get('Item')

        if user and user.get("password") == password:
            session["user"] = {
                "fullname": user.get("fullname"),
                "email": user.get("email"),
                "blood_type": user.get("blood_type")
            }
            return redirect(url_for("dashboard"))

        flash("Invalid credentials!")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    # Scan for matching blood types that are pending
    response = requests_table.scan(
        FilterExpression=Attr('blood_type').eq(user["blood_type"]) & Attr('status').eq('pending')
    )
    request_data = response.get('Items', [])

    return render_template("dashboard.html", user=user, requests=request_data)

@app.route("/request", methods=["GET", "POST"])
def req():
    user = session.get("user")
    if not user: return redirect(url_for("login"))

    if request.method == "POST":
        req_id = str(uuid.uuid4())
        requests_table.put_item(Item={
            "request_id": req_id,
            "requester_email": user["email"],
            "blood_type": request.form["blood_type"],
            "location": request.form["location"],
            "urgency": request.form["urgency"],
            "status": "pending",
            "date": datetime.utcnow().isoformat()
        })
        flash("Request submitted!")
        return redirect(url_for("dashboard"))
    return render_template("request.html", user=user)

@app.route("/respond/<request_id>")
def respond(request_id):
    user = session.get("user")
    
    # Fetch request details
    req_response = requests_table.get_item(Key={'request_id': request_id})
    request_data = req_response.get('Item')

    if not request_data:
        return redirect(url_for("dashboard"))

    # Fetch requester details using the email stored in the request
    user_response = users_table.get_item(Key={'email': request_data['requester_email']})
    requester_data = user_response.get('Item', {})

    return render_template(
        "respond.html",
        request_data=request_data,
        requester_data=requester_data,
        request_id=request_id,
        user=user
    )

@app.route("/donate-blood/<request_id>", methods=["POST"])
def donate_blood(request_id):
    requests_table.update_item(
        Key={'request_id': request_id},
        UpdateExpression="SET #s = :val",
        ExpressionAttributeNames={'#s': 'status'},
        ExpressionAttributeValues={':val': 'donated'}
    )
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)