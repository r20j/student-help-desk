from flask import Blueprint, request, jsonify
from database.db import get_db

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"success": False, "message": "Email and password required"}), 400
    
    db = get_db()
    cursor = db.cursor()

    # Create table WITHOUT name column (simple version)
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT)"
    )

    try:
        cursor.execute(
            "INSERT INTO users (email, password) VALUES (?, ?)",
            (email, password)
        )
        db.commit()
        user_id = cursor.lastrowid
        db.close()
        
        return jsonify({
            "success": True,
            "message": "User registered successfully",
            "user_id": user_id,
            "email": email
        })
    except Exception as e:
        db.close()
        if "UNIQUE constraint failed" in str(e):
            return jsonify({"success": False, "message": "User already exists"}), 400
        return jsonify({"success": False, "message": str(e)}), 500

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"success": False, "message": "Email and password required"}), 400
    
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "SELECT id, email FROM users WHERE email=? AND password=?",
        (email, password)
    )

    user = cursor.fetchone()
    db.close()

    if user:
        return jsonify({
            "success": True,
            "message": "Login successful",
            "user": {
                "id": user["id"],
                "email": user["email"]
            }
        })
    return jsonify({"success": False, "message": "Invalid email or password"}), 401