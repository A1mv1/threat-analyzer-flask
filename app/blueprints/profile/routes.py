"""Профиль пользователя: имя + аватар."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

from flask import current_app, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from PIL import Image

from ...extensions import db
from ...forms.profile import ProfileForm
from . import bp

AVATAR_SIZE = (256, 256)


def _save_avatar(file_storage, user_id: int) -> str:
    """Ресайз и сохранение аватара. Возвращает basename файла."""
    img = Image.open(file_storage.stream)
    img = img.convert("RGB")
    img.thumbnail(AVATAR_SIZE)

    filename = f"user_{user_id}.png"
    dest: Path = current_app.config["UPLOAD_FOLDER_AVATARS"] / filename
    dest.parent.mkdir(parents=True, exist_ok=True)

    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    dest.write_bytes(buf.getvalue())
    return filename


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.name = form.name.data.strip()
        if form.avatar.data:
            try:
                current_user.avatar_path = _save_avatar(form.avatar.data, current_user.id)
            except Exception as exc:  # noqa: BLE001
                flash(f"Не удалось обработать изображение: {exc}", "danger")
                return redirect(url_for("profile.index"))
        db.session.commit()
        flash("Профиль обновлён.", "success")
        return redirect(url_for("profile.index"))

    return render_template("profile/index.html", form=form)
