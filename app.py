import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, url_for


SCHEMA = """
CREATE TABLE IF NOT EXISTS tallers (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL,
    data TEXT NOT NULL,
    aforament INTEGER NOT NULL CHECK (aforament > 0)
);

CREATE TABLE IF NOT EXISTS inscripcions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    taller_id INTEGER NOT NULL REFERENCES tallers(id),
    nom TEXT NOT NULL,
    correu TEXT NOT NULL,
    correu_clau TEXT NOT NULL,
    UNIQUE (taller_id, correu_clau)
);
"""

RESUM_TALLERS = """
SELECT t.*, COUNT(i.id) AS confirmades,
       t.aforament - COUNT(i.id) AS lliures
FROM tallers t
LEFT JOIN inscripcions i ON i.taller_id = t.id
"""


@contextmanager
def connexio(app, escriptura=False):
    db = sqlite3.connect(app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        if escriptura:
            db.execute("BEGIN IMMEDIATE")
        yield db
        if escriptura:
            db.commit()
    finally:
        db.close()


def obtenir_taller(db, taller_id):
    taller = db.execute(
        RESUM_TALLERS + " WHERE t.id = ? GROUP BY t.id", (taller_id,)
    ).fetchone()
    if taller is None:
        abort(404)
    return taller


def validar_taller(camps):
    if not camps["nom"] or len(camps["nom"]) > 120:
        return "Escriu un nom de taller d’entre 1 i 120 caràcters."
    try:
        data = date.fromisoformat(camps["data"])
        if data.isoformat() != camps["data"]:
            raise ValueError
    except ValueError:
        return "Indica una data vàlida."
    if not re.fullmatch(r"[0-9]{1,10}", camps["aforament"]):
        return "Indica un aforament enter positiu."
    if int(camps["aforament"]) == 0:
        return "Indica un aforament enter positiu."
    return None


def validar_inscripcio(nom, correu):
    if not nom or len(nom) > 120:
        return "Escriu un nom de participant d’entre 1 i 120 caràcters."
    if len(correu) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+", correu):
        return "Indica un correu electrònic vàlid."
    return None


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=Path(app.instance_path) / "tallers.sqlite3",
        SECRET_KEY=os.environ.get("TALLERS_SECRET_KEY") or os.urandom(32),
    )
    if config:
        app.config.update(config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with connexio(app) as db:
        db.executescript(SCHEMA)

    @app.template_filter("data_ca")
    def data_ca(valor):
        return date.fromisoformat(valor).strftime("%d/%m/%Y")

    @app.get("/")
    def cataleg():
        with connexio(app) as db:
            tallers = db.execute(
                RESUM_TALLERS + " GROUP BY t.id ORDER BY t.data, t.id"
            ).fetchall()
        return render_template("cataleg.html", tallers=tallers)

    @app.route("/tallers/nou", methods=["GET", "POST"])
    def nou_taller():
        camps = {camp: request.form.get(camp, "").strip() for camp in ("nom", "data", "aforament")}
        if request.method == "POST":
            error = validar_taller(camps)
            if error:
                return render_template("nou.html", camps=camps, error=error), 400
            with connexio(app, escriptura=True) as db:
                cursor = db.execute(
                    "INSERT INTO tallers (nom, data, aforament) VALUES (?, ?, ?)",
                    (camps["nom"], camps["data"], int(camps["aforament"])),
                )
                taller_id = cursor.lastrowid
            flash("S’ha creat el taller.", "correcte")
            return redirect(url_for("fitxa", taller_id=taller_id), code=303)
        return render_template("nou.html", camps=camps)

    @app.get("/tallers/<int:taller_id>")
    def fitxa(taller_id):
        return mostrar_fitxa(taller_id)

    def mostrar_fitxa(taller_id, error=None, nom="", correu=""):
        with connexio(app) as db:
            taller = obtenir_taller(db, taller_id)
            inscripcions = db.execute(
                "SELECT * FROM inscripcions WHERE taller_id = ? ORDER BY id", (taller_id,)
            ).fetchall()
        return render_template(
            "fitxa.html", taller=taller, inscripcions=inscripcions, error=error,
            nom=nom, correu=correu,
        )

    @app.post("/tallers/<int:taller_id>/inscripcions")
    def inscriure(taller_id):
        nom = request.form.get("nom", "").strip()
        correu = request.form.get("correu", "").strip()
        error = validar_inscripcio(nom, correu)
        with connexio(app, escriptura=True) as db:
            taller = obtenir_taller(db, taller_id)
            if not error:
                correu_clau = correu.casefold()
                existeix = db.execute(
                    "SELECT 1 FROM inscripcions WHERE taller_id = ? AND correu_clau = ?",
                    (taller_id, correu_clau),
                ).fetchone()
                if existeix:
                    error = "Aquest correu ja està inscrit al taller."
                elif not taller["lliures"]:
                    error = "El taller és ple. No queden places disponibles."
                else:
                    db.execute(
                        "INSERT INTO inscripcions (taller_id, nom, correu, correu_clau) "
                        "VALUES (?, ?, ?, ?)",
                        (taller_id, nom, correu, correu_clau),
                    )
        if error:
            return mostrar_fitxa(taller_id, error=error, nom=nom, correu=correu), 400
        flash("Inscripció confirmada.", "correcte")
        return redirect(url_for("fitxa", taller_id=taller_id), code=303)

    @app.errorhandler(404)
    def no_trobat(_error):
        return render_template("404.html"), 404

    return app
