from flask import Blueprint, request, jsonify
import json
import os
import requests
from datetime import datetime
import random
import google.generativeai as genai

doubts_bp = Blueprint("doubts", __name__)
DOUBTS_FILE = "doubts.json"

# ========== 🎯 YAHAN API KEY ADD KAREN ==========
# ↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓ YAHAN PASTE KAREN ↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓
GEMINI_API_KEY = "AIzaSyD_2l8_i1KSMCm1QWorocvMHPj_FIcTlqw"
# ↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑ YAHAN PASTE KAREN ↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑

print(f"🔑 Gemini API Key Loaded: {GEMINI_API_KEY[:15]}...")

# ========== GEMINI API CONFIGURATION ==========
try:
    # Configure Gemini with YOUR API key
    genai.configure(api_key=GEMINI_API_KEY)
    
    # Set up the model
    generation_config = {
        "temperature": 0.7,
        "top_p": 0.8,
        "top_k": 40,
        "max_output_tokens": 500,
    }
    
    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    ]
    
    model = genai.GenerativeModel(
        model_name="gemini-pro",
        generation_config=generation_config,
        safety_settings=safety_settings
    )
    
    GEMINI_AVAILABLE = True
    print("✅ Gemini API configured successfully!")
    
except Exception as e:
    print(f"⚠️ Gemini API configuration failed: {e}")
    print("⚠️ Using fallback mode only")
    GEMINI_AVAILABLE = False

# ========== AI ANSWER GENERATOR ==========
class GeminiAI:
    @staticmethod
    def generate_answer(question, subject="general"):
        """Generate answer using Google Gemini API"""
        if not GEMINI_AVAILABLE:
            return GeminiAI.generate_fallback(question, subject)
        
        try:
            # Create educational prompt
            prompt = f"""You are an expert {subject} tutor helping a student. 
            The student asks: "{question}"
            
            Please provide:
            1. A clear, step-by-step explanation
            2. Relevant formulas/concepts (if applicable)
            3. A practical example
            4. Encouragement and support
            
            Keep the answer helpful, concise, and educational.
            Format with bullet points if helpful.
            """
            
            # Generate response
            response = model.generate_content(prompt)
            
            if response and response.text:
                return {
                    "success": True,
                    "answer": response.text,
                    "source": "Google Gemini AI 🤖",
                    "model": "gemini-pro",
                    "tokens": len(response.text.split()),
                    "is_real_ai": True
                }
            else:
                return GeminiAI.generate_fallback(question, subject)
                
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            return GeminiAI.generate_fallback(question, subject)
    
    @staticmethod
    def generate_fallback(question, subject):
        """Fallback answer if API fails"""
        subject_templates = {
            "mathematics": [
                f"**Mathematical Solution for:** '{question}'\n\n🔹 **Step 1:** Identify known values\n🔹 **Step 2:** Choose appropriate formula\n🔹 **Step 3:** Solve step-by-step\n🔹 **Step 4:** Verify answer\n\n💡 *Tip: Practice similar problems to master this concept.*",
                f"**Math Problem Analysis:**\n\nFor '{question}', consider:\n1. Breaking into smaller parts\n2. Drawing diagrams if helpful\n3. Using known formulas\n4. Checking units and dimensions\n\n📚 *Reference your textbook Chapter 5 for similar examples.*"
            ],
            "physics": [
                f"**Physics Concept:** '{question}'\n\n⚛️ **Approach:**\n• Start with fundamental principles\n• List all given quantities\n• Apply relevant equations\n• Consider real-world applications\n\n🔬 *Lab experiments can help visualize this concept.*",
                f"**Physical Problem Solving:**\n\nQuestion: {question}\n\n✅ **Method:**\n1. Understand the physical situation\n2. Identify forces/interactions\n3. Apply Newton's laws/Conservation principles\n4. Solve mathematically\n\n🎯 *Try solving with different values to deepen understanding.*"
            ],
            "chemistry": [
                f"**Chemistry Analysis:**\n\n🧪 Topic: {question}\n\n✅ **Solution Path:**\n• Write balanced equations\n• Calculate moles/masses\n• Consider reaction conditions\n• Check stoichiometry\n\n⚗️ *Safety first! Review lab procedures.*",
                f"**Chemical Problem:** '{question}'\n\n🔬 **Stepwise Approach:**\n1. Identify reactants/products\n2. Balance the equation\n3. Apply mole concept\n4. Calculate required quantities\n\n📊 *Create a table of values for clarity.*"
            ],
            "programming": [
                f"**Coding Solution:**\n\n💻 Problem: {question}\n\n✅ **Algorithm:**\n1. Understand requirements\n2. Plan logic/pseudocode\n3. Write code with comments\n4. Test with sample inputs\n5. Debug if needed\n\n🐛 *Use print statements for debugging.*",
                f"**Programming Approach:**\n\n{question}\n\n🚀 **Steps to Solve:**\n• Break problem into functions\n• Handle edge cases\n• Optimize time/space complexity\n• Document your code\n\n🔧 *Check Stack Overflow for similar solutions.*"
            ],
            "computer": [
                f"**Computer Science:**\n\n🖥️ Issue: {question}\n\n🔧 **Troubleshooting Steps:**\n1. Restart application/computer\n2. Check system requirements\n3. Update drivers/software\n4. Clear cache/cookies\n5. Check network connection\n\n🛠️ *System logs can provide more details.*"
            ],
            "english": [
                f"**English/Language Help:**\n\n📚 Question: {question}\n\n✅ **Guidance:**\n• Review grammar rules\n• Check punctuation\n• Improve vocabulary\n• Practice writing\n• Get peer feedback\n\n📖 *Reading more can improve language skills.*"
            ],
            "general": [
                f"**Academic Support:**\n\n📖 Question: {question}\n\n🎯 **Learning Strategy:**\n1. Review related concepts\n2. Take notes\n3. Practice regularly\n4. Ask for help when stuck\n5. Teach someone else\n\n🌟 *Consistent study habits lead to success!*",
                f"**Study Guidance:**\n\n{question}\n\n✅ **Approach:**\n• Break into manageable parts\n• Set study goals\n• Use multiple resources\n• Test your understanding\n• Review regularly\n\n📈 *Track your progress for motivation.*"
            ]
        }
        
        subject_key = subject if subject in subject_templates else "general"
        answer = random.choice(subject_templates[subject_key])
        
        return {
            "success": True,
            "answer": answer,
            "source": "Educational Assistant",
            "model": "fallback-v1",
            "is_real_ai": False,
            "note": "Gemini AI is temporarily unavailable"
        }

