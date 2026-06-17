from flask import Flask, request, jsonify
import razorpay
import json
import os

app = Flask(__name__)

# 🔐 Razorpay Keys
KEY_ID = "rzp_test_xxxx"
KEY_SECRET = "xxxx"

client = razorpay.Client(auth=(KEY_ID, KEY_SECRET))

DB = "db.json"

# ================= DB =================
def load_db():
    if not os.path.exists(DB):
        return {"users": {}, "bots": []}
    with open(DB) as f:
        return json.load(f)

def save_db(data):
    with open(DB, "w") as f:
        json.dump(data, f, indent=4)

# ================= AUTH =================
@app.route("/login", methods=["POST"])
def login():
    email = request.json["email"]
    db = load_db()

    if email not in db["users"]:
        db["users"][email] = {"plan": "FREE"}

    save_db(db)
    return jsonify({"status": "ok"})

# ================= GET BOTS =================
@app.route("/bots", methods=["GET"])
def get_bots():
    db = load_db()
    return jsonify(db["bots"])

# ================= ADD BOT (ADMIN) =================
@app.route("/add_bot", methods=["POST"])
def add_bot():
    admin_key = request.json["admin_key"]

    if admin_key != "ADMIN123":
        return jsonify({"error": "Unauthorized"})

    bot = {
        "name": request.json["name"],
        "desc": request.json["desc"],
        "code": request.json["code"]
    }

    db = load_db()
    db["bots"].append(bot)
    save_db(db)

    return jsonify({"status": "added"})

# ================= PAYMENT =================
@app.route("/create_order", methods=["POST"])
def create_order():
    data = request.json

    order = client.order.create({
        "amount": data["amount"] * 100,
        "currency": "INR"
    })

    return jsonify({"order_id": order["id"], "key": KEY_ID})

@app.route("/verify", methods=["POST"])
def verify():
    data = request.json

    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": data["order_id"],
            "razorpay_payment_id": data["payment_id"],
            "razorpay_signature": data["signature"]
        })

        db = load_db()
        email = data["email"]
        plan = data["plan"]

        db["users"][email]["plan"] = plan
        save_db(db)

        return jsonify({"status": "ok"})
    except:
        return jsonify({"status": "fail"})

@app.route("/plan", methods=["POST"])
def plan():
    db = load_db()
    email = request.json["email"]
    return jsonify({"plan": db["users"].get(email, {}).get("plan")})

# ================= RUN =================
app.run(host="0.0.0.0", port=10000)