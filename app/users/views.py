from flask import request, redirect, url_for, render_template, flash, make_response
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from . import users_bp
from .models import User
from .forms import RegistrationForm, LoginForm


@users_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f"Account created for {form.username.data}!", "success")
        return redirect(url_for("users.login"))
    return render_template("users/register.html", form=form, title="Реєстрація")


@users_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.email == form.email.data))
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash("You logged in successfully!", "success")
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("users.account"))
        else:
            flash("Error: Invalid email or password.", "danger")

    return render_template("users/login.html", form=form, title="Вхід")


@users_bp.route("/account")
@login_required
def account():
    return render_template("users/account.html", title="Account", user=current_user)


@users_bp.route("/users_list")
@login_required
def users_list():
    users = db.session.scalars(db.select(User).order_by(User.id.asc())).all()
    return render_template("users/users_list.html", users=users, title="Users List")


@users_bp.route("/profile")
@login_required
def profile():
    cookies = request.cookies
    return render_template(
        "users/profile.html",
        title="Профіль",
        username=current_user.username,
        cookies=cookies
    )


@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have successfully logged out.", "info")
    return redirect(url_for("users.login"))


@users_bp.route("/add_cookie", methods=["POST"])
@login_required
def add_cookie():
    key = request.form.get("key")
    value = request.form.get("value")
    max_age = request.form.get("max_age", type=int)

    resp = make_response(redirect(url_for("users.profile")))
    if key and value:
        resp.set_cookie(key, value, max_age=max_age if max_age else None)
        flash(f"Кукі '{key}' успішно додано!", "success")
    else:
        flash("Ключ та значення кукі не можуть бути порожніми.", "danger")
    return resp


@users_bp.route("/delete_cookie", methods=["POST"])
@login_required
def delete_cookie():
    key = request.form.get("key")
    resp = make_response(redirect(url_for("users.profile")))
    if key:
        resp.delete_cookie(key)
        flash(f"Кукі '{key}' успішно видалено!", "info")
    return resp


@users_bp.route("/delete_all_cookies", methods=["POST"])
@login_required
def delete_all_cookies():
    resp = make_response(redirect(url_for("users.profile")))
    for key in request.cookies:
        if key not in ('session', 'remember_token'):
            resp.delete_cookie(key)
    flash("Усі додаткові кукі видалено!", "info")
    return resp


@users_bp.route("/change_theme/<string:theme>")
def change_theme(theme):
    resp = make_response(redirect(url_for("users.profile")))
    theme_class = "dark-theme" if theme == "dark" else "light-theme"
    resp.set_cookie("theme_color", theme_class, max_age=30*24*60*60)
    flash(f"Тему змінено на {theme}!", "success")
    return resp