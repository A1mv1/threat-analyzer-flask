"""Форма загрузки CSV (админ)."""
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired


class UploadCSVForm(FlaskForm):
    kind = SelectField(
        "Тип данных",
        choices=[
            ("threats", "Угрозы (БДУ ФСТЭК)"),
            ("measures", "Меры защиты"),
            ("tactics", "Тактики MITRE ATT&CK"),
        ],
        validators=[DataRequired()],
    )
    file = FileField(
        "CSV-файл",
        validators=[
            FileRequired(message="Выберите файл"),
            FileAllowed(["csv"], "Разрешены только .csv файлы"),
        ],
    )
    submit = SubmitField("Загрузить и импортировать")
