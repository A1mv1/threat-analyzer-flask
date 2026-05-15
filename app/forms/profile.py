"""Форма редактирования профиля пользователя (с загрузкой аватара)."""
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class ProfileForm(FlaskForm):
    name = StringField(
        "Имя",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    avatar = FileField(
        "Аватар (PNG/JPG, до 5 МБ)",
        validators=[FileAllowed(["png", "jpg", "jpeg"], "Разрешены только PNG и JPG")],
    )
    submit = SubmitField("Сохранить")
