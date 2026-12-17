import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from flask_login import UserMixin, LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_analytics import Analytics

app = Flask(__name__)
app = Flask(__name__)
Analytics(app)
app.secret_key = 'top-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///teams.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== MODELS ====================
class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    sport = db.Column(db.String(100), nullable=False)
    stadium = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    comments = db.relationship('Comment', backref='team', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    user = db.relationship('User', backref='comments')

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# ==================== AUTH ROUTES ====================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created! You can now log in.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('home'))
        flash('Invalid username or password')
        return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/portfolio')
def portfolio():
    return render_template('portfolio.html')

# ==================== TEAM ROUTES ====================
@app.route("/")
def home():
    return render_template("index.html")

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

@app.route("/team/<id>", methods=["GET", "POST"])
def team_detail(id):
    team = Team.query.get_or_404(id)

    if request.method == "POST":
        if not current_user.is_authenticated:
            flash("You must be logged in to comment")
            return redirect(url_for('login'))

        content = request.form.get("comment", "").strip()
        if content:
            new_comment = Comment(
                content=content,
                team_id=team.id,
                user_id=current_user.id
            )
            db.session.add(new_comment)
            db.session.commit()
        return redirect(url_for("team_detail", id=team.id))

    return render_template("team_detail.html", team=team)

# ==================== ADMIN ROUTES ====================
@app.route('/admin/teams')
@login_required
def admin_teams():
    teams = Team.query.all()
    return render_template('admin_teams.html', teams=teams)

@app.route('/admin/teams/deletebutton', methods=['POST'])
@login_required
def admin_teams_delete_button():
    team_id = request.form.get('teamId')
    team = Team.query.get(team_id)
    if team:
        Comment.query.filter_by(team_id=team.id).delete()
        db.session.delete(team)
        db.session.commit()
    return redirect(url_for('admin_teams'))

@app.route('/admin/comments/delete', methods=['POST'])
@login_required
def admin_delete_comment():
    comment_id = request.form.get('commentId')
    comment = Comment.query.get(comment_id)
    if comment:
        db.session.delete(comment)
        db.session.commit()
    return redirect(url_for('admin_teams'))

@app.route('/admin/teams/edit', methods=['GET', 'POST'])
@login_required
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
@login_required
def admin_edit_comment(id):
    comment = Comment.query.get_or_404(id)
    if request.method == 'POST':
        comment.content = request.form.get('content', '').strip()
        db.session.commit()
        return redirect(url_for('admin_teams'))
    return render_template('edit_comment.html', comment=comment)

# ==================== DATABASE SETUP ====================
with app.app_context():
    db.create_all()

    if Team.query.count() == 0:
        teams = [
            {"name": "Minnesota Vikings", "sport": "Football", "stadium": "U.S. Bank Stadium", "image": "vikings.png"},
            {"name": "Minnesota Wild", "sport": "Hockey", "stadium": "Xcel Energy Center", "image": "wild.png"},
            {"name": "Minnesota Twins", "sport": "Baseball", "stadium": "Target Field", "image": "twins.png"},
            {"name": "Minnesota Timberwolves", "sport": "Basketball", "stadium": "Target Center", "image": "timberwolves.png"}
        ]
        for t in teams:
            team = Team(name=t["name"], sport=t["sport"], stadium=t["stadium"], image=t["image"])
            db.session.add(team)
        db.session.commit()