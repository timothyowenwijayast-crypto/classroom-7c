
import os
from flask import Flask, render_template_string, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

users = {
    "guru": {
        "password": generate_password_hash("guru12345"),
        "role": "guru"
    },
    "siswa": {
        "password": generate_password_hash("siswa12345"),
        "role": "siswa"
    }
}

tasks = []
announcements = []

HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CLASSROOM 7C</title>
<style>
* {box-sizing:border-box}
body {
    margin:0;
    background:#090e1b;
    color:#eef2ff;
    font-family:Arial,sans-serif;
}
header {
    background:#121c31;
    padding:22px;
    border-bottom:1px solid #293650;
}
header h2 {margin:0;color:#9cafff}
main {max-width:900px;margin:35px auto;padding:20px}
.card {
    background:#151f35;
    border:1px solid #293650;
    border-radius:15px;
    padding:22px;
    margin-bottom:20px;
}
input,textarea {
    width:100%;
    padding:13px;
    margin:8px 0 15px;
    background:#0b1426;
    border:1px solid #354665;
    border-radius:8px;
    color:white;
}
button {
    background:#7967e8;
    color:white;
    border:0;
    padding:12px 20px;
    border-radius:8px;
    cursor:pointer;
}
a {color:#a8baff}
.muted {color:#9aa9c4}
</style>
</head>
<body>
<header>
<h2>◈ CLASSROOM 7C</h2>
</header>
<main>
{% if not username %}
<div class="card">
<h1>Selamat datang!</h1>
<p class="muted">Portal pembelajaran CLASSROOM 7C</p>
<form method="POST" action="/login">
<label>Username</label>
<input name="username" required>
<label>Password</label>
<input name="password" type="password" required>
<button>Masuk</button>
</form>
{% if error %}<p>{{ error }}</p>{% endif %}
</div>
{% else %}
<div class="card">
<h1>Halo, {{ username }}!</h1>
<p>Role: {{ role }}</p>
<form method="POST" action="/logout">
<button>Logout</button>
</form>
</div>

{% if role == "guru" %}
<div class="card">
<h2>Buat tugas</h2>
<form method="POST" action="/task">
<input name="title" placeholder="Judul tugas" required>
<textarea name="description" placeholder="Deskripsi tugas"></textarea>
<button>Terbitkan tugas</button>
</form>
</div>

<div class="card">
<h2>Buat pengumuman</h2>
<form method="POST" action="/announcement">
<input name="title" placeholder="Judul pengumuman" required>
<textarea name="description" placeholder="Isi pengumuman" required></textarea>
<button>Kirim pengumuman</button>
</form>
</div>
{% endif %}

<div class="card">
<h2>Daftar tugas</h2>
{% for task in tasks %}
<p><b>{{ task.title }}</b></p>
<p class="muted">{{ task.description }}</p>
<hr>
{% else %}
<p>Belum ada tugas.</p>
{% endfor %}
</div>

<div class="card">
<h2>Pengumuman</h2>
{% for item in announcements %}
<p><b>{{ item.title }}</b></p>
<p>{{ item.description }}</p>
<hr>
{% else %}
<p>Belum ada pengumuman.</p>
{% endfor %}
</div>
{% endif %}
</main>
</body>
</html>
"""

@app.route("/")
def home():
    username = session.get("username")
    role = users[username]["role"] if username in users else None
    return render_template_string(
        HTML,
        username=username,
        role=role,
        tasks=tasks,
        announcements=announcements,
        error=None
    )

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    user = users.get(username)

    if user and check_password_hash(user["password"], password):
        session["username"] = username
        return redirect("/")

    return render_template_string(
        HTML, username=None, role=None,
        tasks=tasks, announcements=announcements,
        error="Username atau password salah."
    )

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/")

@app.route("/task", methods=["POST"])
def task():
    if session.get("username") != "guru":
        return "Akses ditolak", 403

    tasks.append({
        "title": request.form["title"],
        "description": request.form["description"]
    })
    return redirect("/")

@app.route("/announcement", methods=["POST"])
def announcement():
    if session.get("username") != "guru":
        return "Akses ditolak", 403

    announcements.append({
        "title": request.form["title"],
        "description": request.form["description"]
    })
    return redirect("/")

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
