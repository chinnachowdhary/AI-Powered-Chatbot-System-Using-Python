import os
import sqlite3
from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from chatbot.chatbot_logic import get_chatbot_response  # Ensure this is correctly implemented
from PIL import Image, ImageDraw  # For AI image generation (placeholder)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = "your_strong_secret_key"  # Change this to a strong secret key

# Configure upload and output folders
BASE_DIR = os.getcwd()
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "outputs")

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER

# Initialize database
def init_db():
    with sqlite3.connect("users.db") as conn:
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                          id INTEGER PRIMARY KEY AUTOINCREMENT,
                          username TEXT UNIQUE NOT NULL,
                          password TEXT NOT NULL)''')
        conn.commit()

init_db()

# User Authentication Routes
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        
        with sqlite3.connect("users.db") as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
                conn.commit()
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                return "Username already exists.", 400
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        with sqlite3.connect("users.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            
            if result and check_password_hash(result[0], password):
                session["user"] = username
                return redirect(url_for("home"))
            else:
                return "Invalid credentials.", 401
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# Flask Routes
@app.route('/')
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template('index.html', user=session["user"])

@app.route('/chat', methods=['POST'])
def chat():
    if "user" not in session:
        return jsonify({'response': "Please log in to use the chatbot."})
    
    user_message = request.json.get('message')
    message_lower = user_message.lower()
    
    # Check if user requests AI image generation
    if "generate" in message_lower and "image" in message_lower:
        success, output = generate_ai_image(user_message)
        if success:
            response_message = (
                f"AI image generated. Download it "
                f"<a href='/download/{os.path.basename(output)}'>here</a>."
            )
        else:
            response_message = f"Error generating AI image: {output}"
        return jsonify({'response': response_message})
    
    bot_response = get_chatbot_response(user_message)
    return jsonify({'response': bot_response})

@app.route('/download/<path:filename>', methods=['GET'])
def download_file(filename):
    return send_from_directory(app.config["OUTPUT_FOLDER"], filename, as_attachment=True)

def generate_ai_image(command):
    try:
        img = Image.new('RGB', (400, 200), color=(73, 109, 137))
        d = ImageDraw.Draw(img)
        d.text((10, 90), f"AI Image: {command}", fill=(255, 255, 0))
        output_file = os.path.join(app.config["OUTPUT_FOLDER"], "ai_image.png")
        img.save(output_file)
        return True, output_file
    except Exception as e:
        return False, str(e)

if __name__ == '__main__':
    app.run(debug=True)
