import os
import sqlite3
from flask import Flask, request, render_template, redirect
from dotenv import load_dotenv
from anthropic import Anthropic

# -------------------------
# Load environment variables
# -------------------------
load_dotenv()
API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not API_KEY:
    raise ValueError("Please set the ANTHROPIC_API_KEY in your .env file")

# -------------------------
# Initialize Claude client
# -------------------------
client = Anthropic(api_key=API_KEY)

# -------------------------
# Initialize Flask app
# -------------------------
app = Flask(__name__)

# -------------------------
# Setup SQLite database
# -------------------------
DB_FILE = "database.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            claude_response TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_chat(user_message, claude_response):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO chat_history (user_message, claude_response)
        VALUES (?, ?)
    ''', (user_message, claude_response))
    conn.commit()
    conn.close()

def get_all_chats():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chat_history ORDER BY id ASC")
    chats = cursor.fetchall()
    conn.close()
    return chats

# -------------------------
# Claude API interaction
# -------------------------
def chat_with_claude(user_message):
    messages = [{"role": "user", "content": user_message}]
    response = client.messages.create(
        model="claude-2",
        max_tokens=500,
        temperature=0.7,
        messages=messages
    )
    return response.content

# -------------------------
# Flask routes
# -------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        user_message = request.form["message"]
        claude_reply = chat_with_claude(user_message)
        save_chat(user_message, claude_reply)
        return redirect("/")
    
    chats = get_all_chats()
    return render_template("index.html", chats=chats)

# -------------------------
# Run the app
# -------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
