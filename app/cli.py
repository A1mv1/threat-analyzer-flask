"""CLI-команды Flask."""
from __future__ import annotations

import click
from flask import current_app
from flask.cli import with_appcontext

from .extensions import db
from .models.user import User
from .services.csv_import import import_measures, import_tactics, import_threats


@click.command("init-db")
@with_appcontext
def init_db_command() -> None:
    """Создать все таблицы БД (без миграций)."""
    db.create_all()
    click.secho("[OK] Схема БД создана", fg="green")


@click.command("seed")
@click.option("--with-admin/--no-admin", default=True, help="Создать админа из .env")
@with_appcontext
def seed_command(with_admin: bool) -> None:
    """Загрузить все CSV из data/ и (опционально) создать админа."""
    db.create_all()

    data_dir = current_app.config["DATA_DIR"]

    tactics_csv = data_dir / "phase.csv"
    measures_csv = data_dir / "security.csv"
    threats_csv = data_dir / "fstec_threats_all_pages.csv"

    if tactics_csv.exists():
        c, u = import_tactics(tactics_csv)
        click.secho(f"[Tactics]  +{c} новых / {u} обновлено", fg="cyan")
    else:
        click.secho(f"[!] Не найден {tactics_csv}", fg="yellow")

    if measures_csv.exists():
        c, u = import_measures(measures_csv)
        click.secho(f"[Measures] +{c} новых / {u} обновлено", fg="cyan")
    else:
        click.secho(f"[!] Не найден {measures_csv}", fg="yellow")

    if threats_csv.exists():
        c, u = import_threats(threats_csv)
        click.secho(f"[Threats]  +{c} новых / {u} обновлено", fg="cyan")
    else:
        click.secho(f"[!] Не найден {threats_csv}", fg="yellow")

    if with_admin:
        email = current_app.config["ADMIN_EMAIL"]
        password = current_app.config["ADMIN_PASSWORD"]
        name = current_app.config["ADMIN_NAME"]
        admin = User.query.filter_by(email=email).first()
        if admin:
            admin.role = "admin"
            admin.name = name
            admin.set_password(password)
            click.secho(f"[Admin]    обновлён: {email}", fg="cyan")
        else:
            admin = User(email=email, name=name, role="admin")
            admin.set_password(password)
            db.session.add(admin)
            click.secho(f"[Admin]    создан:   {email} / {password}", fg="cyan")
        db.session.commit()

    click.secho("[OK] Сидинг завершён", fg="green")


@click.command("create-admin")
@click.option("--email", prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
@click.option("--name", default="Admin")
@with_appcontext
def create_admin_command(email: str, password: str, name: str) -> None:
    """Создать администратора вручную."""
    if User.query.filter_by(email=email).first():
        click.secho("Пользователь с таким email уже существует", fg="red")
        return
    user = User(email=email, name=name, role="admin")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.secho(f"[OK] Админ {email} создан", fg="green")


def register_commands(app) -> None:
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_command)
    app.cli.add_command(create_admin_command)
