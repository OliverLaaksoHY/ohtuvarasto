import pytest

from app import create_app
from varasto_rekisteri import VarastoRekisteri


@pytest.fixture
def client(tmp_path):
    app = create_app(tietotiedosto=tmp_path / "varastot.json")
    app.config.update(TESTING=True)
    return app.test_client()


def luo_varasto(client, nimi="Eka", tilavuus="10"):
    return client.post(
        "/varastot",
        data={"nimi": nimi, "tilavuus": tilavuus},
    )


def test_etusivu_ohjaa_varastolistaan(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/varastot")


def test_luo_ja_listaa_varasto(client):
    response = luo_varasto(client, "Kaappi", "10")

    assert response.status_code == 302

    body = client.get("/varastot").get_data(as_text=True)
    assert "Kaappi" in body
    assert "10.0" in body
    assert "<td>0</td>" in body


def test_voi_luoda_useita_varastoja(client):
    luo_varasto(client, "Eka", "10")
    luo_varasto(client, "Toka", "20.5")

    body = client.get("/varastot").get_data(as_text=True)
    assert "Eka" in body
    assert "Toka" in body
    assert "20.5" in body


@pytest.mark.parametrize(
    "tiedot",
    [
        {"nimi": "", "tilavuus": "10"},
        {"nimi": "Eka", "tilavuus": "0"},
        {"nimi": "Eka", "tilavuus": "-5"},
        {"nimi": "Eka", "tilavuus": "abc"},
        {"nimi": "Eka", "tilavuus": "nan"},
    ],
)
def test_virheellinen_luonti_ei_lisaa_varastoa(client, tiedot):
    response = client.post("/varastot", data=tiedot)

    assert response.status_code == 400
    assert "Ei varastoja." in response.get_data(as_text=True)


def test_lisaa_tavaraa_varastoon(client):
    luo_varasto(client)

    response = client.post("/varastot/1/lisaa", data={"maara": "4"})

    assert response.status_code == 302
    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>4.0</td>" in body
    assert "<td>6.0</td>" in body


def test_lisaa_yli_tilavuuden(client):
    luo_varasto(client)

    client.post("/varastot/1/lisaa", data={"maara": "100"})

    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>10.0</td>" in body
    assert "<td>0.0</td>" in body


def test_ottaa_tavaraa_varastosta(client):
    luo_varasto(client)
    client.post("/varastot/1/lisaa", data={"maara": "8"})

    response = client.post("/varastot/1/ota", data={"maara": "3"})

    assert response.status_code == 302
    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>5.0</td>" in body


def test_ottaa_kaiken_varastosta(client):
    luo_varasto(client)
    client.post("/varastot/1/lisaa", data={"maara": "8"})

    client.post("/varastot/1/ota", data={"maara": "100"})

    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>0.0</td>" in body


@pytest.mark.parametrize("polku", ["/varastot/1/lisaa", "/varastot/1/ota"])
@pytest.mark.parametrize("maara", ["", "0", "-1", "abc", "nan"])
def test_virheellinen_maara_ei_muuta_saldoa(client, polku, maara):
    luo_varasto(client)

    response = client.post(polku, data={"maara": maara})

    assert response.status_code == 400
    assert "<td>0</td>" in response.get_data(as_text=True)


@pytest.mark.parametrize(
    "polku",
    ["/varastot/999/lisaa", "/varastot/999/ota", "/varastot/999/poista"],
)
def test_tuntematon_varasto_palauttaa_404(client, polku):
    response = client.post(polku, data={"maara": "1"})

    assert response.status_code == 404


def test_desimaalierotin_komma_toimii(client):
    luo_varasto(client, "Eka", "10,5")

    client.post("/varastot/1/lisaa", data={"maara": "2,5"})

    body = client.get("/varastot").get_data(as_text=True)
    assert "10.5" in body
    assert "<td>2.5</td>" in body


def test_sovellukset_eivat_jaa_varastoja(tmp_path):
    eka = create_app(
        tietotiedosto=tmp_path / "eka.json"
    ).test_client()
    toka = create_app(
        tietotiedosto=tmp_path / "toka.json"
    ).test_client()

    luo_varasto(eka, "Eka", "10")

    assert "Eka" in eka.get("/varastot").get_data(as_text=True)
    assert "Ei varastoja." in toka.get("/varastot").get_data(as_text=True)


def test_poista_varasto(client):
    luo_varasto(client, "Kaappi", "10")

    response = client.post("/varastot/1/poista")

    assert response.status_code == 302
    body = client.get("/varastot").get_data(as_text=True)
    assert "Ei varastoja." in body
    assert "Varasto poistettu." in body


def test_luonnin_jalkeen_nahdaan_viesti(client):
    luo_varasto(client)

    body = client.get("/varastot").get_data(as_text=True)

    assert "Varasto luotu." in body


def test_lisayksen_jalkeen_nahdaan_viesti(client):
    luo_varasto(client)
    client.post("/varastot/1/lisaa", data={"maara": "4"})

    body = client.get("/varastot").get_data(as_text=True)

    assert "Tavaraa lisätty varastoon." in body


def test_oton_jalkeen_nahdaan_viesti(client):
    luo_varasto(client)
    client.post("/varastot/1/lisaa", data={"maara": "8"})
    client.post("/varastot/1/ota", data={"maara": "3"})

    body = client.get("/varastot").get_data(as_text=True)

    assert "Tavaraa otettu varastosta." in body


def test_tiedot_sailyvat_uudessa_sovelluksessa(tmp_path):
    tiedosto = tmp_path / "varastot.json"
    eka = create_app(tietotiedosto=tiedosto).test_client()
    luo_varasto(eka, "Kaappi", "10")
    eka.post("/varastot/1/lisaa", data={"maara": "4"})

    toka = create_app(tietotiedosto=tiedosto).test_client()
    body = toka.get("/varastot").get_data(as_text=True)

    assert "Kaappi" in body
    assert "<td>4.0</td>" in body


def test_rekisteri_lataa_tiedoston(tmp_path):
    tiedosto = tmp_path / "varastot.json"
    eka = VarastoRekisteri(tiedosto)
    varasto_id = eka.luo_varasto("Kaappi", 10)
    eka.lisaa_varastoon(varasto_id, 3)
    eka.poista_varasto(varasto_id)
    uusi_id = eka.luo_varasto("Hylly", 5)

    toka = VarastoRekisteri(tiedosto)
    varastot = toka.kaikki_varastot()

    assert len(varastot) == 1
    assert varastot[0]["id"] == uusi_id
    assert varastot[0]["nimi"] == "Hylly"
    assert varastot[0]["saldo"] == 0
