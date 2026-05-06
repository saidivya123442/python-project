from flask import Flask, render_template, request, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

video_counts = {
    "forest": 6,
    "ocean": 3,
    "sky": 2,
    "night": 3
}

quotes = {
    "forest": [
        "🌲 Lost in the forest… where silence speaks.",
        "🌿 Every path leads deeper into your mind.",
        "🍃 Nature whispers what words cannot."
    ],
    "ocean": [
        "🌊 The ocean remembers everything you forget.",
        "🌅 Waves carry dreams beyond the horizon.",
        "💙 Dive deep… your thoughts live there."
    ],
    "sky": [
        "☁️ You weren’t meant to stay grounded.",
        "🌤 Your dreams belong to the sky.",
        "✨ Above you lies infinite possibility."
    ],
    "night": [
        "🌙 In the dark, your dreams shine brightest.",
        "🌌 The universe is inside your thoughts.",
        "⭐ Stars are just dreams that stayed."
    ]
}
def init_db():
    conn = sqlite3.connect("dreams.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dreams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            theme TEXT,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

def analyze_dream(text):
    text = text.lower()

    if "forest" in text or "tree" in text:
        return "forest"
    elif "ocean" in text or "water" in text:
        return "ocean"
    elif "sky" in text or "cloud" in text:
        return "sky"
    elif "night" in text or "galaxy" in text:
        return "night"
    else:
        return "forest"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/result", methods=["POST"])
def result():
    dream = request.form.get("dream", "")
    theme = analyze_dream(dream)

    conn = sqlite3.connect("dreams.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO dreams (text, theme, date) VALUES (?, ?, ?)",
                   (dream, theme, datetime.now()))
    conn.commit()
    conn.close()

    index = session.get(theme, 0)
    index = (index % video_counts[theme]) + 1
    session[theme] = index

    video = f"{theme}{index}.mp4"
    quote = quotes[theme][index % len(quotes[theme])]

    return render_template("result.html", video=video, quote=quote)

@app.route("/history")
def history():
    conn = sqlite3.connect("dreams.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM dreams ORDER BY id DESC")
    data = cursor.fetchall()
    conn.close()
    return render_template("history.html", data=data)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)