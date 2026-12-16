import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

app = Flask(__name__)
app.secret_key = 'top-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///teams.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    sport = db.Column(db.String(100), nullable=False)
    stadium = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'), nullable=False)
    
    team = db.relationship('Team', backref=db.backref('comments', lazy=True))

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))


@app.route("/teams", methods=["GET", "POST"])
def teamsPage():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        sport = request.form.get("sport", "").strip()
        stadium = request.form.get("stadium", "").strip()

        logo = request.files.get("logo")
        if logo and logo.filename != "":
            filename = logo.filename
            logo.save(os.path.join("static/images", filename))
        else:
            filename = "default.png"

        new_team = Team(
            name=name,
            sport=sport,
            stadium=stadium,
            image=filename
        )
        db.session.add(new_team)
        db.session.commit()

    teams = Team.query.all()
    return render_template("teams.html", teams=teams)


# Admin routes
@app.route('/admin/teams')
def admin_teams():
    teams = Team.query.all()
    return render_template('admin_teams.html', teams=teams)


@app.route('/admin/teams/deletebutton', methods=['POST'])
def admin_teams_delete_button():
    team_id = request.form.get('teamId')
    team = Team.query.get(team_id)
    if team:
        db.session.delete(team)
        db.session.commit()
    return redirect(url_for('admin_teams'))


@app.route('/admin/teams/edit', methods=['GET', 'POST'])
def admin_teams_edit():
    if request.method == 'POST':
        team_id = request.form.get('teamId', type=int)
        team = Team.query.get(team_id)
        if team:
            team.name = request.form.get('name')
            team.sport = request.form.get('sport')
            team.stadium = request.form.get('stadium')
            db.session.commit()
        return redirect(url_for('admin_teams'))

    team_id = request.args.get('teamId', type=int)
    team = Team.query.get_or_404(team_id)
    return render_template('teamEdit.html', team=team)


@app.route('/admin/comments/edit/<int:id>', methods=['GET', 'POST'])
def admin_edit_comment(id):
    comment = Comment.query.get_or_404(id)
    if request.method == 'POST':
        comment.content = request.form.get('content', '').strip()
        db.session.commit()
        return redirect(url_for('admin_teams'))
    return render_template('edit_comment.html', comment=comment)



#comment edit route
@app.route('/admin/teams/append_comments')
def admin_teams_append_comments():
    try:
        teams_to_update = Team.query.all()
        for team in teams_to_update:
            if team.comments is None:
                team.comments = ""
            if "verified" not in team.comments.lower():
                team.comments += " - verified"
        db.session.commit()
        return redirect(url_for('admin_teams'))
    except Exception as e:
        db.session.rollback()
        return redirect(url_for('admin_teams'))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/team/<id>", methods=["GET", "POST"])
def team_detail(id):
    team = Team.query.get_or_404(id)

    if request.method == "POST":
        content = request.form.get("comment", "").strip()
        if content:
            new_comment = Comment(content=content, team_id=team.id)
            db.session.add(new_comment)
            db.session.commit()
        return redirect(url_for("team_detail", id=team.id))

    return render_template("team_detail.html", team=team)


with app.app_context():
    db.create_all()



