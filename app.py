from flask import Flask, render_template, session, redirect, url_for
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from flaskext.mysql import MySQL

app = Flask(__name__)

app.config["SECRET_KEY"] = 'dev-secret-key-12345'
app.config["WTF_CSRF_ENABLED"] = False
csrf = CSRFProtect(app)

app.config["MYSQL_DATABASE_HOST"] = "localhost"
app.config["MYSQL_DATABASE_USER"] = "root"
app.config["MYSQL_DATABASE_PASSWORD"] = ""
app.config["MYSQL_DATABASE_DB"] = "rosevital"

mysql = MySQL(app)


class SignupForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match"),
        ],
    )
    submit = SubmitField("Sign Up")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


# ── Routes ──────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")


# ---------- SIGNUP ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        email = form.email.data.strip()
        password = form.password.data  # store plain text
        role = "admin" if email.endswith("@rosevital.com") else "customer"

        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return render_template(
                "signup.html", form=form, error="Email already exists"
            )

        cursor.execute(
            "INSERT INTO users (email, password, role, status) VALUES (%s, %s, %s, 'active')",
            (email, password, role),
        )
        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip()
        password = form.password.data  # compare plain text

        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, email, role FROM users WHERE email=%s AND password=%s AND status='active'",
            (email, password),
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session["user_id"] = user[0]
            session["email"] = user[1]
            session["role"] = user[2]

            if user[2] == "admin":
                return redirect(url_for("dashboard"))
            else:
                return redirect(url_for("customer_dashboard"))
        else:
            return render_template(
                "login.html", form=form, error="Incorrect email or password"
            )

    return render_template("login.html", form=form)


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ---------- DASHBOARDS ----------
@app.route("/dashboard")
def dashboard():
    if session.get("role") != "admin":
        return redirect(url_for("login"))
    return render_template("dashboard.html")


@app.route("/customer-dashboard")
def customer_dashboard():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return render_template("customer-dashboard.html")


# ---------- STATIC PAGES ----------
@app.route("/cart")
def cart():
    return render_template("cart.html")


@app.route("/checkout", methods=["POST"])
def checkout():
    if not session.get("user_id"):
        return {"error": "login_required"}, 401
    if session.get("role") == "admin":
        return {"error": "admin_blocked"}, 403
    return {"success": True}, 200


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/hair")
def hair():
    return render_template("hair.html")


@app.route("/makeup")
def makeup():
    return render_template("makeup.html")


@app.route("/skincare")
def skincare():
    return render_template("skincare.html")


@app.route("/suncare")
def suncare():
    return render_template("suncare.html")


if __name__ == "__main__":
    app.run(debug=True, port=8000)
