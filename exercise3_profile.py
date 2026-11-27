import mimetypes
import os
from flask import (
    Flask,
    flash,
    redirect,
    render_template_string,
    request,
    url_for,
)
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__, instance_relative_config=True)
app.config["SECRET_KEY"] = "exercise3-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    app.instance_path, "profile_exercise3.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_MIMETYPES = {"image/jpeg", "image/png"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(os.path.join(app.root_path, UPLOAD_FOLDER), exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "demo_login"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    display_name = db.Column(db.String(100), nullable=True)
    image_filename = db.Column(db.String(200), nullable=True)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def validate_image(file_storage):
    filename = file_storage.filename or ""
    if "." not in filename:
        return False, "File must have an extension."
    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, "Only .jpg, .jpeg, and .png files are allowed."

    guessed_mime, _ = mimetypes.guess_type(filename)
    mime = file_storage.mimetype or guessed_mime
    if mime not in ALLOWED_MIMETYPES:
        return False, "Invalid image MIME type."
    return True, ""


DASHBOARD_TEMPLATE = """
<!doctype html>
<html>
<head><title>Profile Dashboard</title></head>
<body>
  {% with messages = get_flashed_messages() %}
    {% if messages %}
      {% for msg in messages %}
        <p><strong>{{ msg }}</strong></p>
      {% endfor %}
    {% endif %}
  {% endwith %}

  <h2>Dashboard — {{ user.display_name or user.email }}</h2>
  {% if user.image_filename %}
    <img src="{{ url_for('static', filename='uploads/' + user.image_filename) }}" alt="Profile Picture" width="160">
  {% else %}
    <p>No profile picture uploaded yet.</p>
  {% endif %}

  <form method="POST" enctype="multipart/form-data">
    <p>
      <label>Display Name:</label><br>
      <input type="text" name="display_name" value="{{ user.display_name or '' }}">
    </p>
    <p>
      <label>Profile Picture (.jpg, .jpeg, .png):</label><br>
      <input type="file" name="profile_pic" accept=".jpg,.jpeg,.png">
    </p>
    <button type="submit">Update Profile</button>
  </form>
</body>
</html>
"""


@app.route("/login-demo")
def demo_login():
    user = db.session.get(User, 1)
    login_user(user)
    flash("Logged in as demo user.")
    return redirect(url_for("dashboard"))


@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    user = db.session.get(User, current_user.id)

    if request.method == "POST":
        user.display_name = request.form.get("display_name", "").strip() or None
        uploaded = request.files.get("profile_pic")

        if uploaded and uploaded.filename:
            ok, err = validate_image(uploaded)
            if not ok:
                flash(err)
                return redirect(url_for("dashboard"))

            safe_name = secure_filename(uploaded.filename)
            stored_name = f"user_{user.id}_{safe_name}"
            full_path = os.path.join(
                app.root_path, app.config["UPLOAD_FOLDER"], stored_name
            )
            uploaded.save(full_path)
            user.image_filename = stored_name

        db.session.commit()
        flash("Profile updated successfully!")
        return redirect(url_for("dashboard"))

    return render_template_string(DASHBOARD_TEMPLATE, user=user)


if __name__ == "__main__":
    os.makedirs(app.instance_path, exist_ok=True)
    with app.app_context():
        db.create_all()
        if not db.session.get(User, 1):
            db.session.add(User(email="student@tup.edu.ph", display_name="Student"))
            db.session.commit()
    app.run(debug=True)