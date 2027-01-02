from flask import Flask, render_template, request, redirect, url_for, session, flash
from user_auth import auth_bp
from profile import profile_bp
from models import db, User
from recommendation import recommendation_bp
app = Flask(__name__)
app.secret_key = 'lyric_secret_key' #needed for admin login sess
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///user_db.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(profile_bp)
app.register_blueprint(recommendation_bp)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = "password123"

import sqlite3
def init_admin_db():
    conn = sqlite3.connect('instance/lyric.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL, 
    password TEXT NOT NULL)
    ''')
    cursor.execute("INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)", ('admin', 'password123'))
    conn.commit()
    conn.close()
init_admin_db()

@app.route('/')
def home():  # Renders and displays our main homepage (user_login.html)
    return render_template ('user_login.html')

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
        cursor.execute("SELECT * FROM admins WHERE username = ? AND password = ?", (username, password))
        admin = cursor.fetchone()
        conn.close()
        if admin:
            session['admin_logged_in'] = True 
            return redirect(url_for('admin_dashboard'))
        else:
            error = 'Invalid Credentials, Try Again' 
    return render_template('admin_login.html', error=error)

@app.route('/admin/dashboard')
def admin_dashboard (): # Only allow access if the admin successfully logged in
    if not session.get ('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return render_template ('admin_dashboard.html')

@app.route ('/admin/logout')
def admin_logout (): # Clear the session data to log the admin out
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

@app.route('/binder')
def fan_binder(): # Renders the fan binder page
    return render_template('fan_binder.html')
with app.app_context():
    db.create_all()
#if __name__=="__main__":
   # app.run(debug=True) 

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
            cursor.execute("UPDATE admins SET password = ? WHERE username = ?", (new_password, username))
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

if __name__ == '__main__':
    app.run(debug=True)

