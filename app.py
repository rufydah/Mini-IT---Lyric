#Rufy's Page#

import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from user_auth import auth_bp
from profile import profile_bp
from models import db, User
from recommendation import recommendation_bp

app = Flask(__name__)
app.secret_key = 'lyric_secret_key'  # needed for admin login session
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///user_db.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)

app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(profile_bp)
app.register_blueprint(recommendation_bp)

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = "password123"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

SAMPLE_PHOTOCARDS = [
    {
        "id": 1,
        "artist_name": "BTS",
        "title": "Arirang PC",
        "image": "sample1.jpg",
        "required_streams": 10,
        "user_streams": 0,
        "unlocked": False,
    },
    {
        "id": 2,
        "artist_name": "Blackpink",
        "title": "Venom PC",
        "image": "sample2.jpg",
        "required_streams": 10,
        "user_streams": 0,
        "unlocked": False,
    },
]

SAMPLE_TRACKS = [
    {"id": 1, "title": "Arirang", "artist": "BTS", "streams": 0},
    {"id": 2, "title": "Venom", "artist": "Blackpink", "streams": 0},
]


def get_binder_images():
    images_dir = os.path.join(app.static_folder, "images")
    os.makedirs(images_dir, exist_ok=True)
    return sorted(
        f for f in os.listdir(images_dir)
        if os.path.isfile(os.path.join(images_dir, f))
        and "." in f and f.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def sync_photocard_unlocks():
    for card in SAMPLE_PHOTOCARDS:
        card["unlocked"] = card["user_streams"] >= card["required_streams"]


def init_admin_db():
    conn = sqlite3.connect('instance/lyric.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    cursor.execute(
        "INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)",
        ('admin', 'password123'),
    )
    conn.commit()
    conn.close()


init_admin_db()


@app.route('/')
def home():  # Renders and displays our main homepage (user_login.html)
    return render_template('user_login.html')


#@app.route('/login', methods=['GET', 'POST'])
#def login():
#    if request.method == 'POST':
#        username = request.form.get('username')
#        password = request.form.get('password')
#        user = User.query.filter_by(username=username).first()
#        if user and user.check_password(password):
#            session['user_id'] = user.id
#            flash('Login success!')
#            return redirect(url_for('main_page'))
#        else:
#            flash('Invalid username or password')
#            return redirect(url_for('login'))
#    return render_template('user_login.html')


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('instance/lyric.db')
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM admins WHERE username = ? AND password = ?",
            (username, password),
        )
        admin = cursor.fetchone()
        conn.close()
        if admin:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            error = 'Invalid Credentials, Try Again'
    return render_template('admin_login.html', error=error)


@app.route('/admin/dashboard')
def admin_dashboard():  # Only allow access if the admin successfully logged in
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')


@app.route('/admin/logout')
def admin_logout():  # Clear the session data to log the admin out
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))


@app.route('/binder')
def fan_binder():  # Renders the fan binder page
    return render_template('fan_binder.html', photocards=SAMPLE_PHOTOCARDS)


@app.route("/player", methods=["GET", "POST"])
def stream_player():
    if request.method == "POST":
        track_id = int(request.form.get("track_id", 1))
        for track in SAMPLE_TRACKS:
            if track["id"] == track_id:
                track["streams"] += 1
                for card in SAMPLE_PHOTOCARDS:
                    if card["artist_name"].lower() == track["artist"].lower():
                        card["user_streams"] += 1
        sync_photocard_unlocks()

    return render_template(
        "stream_player.html",
        tracks=SAMPLE_TRACKS,
        photocards=SAMPLE_PHOTOCARDS,
    )


@app.route("/admin/photocards/<int:card_id>/edit", methods=["GET", "POST"])
def edit_photocard(card_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    card = next((c for c in SAMPLE_PHOTOCARDS if c["id"] == card_id), SAMPLE_PHOTOCARDS[0])
    images = get_binder_images()

    if request.method == "POST":
        card["artist_name"] = request.form.get("artist_name", card["artist_name"]).strip() or card["artist_name"]
        card["title"] = request.form.get("title", card["title"]).strip() or card["title"]
        card["required_streams"] = int(request.form.get("required_streams", card["required_streams"]))

        uploaded = request.files.get("image_file")
        selected_image = request.form.get("image_select", "").strip()

        if uploaded and uploaded.filename:
            ext = uploaded.filename.rsplit(".", 1)[1].lower() if "." in uploaded.filename else ""
            if ext in ALLOWED_EXTENSIONS:
                filename = secure_filename(uploaded.filename)
                images_dir = os.path.join(app.static_folder, "images")
                os.makedirs(images_dir, exist_ok=True)
                uploaded.save(os.path.join(images_dir, filename))
                card["image"] = filename
        elif selected_image:
            card["image"] = selected_image

        card["unlocked"] = card["user_streams"] >= card["required_streams"]
        flash("Photocard updated!")
        return redirect(url_for("admin_dashboard"))

    return render_template("edit_photocard.html", card=card, images=images)


@app.route("/forgot-password", methods=["GET", "POST"])
def user_forgot_password():
    return render_template("forgot_password.html", role="user")


@app.route("/admin/forgot-password", methods=["GET", "POST"])
def admin_forgot_password():
    return render_template("forgot_password.html", role="admin")

#@app.route("/register", methods=["GET", "POST"])
#def user_register():
#    if request.method == "POST":
#        return redirect(url_for("home"))
#    return render_template("sign_up.html", role="user")


@app.route("/admin/register", methods=["GET", "POST"])
def admin_register():
    if request.method == "POST":
        return redirect(url_for("admin_login"))
    return render_template("sign_up.html", role="admin")


@app.route("/main")
def main_page():
    return render_template("main_page.html")


@app.route('/admin/forgot', methods=['GET', 'POST'])
def admin_forgot():
    message = None
    error = None
    if request.method == 'POST':
        username = request.form['username']
        recovery_code = request.form['recovery_code']
        new_password = request.form['new_password']
        if recovery_code == 'LYRIC2026':
            conn = sqlite3.connect('instance/lyric.db')
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE admins SET password = ? WHERE username = ?",
                (new_password, username),
            )
            conn.commit()
            updated = cursor.rowcount
            conn.close()
            if updated > 0:
                message = 'Password updated successfully! You may now log in.'
            else:
                error = 'Admin username not found.'
        else:
            error = 'Invalid recovery code.'
    return render_template('admin_forgot.html', message=message, error=error)


with app.app_context():
    db.create_all()

@app.route('/group/<group_code>')
def group_catalog(group_code):
    code = group_code.upper()
    if code not in {"BTS", "BP", "TXT", "BM"}:
        code = "BTS"
    return render_template("group_catalog.html", group_code=code)


if __name__ == '__main__':
    app.run(debug=True)


