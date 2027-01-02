from flask import Blueprint, render_template,request, redirect,url_for, flash, session #render_template is load HTML file  from templates folder 
from models import db, User
from werkzeug.security import generate_password_hash, check_password_hash
auth_bp = Blueprint('auth', __name__)
@auth_bp.route('/')
def index():
    return render_template("index.html")
@auth_bp.route('/register', methods=['GET','POST'])
def user_register():
    #if "user_id" in session:
        #flash("You are already logged in!")
        #return redirect(url_for("main_page"))
    if request.method == 'POST':#Check if this is a POST request
        uname = request.form.get('username', '')
        email = request.form.get('email', '')
        pwd = request.form.get('password', '')
        confirm_pwd = request.form.get('confirm_password', pwd)
        gender = request.form.get("gender", '')
        fav_group = request.form.get("fav_kpop_group", "")
        bio = request.form.get("bio", "")
        security_question = request.form.get("security_question", "")
        security_answer = request.form.get("security_answer", "")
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
                        bio=bio,
                        security_question=security_question,
                        security_answer=security_answer)
        new_user.set_password(pwd)
        db.session.add(new_user) #Add record to database session
        db.session.commit()
        flash("Register success!Please login your account.")
        return redirect(url_for("auth.user_login")) 
    return render_template("sign_up.html") #Get request: show register html page
@auth_bp.route('/login', methods=['GET','POST'])
def user_login():
    if "user_id" in session:
        flash("You are already logged in!")
        return redirect(url_for("main_page"))
    if request.method == 'POST':
        email = request.form['email']
        pwd = request.form['password']
        user = User.query.filter_by(email=email).first()#Search user with matching username and password
        if user and user.check_password(pwd):
            session["user_id"] = user.id
            session['user_logged_in'] = True #Mark user as logged in
            flash("Login success! You can go to the playlist page.")
            return redirect(url_for("main_page"))
        else:
            flash("Wrong email or password")
            return redirect(url_for("auth.user_login"))
    return render_template('user_login.html') #Get request:show login html page

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def user_forgot_password():
    role = "user"
    #if this user alr passed the security check,show new password form
    reset_user_id = session.get("reset_user_id")
    verified_user = None
    if reset_user_id:
        verified_user = User.query.get(reset_user_id)
        if not verified_user:
            session.pop("reset_user_id", None)
            reset_user_id = None
    #reset password
    if request.method == "POST" and reset_user_id:
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")
        if not new_password or not confirm_password:
            flash("Please fill in both password fields.")
            return render_template("forgot_password.html", role=role, verified_user=verified_user)
        if new_password != confirm_password:
            flash("Passwords do not match.")
            return render_template("forgot_password.html", role=role, verified_user=verified_user)
        verified_user.set_password(new_password)
        db.session.commit()
        #do not log them in automatically, send them back to login
        session.pop("reset_user_id", None)
        flash("Password reset successful! Please log in with your new password.")
        return redirect(url_for("auth.user_login"))
        #check username + security question + answer
    if request.method == "POST":
        username_input = request.form.get("username")
        question_input = request.form.get("security_question")
        ans_input = request.form.get("answer")
        user = User.query.filter_by(username=username_input).first()
        if not user:
            flash("Username not found!")
            return render_template("forgot_password.html", role=role)
        #compare the chosen question too, not only the answer
        if question_input != user.security_question:
            flash("Incorrect security question, please try again.")
            return render_template("forgot_password.html", role=role)
        if user.security_answer.strip().lower() != ans_input.strip().lower():
            flash("Incorrect security answer. Please try again.")
            return render_template("forgot_password.html", role=role)
        #remember this user only for resetting password
        session["reset_user_id"] = user.id
        verified_user = user
        flash("Security answer correct! You may now reset your password.")
        return render_template("forgot_password.html", role=role, verified_user=verified_user)
    #normal GET
    return render_template("forgot_password.html", role=role)
       
            
@auth_bp.route('/logout')
def logout():
    session.pop('user_logged_in', None)
    session.pop('user_id', None)
    flash("Logged out")
    return redirect(url_for("auth.index"))

      

    