from flask import Flask, request, jsonify, session
from flask_cors import CORS
import json, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "MY_SECRET_KEY_123"
CORS(app, supports_credentials=True)

USERS_FILE = "users.json"


# Load users
def load_users():
    if not os.path.exists(USERS_FILE):
        return {"users": []}
    with open(USERS_FILE, "r") as f:
        return json.load(f)


# Save users
def save_users(data):
    with open(USERS_FILE, "w") as f:
        json.dump(data, f, indent=4)


# -------------------------
# SIGNUP
# -------------------------
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json

    fullname = data["fullname"]
    phone = data["phone"]
    email = data["email"]
    username = data["username"]
    password = data["password"]
    role = data.get("role", "Staff")

    users = load_users()

    # Check if username or phone already exists
    for u in users["users"]:
        if u["username"] == username or u["phone"] == phone:
            return jsonify({"ok": False, "msg": "User already exists"}), 400

    hashed_pw = generate_password_hash(password)

    new_user = {
        "fullname": fullname,
        "phone": phone,
        "email": email,
        "username": username,
        "password": hashed_pw,
        "role": role
    }

    users["users"].append(new_user)
    save_users(users)

    return jsonify({"ok": True, "msg": "Account created successfully!"})


# -------------------------
# LOGIN
# -------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username_or_phone = data["username"]
    password = data["password"]

    users = load_users()

    for u in users["users"]:
        if u["username"] == username_or_phone or u["phone"] == username_or_phone:
            if check_password_hash(u["password"], password):
                session["user"] = u["username"]
                return jsonify({"ok": True, "msg": "Login successful!"})
            else:
                return jsonify({"ok": False, "msg": "Incorrect password"}), 400

    return jsonify({"ok": False, "msg": "User not found"}), 404


# -------------------------
# LOGOUT
# -------------------------
@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"ok": True, "msg": "Logged out successfully"})


# -------------------------
# CHECK SESSION
# -------------------------
@app.route("/check", methods=["GET"])
def check():
    if "user" in session:
        return jsonify({"logged_in": True})
    return jsonify({"logged_in": False})


# Run locally
if __name__ == "__main__":
    app.run()
