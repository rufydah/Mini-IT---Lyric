from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User
#profile bluprint, handles viewing and editing user profiles
profile_bp = Blueprint("profile", __name__)
@profile_bp.route("/profile", methods=["GET"])
def my_profile():
    #get logged in user id from session
    current_id = session.get("user_id")
    if not current_id:
        flash("Please login first.")
        return redirect(url_for("auth.user_login"))
    profile_user = User.query.get(current_id)
    if not profile_user:
        flash("User not found.")
        return redirect(url_for("auth.user_login"))
    return render_template("user_profile.html", username=profile_user.username, profile_user=profile_user, current_user=profile_user)

@profile_bp.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    current_id = session.get("user_id")
    if not current_id:
        flash("Please login first.")
        return redirect(url_for("auth.user_login"))
    profile_user = User.query.get(current_id)
    if not profile_user:
        flash("User not found.")
        return redirect(url_for("auth.user_login"))
    #only the account owner can edit their profile,this page only edits current session user
    if request.method == "POST":
        profile_user.fav_kpop_group = request.form.get("fav_kpop_group", "").strip()
        profile_user.bias = request.form.get("bias", "").strip()
        profile_user.bio = request.form.get("bio", "").strip()
        db.session.commit()
        flash("Profile updated successfully!")
        return redirect(url_for("profile.my_profile"))
    return render_template("edit_profile.html", profile_user=profile_user, current_user=profile_user)
