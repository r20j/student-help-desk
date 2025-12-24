from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import os
import sqlite3
from datetime import datetime

# Import ALL blueprints
from routes.auth import auth_bp
from routes.notes import notes_bp
from routes.doubts import doubts_bp  # This includes Gemini AI

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

CORS(app)

# ========== DATABASE SETUP ==========
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    cursor = db.cursor()
    
    # Create users table (simple version)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)
    
    # Create notes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            filepath TEXT,
            description TEXT,
            subject TEXT DEFAULT 'general',
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    db.commit()
    db.close()

# Initialize database
init_db()

# ========== REGISTER ALL BLUEPRINTS ==========
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(notes_bp, url_prefix='/api/notes')
app.register_blueprint(doubts_bp, url_prefix='/api/doubts')  # Gemini AI included here

print("=" * 60)
print("🚀 STUDENT HELP DESK WITH GEMINI AI")
print("=" * 60)
print("✅ Registered Blueprints:")
print("   ├── /api/auth     (Authentication)")
print("   ├── /api/notes    (Notes Management)")
print("   └── /api/doubts   (Gemini AI Doubts System) 🤖")
print("")

# ========== BASIC ROUTES ==========
@app.route("/")
def home():
    """Serve the main application"""
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    """Dashboard route"""
    return render_template("index.html")

@app.route("/teacher")
def teacher_portal():
    """Teacher portal (optional)"""
    return render_template("teacher_dashboard.html")

# ========== SYSTEM ENDPOINTS ==========
@app.route("/api/test", methods=["GET"])
def test():
    """Simple test endpoint"""
    return jsonify({
        "success": True,
        "message": "🚀 API is working with Gemini AI!",
        "service": "Student Help Desk Portal",
        "version": "3.0.0",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "features": ["Authentication", "Notes Management", "Gemini AI Doubts"]
    })

@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Student Help Desk Portal",
        "database": "connected" if os.path.exists("database.db") else "missing",
        "uploads_folder": "exists" if os.path.exists("uploads") else "missing",
        "doubts_file": "exists" if os.path.exists("doubts.json") else "missing",
        "ai_system": "Gemini AI 🤖"
    })

@app.route("/api/status", methods=["GET"])
def status():
    """API status and endpoints information"""
    return jsonify({
        "status": "running",
        "ai_enabled": True,
        "ai_provider": "Google Gemini",
        "endpoints": {
            "auth": {
                "login": "POST /api/auth/login",
                "signup": "POST /api/auth/signup"
            },
            "notes": {
                "upload": "POST /api/notes/upload",
                "files": "GET /api/notes/files",
                "download": "GET /api/notes/download/<filename>"
            },
            "doubts": {
                "list": "GET /api/doubts/list",
                "submit": "POST /api/doubts/submit",
                "test_gemini": "GET /api/doubts/test_gemini",
                "upvote": "POST /api/doubts/upvote/<doubt_id>/<answer_id>",
                "resolve": "PUT /api/doubts/resolve/<doubt_id>"
            },
            "system": {
                "test": "GET /api/test",
                "health": "GET /api/health",
                "status": "GET /api/status"
            }
        }
    })

# ========== FILE SERVING ==========
@app.route("/uploads/<filename>")
def serve_uploaded_file(filename):
    """Serve uploaded files"""
    try:
        file_path = os.path.join("uploads", filename)
        if os.path.exists(file_path):
            return send_file(file_path)
        else:
            return jsonify({"success": False, "message": "File not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

# ========== ERROR HANDLERS ==========
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "success": False,
        "error": "Resource not found",
        "message": "The requested endpoint does not exist",
        "available_endpoints": [
            "/api/auth/login",
            "/api/auth/signup",
            "/api/notes/upload",
            "/api/notes/files",
            "/api/doubts/submit",
            "/api/doubts/list"
        ]
    }), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({
        "success": False,
        "error": "Internal server error",
        "message": "Something went wrong on our end",
        "ai_system": "Gemini AI may be unavailable"
    }), 500

# ========== INITIALIZATION ==========
def ensure_directories():
    """Ensure necessary directories and files exist"""
    # Create directories
    directories = ["uploads", "static", "templates"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Created/Verified: {directory}/")
    
    # Create empty doubts.json if not exists
    if not os.path.exists("doubts.json"):
        with open("doubts.json", "w") as f:
            f.write("[]")
        print("📄 Created: doubts.json")
    
    # Create database if not exists
    if not os.path.exists("database.db"):
        init_db()
        print("🗄️  Created: database.db")

# ========== MAIN EXECUTION ==========
if __name__ == "__main__":
    # Ensure all directories and files exist
    ensure_directories()
    
    print("\n" + "=" * 60)
    print("🌐 SERVER STARTING...")
    print("=" * 60)
    print(f"📁 Working Directory: {os.getcwd()}")
    print(f"📁 Database: {os.path.abspath('database.db')}")
    print(f"📁 Uploads: {os.path.abspath('uploads')}")
    print(f"📁 Doubts Data: {os.path.abspath('doubts.json')}")
    print(f"🤖 AI System: Google Gemini API")
    print("\n✅ Available at:")
    print(f"   http://localhost:5000")
    print(f"   http://127.0.0.1:5000")
    print("\n🔗 Quick Test Links:")
    print(f"   - Main App: http://localhost:5000")
    print(f"   - API Test: http://localhost:5000/api/test")
    print(f"   - Health: http://localhost:5000/api/health")
    print(f"   - Gemini Test: http://localhost:5000/api/doubts/test_gemini")
    print(f"   - Notes: http://localhost:5000/api/notes/files")
    print(f"   - Doubts: http://localhost:5000/api/doubts/list")
    print("=" * 60)
    print("💡 Submit a doubt at: http://localhost:5000 -> Doubts Section")
    print("=" * 60 + "\n")
    
    # Start the server
    app.run(host='0.0.0.0', port=5000, debug=True)