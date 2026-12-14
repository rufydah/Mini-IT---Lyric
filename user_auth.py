from flask import Blueprint, render_template,request, redirect,url_for, flash, session #render_template is load HTML file  from templates folder 
from models import db, User
from werkzeug.security import generate_password_hash, check_password_hash
auth_bp = Blueprint('auth', __name__)
@auth_bp.route('/')
def index():
    return render_template("index.html")
@auth_bp.route('/register', methods=['GET','POST'])
def user_register():
    if "user_id" in session:
        flash("You are already logged in!")
        return redirect(url_for("home"))
    if request.method == 'POST':#Check if this is a POST request
        uname = request.form['username']
        email = request.form['email']
        pwd = request.form['password']
        confirm_pwd = request.form['confirm_password']
        gender = request.form["gender"]
        fav_group = request.form["fav_kpop_group"]
        bio = request.form["bio"]
        if pwd != confirm_pwd:
            flash("Password not match!")
            return redirect(url_for("auth.user_register"))
        if len(pwd) < 8:
            flash("Password minimum 8 characters")
            return redirect(url_for("auth.user_register"))
        exist_user = User.query.filter_by(username=uname).first()
        exist_email = User.query.filter_by(email=email).first()
        if exist_user:
            flash("Username already taken")
            return redirect(url_for("auth.user_register"))
        if exist_email:
            flash("Email already registered")
            return redirect(url_for("auth.user_register"))
        new_user = User(username=uname,
                        email=email,
                        gender=gender,
                        fav_kpop_group=fav_group,
                        bio=bio)
        new_user.set_password(pwd)
        db.session.add(new_user) #Add record to database session
        db.session.commit()
        flash("Register success!Please login your account.")
        return redirect(url_for("auth.user_login")) 
    return render_template("register.html") #Get request: show register html page
@auth_bp.route('/login', methods=['GET','POST'])
def user_login():
    if "user_id" in session:
        flash("You are already logged in!")
        return redirect(url_for("home"))
    if request.method == 'POST':
        email = request.form['email']
        pwd = request.form['password']
        user = User.query.filter_by(email=email).first()#Search user with matching username and password
        if user and user.check_password(pwd):
            session["user_id"] = user.id
            session['user_logged_in'] = True #Mark user as logged in
            flash("Login success! You can go to the playlist page.")
            return redirect(url_for("auth.index"))
        else:
            flash("Wrong email or password")
            return redirect(url_for("auth.user_login"))
    return render_template('login.html') #Get request:show login html page
@auth_bp.route('/logout')
def logout():
    session.pop('user_logged_in', None)
    session.pop('user_id', None)
    flash("Logged out")
    return redirect(url_for("auth.index"))

      

    