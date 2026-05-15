"""Формы регистрации и авторизации."""
from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from ..models.user import User


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[DataRequired(message="Введите email"), Email(message="Некорректный email")],
        render_kw={"placeholder": "you@example.com", "autocomplete": "email"},
    )
    password = PasswordField(
        "Пароль",
        validators=[DataRequired(message="Введите пароль")],
        render_kw={"placeholder": "••••••••", "autocomplete": "current-password"},
    )
    remember = BooleanField("Запомнить меня")
    submit = SubmitField("Войти")


class RegisterForm(FlaskForm):
    name = StringField(
        "Имя",
        validators=[DataRequired(message="Укажите имя"), Length(min=2, max=120)],
        render_kw={"placeholder": "Иван Иванов"},
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(message="Некорректный email")],
        render_kw={"placeholder": "you@example.com", "autocomplete": "email"},
    )
    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(),
            Length(min=8, message="Пароль должен быть не короче 8 символов"),
        ],
        render_kw={"placeholder": "минимум 8 символов", "autocomplete": "new-password"},
    )
    password_confirm = PasswordField(
        "Повторите пароль",
        validators=[
            DataRequired(),
            EqualTo("password", message="Пароли не совпадают"),
        ],
        render_kw={"autocomplete": "new-password"},
    )
    submit = SubmitField("Зарегистрироваться")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower().strip()).first():
            raise ValidationError("Пользователь с таким email уже зарегистрирован")