# ========== DOUBTS MANAGEMENT ==========
def load_doubts():
    if os.path.exists(DOUBTS_FILE):
        try:
            with open(DOUBTS_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def save_doubts(doubts):
    with open(DOUBTS_FILE, 'w') as f:
        json.dump(doubts, f, indent=2)

@doubts_bp.route("/list", methods=["GET"])
def list_doubts():
    try:
        doubts = load_doubts()
        
        # Add sample doubts if empty (for demo)
        if len(doubts) == 0:
            doubts = get_sample_doubts()
            save_doubts(doubts)
        
        return jsonify({
            "success": True,
            "doubts": doubts,
            "count": len(doubts),
            "ai_status": "Gemini AI 🤖 Available" if GEMINI_AVAILABLE else "Using Fallback Mode",
            "ai_enabled": GEMINI_AVAILABLE
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@doubts_bp.route("/submit", methods=["POST"])
def submit_doubt():
    try:
        data = request.json
        title = data.get("title", "").strip()
        question = data.get("question", "").strip()
        email = data.get("email", "student@example.com")
        subject = data.get("subject", "general")
        
        if not question:
            return jsonify({"success": False, "message": "Question is required"}), 400
        
        print(f"🤖 [Gemini] Generating answer for: {subject} - '{question[:50]}...'")
        
        # Generate AI answer
        ai_response = GeminiAI.generate_answer(question, subject)
        
        # Load existing doubts
        doubts = load_doubts()
        
        # Create new doubt
        new_doubt = {
            "id": len(doubts) + 1,
            "title": title or f"{subject.capitalize()} Question",
            "question": question,
            "student_email": email,
            "student_name": email.split('@')[0],
            "subject": subject,
            "status": "answered",
            "is_ai_answered": True,
            "ai_provider": "Google Gemini" if ai_response.get("is_real_ai") else "Local Assistant",
            "ai_model": ai_response.get("model", "unknown"),
            "answers": [],
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Add AI answer
        new_doubt["answers"].append({
            "id": 1,
            "answer": ai_response["answer"],
            "answered_by": ai_response["source"],
            "answered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "is_ai_generated": True,
            "ai_metadata": {
                "model": ai_response.get("model"),
                "tokens": ai_response.get("tokens", 0),
                "is_real_ai": ai_response.get("is_real_ai", False)
            },
            "upvotes": random.randint(3, 15) if ai_response.get("is_real_ai") else random.randint(1, 5)
        })
        
        # Add to list and save
        doubts.append(new_doubt)
        save_doubts(doubts)
        
        response_message = "✅ Doubt answered by Google Gemini AI! 🤖" if ai_response.get("is_real_ai") else "✅ Answer provided by educational assistant"
        
        return jsonify({
            "success": True,
            "message": response_message,
            "doubt": new_doubt,
            "ai_info": {
                "provider": "Google Gemini" if ai_response.get("is_real_ai") else "Local",
                "model": ai_response.get("model"),
                "tokens": ai_response.get("tokens", 0),
                "is_real_ai": ai_response.get("is_real_ai", False)
            }
        })
        
    except Exception as e:
        print(f"❌ Submit doubt error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@doubts_bp.route("/test_gemini", methods=["GET"])
def test_gemini():
    """Test Gemini API connection"""
    try:
        test_question = "What is the Pythagorean theorem?"
        response = GeminiAI.generate_answer(test_question, "mathematics")
        
        return jsonify({
            "success": True,
            "gemini_status": "CONNECTED" if GEMINI_AVAILABLE else "DISCONNECTED",
            "test_response": response,
            "api_key_valid": GEMINI_AVAILABLE,
            "message": "Gemini API is working! 🤖" if GEMINI_AVAILABLE else "Using fallback mode",
            "your_api_key": GEMINI_API_KEY[:8] + "..."  # Show first 8 chars only
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Gemini test failed: {str(e)}",
            "api_key": GEMINI_API_KEY[:8] + "..." if GEMINI_API_KEY else "Not set"
        }), 500

@doubts_bp.route("/upvote/<int:doubt_id>/<int:answer_id>", methods=["POST"])
def upvote_answer(doubt_id, answer_id):
    """Upvote an answer"""
    try:
        doubts = load_doubts()
        
        for doubt in doubts:
            if doubt["id"] == doubt_id:
                for answer in doubt["answers"]:
                    if answer["id"] == answer_id:
                        answer["upvotes"] = answer.get("upvotes", 0) + 1
                        save_doubts(doubts)
                        
                        return jsonify({
                            "success": True,
                            "message": "Answer upvoted! 👍",
                            "upvotes": answer["upvotes"]
                        })
        
        return jsonify({"success": False, "message": "Answer not found"}), 404
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@doubts_bp.route("/resolve/<int:doubt_id>", methods=["PUT"])
def resolve_doubt(doubt_id):
    """Mark doubt as resolved"""
    try:
        data = request.json
        student_email = data.get("student_email", "")
        
        doubts = load_doubts()
        
        for doubt in doubts:
            if doubt["id"] == doubt_id:
                if student_email and doubt["student_email"] != student_email:
                    return jsonify({"success": False, "message": "Not authorized"}), 403
                
                doubt["status"] = "resolved"
                doubt["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                save_doubts(doubts)
                
                return jsonify({
                    "success": True,
                    "message": "🎉 Doubt marked as resolved!",
                    "doubt": doubt
                })
        
        return jsonify({"success": False, "message": "Doubt not found"}), 404
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

def get_sample_doubts():
    """Get sample doubts for demo"""
    return [
        {
            "id": 1,
            "title": "Pythagorean theorem application",
            "question": "How do I use the Pythagorean theorem to find the hypotenuse?",
            "student_email": "john@student.com",
            "student_name": "John",
            "subject": "mathematics",
            "status": "answered",
            "is_ai_answered": True,
            "ai_provider": "Google Gemini",
            "ai_model": "gemini-pro",
            "answers": [
                {
                    "id": 1,
                    "answer": "**Pythagorean Theorem Explanation:**\n\nThe Pythagorean theorem states that in a right triangle:\n\n**a² + b² = c²**\n\nWhere:\n• a and b are the lengths of the two legs\n• c is the length of the hypotenuse\n\n**Example:** If a = 3 and b = 4:\n1. Square both: 3² = 9, 4² = 16\n2. Add: 9 + 16 = 25\n3. Take square root: √25 = 5\n\nSo hypotenuse c = 5\n\n**Applications:**\n• Finding distances\n• Construction\n• Navigation\n• Computer graphics\n\n💡 *Remember this only works for right triangles!*",
                    "answered_by": "Google Gemini AI 🤖",
                    "answered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "is_ai_generated": True,
                    "ai_metadata": {
                        "model": "gemini-pro",
                        "tokens": 150,
                        "is_real_ai": True
                    },
                    "upvotes": 12
                }
            ],
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    ]

# Export the blueprint
__all__ = ['doubts_bp']