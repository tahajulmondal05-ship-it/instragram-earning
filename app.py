from flask import Flask, request, redirect, render_template
import string, random, sqlite3

app = Flask(__name__)

# ---------------- DATABASE SETUP ---------------- #

def init_db():
    conn = sqlite3.connect("database.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short TEXT UNIQUE,
            original TEXT,
            clicks INTEGER DEFAULT 0
        )
    """)
    conn.close()

# ---------------- SHORT CODE GENERATOR ---------------- #

def generate_unique_code():
    conn = sqlite3.connect("database.db")
    while True:
        short = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
        result = conn.execute("SELECT id FROM urls WHERE short=?", (short,)).fetchone()
        if not result:
            conn.close()
            return short

# ---------------- HOME ROUTE ---------------- #

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        original = request.form["url"]
        short = generate_unique_code()

        conn = sqlite3.connect("database.db")
        conn.execute("INSERT INTO urls (short, original) VALUES (?, ?)", (short, original))
        conn.commit()
        conn.close()

        return f"""
        <h3>Short URL Created:</h3>
        <a href='http://127.0.0.1:5000/{short}'>
        http://127.0.0.1:5000/{short}
        </a>
        """

    return render_template("index.html")

# ---------------- VIDEO PAGE ---------------- #

@app.route("/<short>")
def redirect_to_video(short):
    conn = sqlite3.connect("database.db")
    result = conn.execute("SELECT original FROM urls WHERE short=?", (short,)).fetchone()
    conn.close()

    if result:
        return render_template("video_page.html", short=short)
    return "Link not found"

# ---------------- FINAL REDIRECT ---------------- #

@app.route("/go/<short>")
def final_redirect(short):
    conn = sqlite3.connect("database.db")
    result = conn.execute("SELECT original FROM urls WHERE short=?", (short,)).fetchone()

    if result:
        conn.execute("UPDATE urls SET clicks = clicks + 1 WHERE short=?", (short,))
        conn.commit()
        conn.close()
        return redirect(result[0])

    conn.close()
    return "Invalid Link"

# ---------------- ADMIN PANEL ---------------- #

@app.route("/admin")
def admin():
    conn = sqlite3.connect("database.db")
    data = conn.execute("SELECT short, original, clicks FROM urls").fetchall()
    conn.close()
    return render_template("admin.html", data=data)

# ---------------- RUN APP ---------------- #

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
