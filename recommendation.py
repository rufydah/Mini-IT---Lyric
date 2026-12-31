#MOOK page
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Track, Playlist
recommendation_bp = Blueprint('recommendation', __name__)

@recommendation_bp.route("/recommendations")
def bias_recommendations():
    #Check if the user is logged in
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.user_login"))
    user = User.query.get(user_id)
    #If the user has not set a favourite group,we cannot recommend songs.
    if not user.fav_kpop_group:
        flash("Please set your favourite K-pop group in your profile first.")
        return redirect(url_for("profile.my_profile"))
    #Get songs from the Track table that match the favourite group
    recommmended_tracks = Track.query.filter_by(group_name=user.fav_kpop_group).all()
    #Only show the playlists owned by the current user
    my_playlists = Playlist.query.filter_by(user_id =user.id).all()
    return render_template("recommendations.html", user=user, recommended_tracks=recommmended_tracks, my_playlists=my_playlists)

@recommendation_bp.route("/recommendations/add", methods=["POST"])
def add_recommended_track():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please login first.")
        return redirect(url_for("auth.user_login"))
    playlist_id = request.form.get("playlist_id")
    track_id = request.form.get("track_id")
    if not playlist_id or not track_id:
        flash("Please choose a playlist and a track.")
        return redirect(url_for("recommendation.bias_recommendations"))
    #Make sure this playlist belongs to the logged-in user
    playlist = Playlist.query.filter_by(id=playlist_id, user_id=user_id).first()
    if not playlist:
        flash("You cannot add songs to this playlist.")
        return redirect(url_for("recommendation.bias_recommendations"))
    #Avoid adding the same song twice
    if track not in playlist.tracks:
        playlist.tracks.append(track)
        db.session.commit()
        flash(f"Added '{track.title}' to your playlist!")
    else:
        flash("This song is already in your playlist.")
    return redirect(url_for("recommendation.bias_recommendations"))
