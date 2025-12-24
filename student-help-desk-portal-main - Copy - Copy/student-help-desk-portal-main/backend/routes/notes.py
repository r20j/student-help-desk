from flask import Blueprint, request, jsonify, send_file
import os
import json
from datetime import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
import pickle

notes_bp = Blueprint("notes", __name__)

# File upload settings
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "..", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'pptx', 'zip'}

# Google Drive API Settings (Optional - for advanced feature)
SCOPES = ['https://www.googleapis.com/auth/drive.file']
CLIENT_SECRET_FILE = 'client_secret.json'  # You'll create this from Google Cloud Console
CREDENTIALS_FILE = 'token.pickle'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_info(filename):
    """Get file information for display"""
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(file_path):
        size = os.path.getsize(file_path)
        created = datetime.fromtimestamp(os.path.getctime(file_path))
        
        # Convert size to readable format
        if size < 1024:
            size_str = f"{size} bytes"
        elif size < 1024*1024:
            size_str = f"{size/1024:.1f} KB"
        else:
            size_str = f"{size/(1024*1024):.1f} MB"
            
        return {
            "name": filename,
            "size": size_str,
            "uploaded": created.strftime("%d %b %Y, %I:%M %p"),
            "type": filename.rsplit('.', 1)[1].lower() if '.' in filename else 'file'
        }
    return None

# ================= UPLOAD FILE =================
@notes_bp.route("/upload", methods=["POST"])
def upload_note():
    try:
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No file provided"}), 400

        file = request.files["file"]
        description = request.form.get("description", "")

        if file.filename == "":
            return jsonify({"success": False, "message": "No file selected"}), 400

        if not allowed_file(file.filename):
            return jsonify({
                "success": False, 
                "message": f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400

        # Save file locally
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        # Optional: Upload to Google Drive (if configured)
        drive_url = None
        try:
            drive_url = upload_to_google_drive(file_path, file.filename, description)
        except:
            pass  # Google Drive upload is optional

        return jsonify({
            "success": True,
            "message": "File uploaded successfully",
            "filename": file.filename,
            "description": description,
            "drive_url": drive_url,
            "local_url": f"/api/notes/download/{file.filename}"
        }), 200

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ================= GET UPLOADED FILES =================
@notes_bp.route("/files", methods=["GET"])
def get_uploaded_files():
    try:
        files = []
        for filename in os.listdir(UPLOAD_FOLDER):
            if os.path.isfile(os.path.join(UPLOAD_FOLDER, filename)):
                file_info = get_file_info(filename)
                if file_info:
                    files.append(file_info)
        
        # Sort by upload date (newest first)
        files.sort(key=lambda x: x["name"], reverse=False)
        
        return jsonify({
            "success": True,
            "files": files,
            "count": len(files)
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ================= DOWNLOAD FILE =================
@notes_bp.route("/download/<filename>", methods=["GET"])
def download_note(filename):
    try:
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        return jsonify({"success": False, "message": "File not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ================= DELETE FILE =================
@notes_bp.route("/delete/<filename>", methods=["DELETE"])
def delete_note(filename):
    try:
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return jsonify({"success": True, "message": "File deleted successfully"})
        return jsonify({"success": False, "message": "File not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ================= GOOGLE DRIVE INTEGRATION (OPTIONAL) =================
def upload_to_google_drive(file_path, filename, description=""):
    """Upload file to Google Drive - Optional feature"""
    creds = None
    
    # Load credentials if exists
    if os.path.exists(CREDENTIALS_FILE):
        with open(CREDENTIALS_FILE, 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, skip Google Drive upload
    if not creds or not creds.valid:
        return None
    
    try:
        service = build('drive', 'v3', credentials=creds)
        
        file_metadata = {
            'name': filename,
            'description': description
        }
        
        media = MediaFileUpload(file_path, resumable=True)
        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, webViewLink'
        ).execute()
        
        return file.get('webViewLink')
    except Exception as e:
        print(f"Google Drive upload failed: {e}")
        return None