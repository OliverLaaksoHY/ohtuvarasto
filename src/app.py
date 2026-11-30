import math
import os
import secrets

from flask import Flask, flash, redirect, render_template, request, url_for

from varasto_rekisteri import VarastoRekisteri


def _parse_number(arvo):
    try:
        luku = float(str(arvo).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    if not math.isfinite(luku):
        return None
    return luku


def _nayta_virhe(rekisteri, viesti, status=400):
    return render_template(
        "varastot.html",
        varastot=rekisteri.kaikki_varastot(),
        virhe=viesti,
    ), status


def _rekisteroi_perusreitit(sovellus, rekisteri):
    @sovellus.route("/")
    def etusivu():
        return redirect(url_for("nayta_varastot"))

    @sovellus.route("/varastot", methods=["GET"])
    def nayta_varastot():
        return render_template(
            "varastot.html", varastot=rekisteri.kaikki_varastot()
        )

    @sovellus.route("/varastot", methods=["POST"])
    def luo_varasto():
        nimi = request.form.get("nimi", "").strip()
        tilavuus = _parse_number(request.form.get("tilavuus"))
        if not nimi:
            return _nayta_virhe(rekisteri, "Varaston nimi ei voi olla tyhjä.")
        if tilavuus is None or tilavuus <= 0:
            return _nayta_virhe(
                rekisteri, "Tilavuuden pitää olla positiivinen luku."
            )
        rekisteri.luo_varasto(nimi, tilavuus)
        flash("Varasto luotu.")
        return redirect(url_for("nayta_varastot"))


def _rekisteroi_saldomuutokset(sovellus, rekisteri):
    @sovellus.post("/varastot/<int:varasto_id>/lisaa")
    def lisaa_varastoon(varasto_id):
        maara = _parse_number(request.form.get("maara"))
        if maara is None or maara <= 0:
            return _nayta_virhe(
                rekisteri, "Lisättävän määrän pitää olla positiivinen."
            )
        if not rekisteri.lisaa_varastoon(varasto_id, maara):
            return _nayta_virhe(rekisteri, "Varastoa ei löytynyt.", 404)
        flash("Tavaraa lisätty varastoon.")
        return redirect(url_for("nayta_varastot"))

    @sovellus.post("/varastot/<int:varasto_id>/ota")
    def ota_varastosta(varasto_id):
        maara = _parse_number(request.form.get("maara"))
        if maara is None or maara <= 0:
            return _nayta_virhe(
                rekisteri, "Otettavan määrän pitää olla positiivinen."
            )
        if rekisteri.ota_varastosta(varasto_id, maara) is None:
            return _nayta_virhe(rekisteri, "Varastoa ei löytynyt.", 404)
        flash("Tavaraa otettu varastosta.")
        return redirect(url_for("nayta_varastot"))


def _rekisteroi_poisto(sovellus, rekisteri):
    @sovellus.post("/varastot/<int:varasto_id>/poista")
    def poista_varasto(varasto_id):
        if not rekisteri.poista_varasto(varasto_id):
            return _nayta_virhe(rekisteri, "Varastoa ei löytynyt.", 404)
        flash("Varasto poistettu.")
        return redirect(url_for("nayta_varastot"))


def create_app(tietotiedosto=None):
    sovellus = Flask(__name__)
    salaisuus = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    sovellus.config["SECRET_KEY"] = salaisuus
    if tietotiedosto is None:
        tietotiedosto = "varastot.json"
    rekisteri = VarastoRekisteri(tietotiedosto)
    _rekisteroi_perusreitit(sovellus, rekisteri)
    _rekisteroi_saldomuutokset(sovellus, rekisteri)
    _rekisteroi_poisto(sovellus, rekisteri)
    return sovellus


app = create_app()
