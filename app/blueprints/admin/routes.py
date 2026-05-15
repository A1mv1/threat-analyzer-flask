"""Админ-панель: загрузка CSV для импорта."""
from __future__ import annotations

import secrets
from pathlib import Path

from flask import current_app, flash, redirect, render_template, url_for
from flask_login import login_required
from werkzeug.utils import secure_filename

from ...forms.upload import UploadCSVForm
from ...services.csv_import import import_by_kind
from ...utils.decorators import admin_required
from . import bp


@bp.route("/", methods=["GET"])
@login_required
@admin_required
def index():
    return redirect(url_for("admin.upload_csv"))


@bp.route("/upload-csv", methods=["GET", "POST"])
@login_required
@admin_required
def upload_csv():
    form = UploadCSVForm()
    result = None
    if form.validate_on_submit():
        upload_dir: Path = current_app.config["UPLOAD_FOLDER_CSV"]
        upload_dir.mkdir(parents=True, exist_ok=True)

        original = secure_filename(form.file.data.filename or "data.csv")
        unique = f"{secrets.token_hex(6)}_{original}"
        target = upload_dir / unique
        form.file.data.save(target)

        try:
            created, updated = import_by_kind(form.kind.data, target)
            result = {"kind": form.kind.data, "created": created, "updated": updated, "file": unique}
            flash(
                f"Импорт ({form.kind.data}) завершён: новых {created}, обновлено {updated}.",
                "success",
            )
        except Exception as exc:  # noqa: BLE001
            flash(f"Ошибка импорта: {exc}", "danger")

    return render_template("admin/upload.html", form=form, result=result)
